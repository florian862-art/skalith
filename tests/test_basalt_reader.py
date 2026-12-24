# SPDX-License-Identifier: Apache-2.0 OR MIT
# Copyright (c) 2026 florian862-art and skalith contributors
"""Tests for synthetic `.basalt` v2/v3 containers and `verify_pack` CLI (CPU-only)."""
from __future__ import annotations

import hashlib
import json
import struct
from pathlib import Path

import numpy as np
import pytest

from skalith import (
    BASALT_HEADER_BYTES,
    BASALT_MAGIC,
    BASALT_SECTION_ALIGN,
    BasaltPackReader,
    compute_basalt_pack_id,
    dequant_dense_blob,
    dequant_expert_blob,
    pair1_dense_blob_bytes,
    pair1_expert_blob_bytes,
    pair1_trellis_bytes,
    pair1_type_info,
    parse_experts_layout_text,
    verify_basalt_pack,
)
from skalith.verify_pack import main as verify_main


def _align_up(val: int, align: int) -> int:
    return ((val + align - 1) // align) * align


def build_synthetic_basalt(
    out_path: Path,
    sections: list[tuple[str, bytes, int]],
    *,
    version: int = 2,
) -> list[Path]:
    """Write a compliant synthetic `.basalt` v2 (1 part) or v3 (multi-part) file set."""
    max_part = max((p for _, _, p in sections), default=0)
    extra_parts = max_part
    part_paths = [out_path]
    if extra_parts > 0:
        assert out_path.name.endswith("-01.basalt")
        stem = out_path.name[: -len("-01.basalt")]
        for i in range(1, extra_parts + 1):
            part_paths.append(out_path.with_name(f"{stem}-{i + 1:02d}.basalt"))

    # Assign 2 MiB-aligned offsets within each part file
    part_cursors = [BASALT_SECTION_ALIGN] * (extra_parts + 1)
    entries: list[tuple[str, int, int, bytes, int]] = []
    part_blobs: list[list[tuple[int, bytes]]] = [[] for _ in range(extra_parts + 1)]

    for name, payload, part_idx in sections:
        off = part_cursors[part_idx]
        part_cursors[part_idx] = _align_up(off + len(payload), BASALT_SECTION_ALIGN)
        sha = hashlib.sha256(payload).digest()
        entries.append((name, off, len(payload), sha, part_idx))
        part_blobs[part_idx].append((off, payload))

    part_sizes = [max(BASALT_HEADER_BYTES, c) for c in part_cursors]
    pack_id = b"\x00" * 32 if extra_parts == 0 else compute_basalt_pack_id(
        [(n, p, o, s, h) for n, o, s, h, p in entries]
    )

    # Write part 1 (index 0) with full section table + PartEntry table
    hdr0 = bytearray(BASALT_HEADER_BYTES)
    struct.pack_into("<8sIIQBB6s32s", hdr0, 0, BASALT_MAGIC, version, len(entries), part_sizes[0], 0, extra_parts, b"\x00" * 6, pack_id)
    for i, (name, off, size, sha, part_idx) in enumerate(entries):
        name_b = name.encode("utf-8")[:64].ljust(64, b"\x00")
        struct.pack_into("<64sQQ32sB15s", hdr0, 64 + i * 128, name_b, off, size, sha, part_idx, b"\x00" * 15)
    pt_off = 64 + len(entries) * 128
    for i in range(extra_parts):
        struct.pack_into("<Q32s", hdr0, pt_off + i * 40, part_sizes[i + 1], pack_id)

    for p_idx, p_path in enumerate(part_paths):
        buf = bytearray(part_sizes[p_idx])
        if p_idx == 0:
            buf[:BASALT_HEADER_BYTES] = hdr0
        else:
            p_entries = [e for e in entries if e[4] == p_idx]
            struct.pack_into("<8sIIQBB6s32s", buf, 0, BASALT_MAGIC, version, len(p_entries), part_sizes[p_idx], p_idx, 0, b"\x00" * 6, pack_id)
            for i, (name, off, size, sha, part_idx) in enumerate(p_entries):
                name_b = name.encode("utf-8")[:64].ljust(64, b"\x00")
                struct.pack_into("<64sQQ32sB15s", buf, 64 + i * 128, name_b, off, size, sha, part_idx, b"\x00" * 15)
        for off, payload in part_blobs[p_idx]:
            buf[off : off + len(payload)] = payload
        p_path.write_bytes(buf)

    return part_paths


def make_dense_blob(rng: np.random.Generator, tid: int, n_out: int, n_in: int) -> bytes:
    info = pair1_type_info(tid)
    trellis = rng.integers(0, 256, size=pair1_trellis_bytes(n_out, n_in, info.rate_n), dtype=np.uint8).tobytes()
    suh = rng.uniform(-1.0, 1.0, size=n_in).astype("<f2").tobytes()
    svh = rng.uniform(-1.0, 1.0, size=n_out).astype("<f2").tobytes()
    blob = trellis + suh + svh
    assert len(blob) == pair1_dense_blob_bytes(n_out, n_in, info.rate_n)
    return blob


def make_expert_blob(rng: np.random.Generator, gu_tid: int, d_tid: int, n_embd: int, n_ff: int) -> bytes:
    gu_n = pair1_type_info(gu_tid).rate_n
    d_n = pair1_type_info(d_tid).rate_n
    g = rng.integers(0, 256, size=pair1_trellis_bytes(n_ff, n_embd, gu_n), dtype=np.uint8).tobytes()
    u = rng.integers(0, 256, size=pair1_trellis_bytes(n_ff, n_embd, gu_n), dtype=np.uint8).tobytes()
    d = rng.integers(0, 256, size=pair1_trellis_bytes(n_embd, n_ff, d_n), dtype=np.uint8).tobytes()
    vecs = b"".join(
        rng.uniform(-1.0, 1.0, size=cnt).astype("<f2").tobytes()
        for cnt in (n_embd, n_ff, n_embd, n_ff, n_ff, n_embd)
    )
    blob = g + u + d + vecs
    assert len(blob) == pair1_expert_blob_bytes(n_embd, n_ff, gu_tid, d_tid)
    return blob


def test_dense_v2_basalt_pack_roundtrip_and_verify(tmp_path: Path) -> None:
    rng = np.random.default_rng(101)
    blob0 = make_dense_blob(rng, 204, 128, 256)  # W16 n=48
    blob1 = make_dense_blob(rng, 224, 256, 128)  # W18 n=58
    off0 = 0
    off1 = _align_up(len(blob0), 256)
    stq_buf = bytearray(off1 + len(blob1))
    stq_buf[off0 : off0 + len(blob0)] = blob0
    stq_buf[off1 : off1 + len(blob1)] = blob1

    meta = {
        "arch": "synthetic_dense",
        "tensors": {
            "blk.0.attn_output.weight": {"section": "stq", "type_id": 204, "rate_n": 48, "shape": [256, 128], "offset": off0, "bytes": len(blob0)},
            "blk.0.ffn_down.weight": {"section": "stq", "type_id": 224, "rate_n": 58, "shape": [128, 256], "offset": off1, "bytes": len(blob1)},
        },
    }
    pack_path = tmp_path / "dense_test.basalt"
    build_synthetic_basalt(pack_path, [("meta", json.dumps(meta).encode(), 0), ("stq", bytes(stq_buf), 0)], version=2)

    reader = BasaltPackReader(pack_path)
    assert reader.version == 2
    w0 = reader.dequant_dense_tensor("blk.0.attn_output.weight")
    assert np.allclose(w0, dequant_dense_blob(blob0, 204, 128, 256))

    rep = verify_basalt_pack(pack_path, check_sha256=True)
    assert rep["ok"] is True
    assert rep["dense_pair1_tensors"] == 2
    assert rep["dense_sampled"] == 2
    assert verify_main([str(pack_path), "--check-sha256"]) == 0


def test_moe_v3_multipart_experts_layout_v8_and_corruption_checks(tmp_path: Path) -> None:
    rng = np.random.default_rng(202)
    n_embd, n_ff = 128, 128
    # Mix Sub-24, W16, and W18 across per-expert v8 layout
    e0 = make_expert_blob(rng, 213, 192, n_embd, n_ff)  # Sub-24 n=16 + W16 n=24
    e1 = make_expert_blob(rng, 219, 227, n_embd, n_ff)  # W18 n=48 + W18 n=64
    experts_buf = e0 + e1
    max_blob = max(len(e0), len(e1))
    layout_text = "\n".join(
        [
            "# experts v8: synthetic (n_expert 2)",
            f"0 219 227 0 {max_blob} 219",
            f"e 0 0 213 192 213 {len(e0)}",
            f"e 0 1 219 227 219 {len(e1)}",
        ]
    )
    meta = {"arch": "synthetic_moe", "expert_geometry": {"n_embd": n_embd, "n_ff": n_ff}}

    p1 = tmp_path / "moe-test-01.basalt"
    parts = build_synthetic_basalt(
        p1,
        [
            ("meta", json.dumps(meta).encode(), 0),
            ("experts.layout", layout_text.encode(), 0),
            ("experts", experts_buf, 1),
        ],
        version=3,
    )
    assert len(parts) == 2

    reader = BasaltPackReader(p1)
    assert reader.version == 3
    assert len(reader.part_paths) == 2
    mats1 = reader.dequant_expert(0, 1)
    expected1 = dequant_expert_blob(e1, 219, 227, n_embd, n_ff)
    for k in ("gate", "up", "down"):
        assert np.allclose(mats1[k], expected1[k])

    rep = verify_basalt_pack(p1, check_sha256=True)
    assert rep["ok"] is True
    assert rep["parts"] == 2
    assert rep["moe_pair1_experts"] == 2

    # Negative check 1: passing part 2 directly must fail
    with pytest.raises(ValueError, match="not part 1"):
        BasaltPackReader(parts[1])

    # Negative check 2: corrupting a byte in part 2's experts section must fail SHA-256 verification
    raw_p2 = bytearray(parts[1].read_bytes())
    raw_p2[BASALT_SECTION_ALIGN] ^= 0xFF
    parts[1].write_bytes(raw_p2)
    rep_bad = verify_basalt_pack(p1, check_sha256=True)
    assert rep_bad["ok"] is False
    assert any("SHA-256 mismatch" in e for e in rep_bad["errors"])


def test_deepseek_geometry_and_uniform_layout_without_comment_count(tmp_path: Path) -> None:
    """Verify meta.geometry (deepseek41-style) supplies n_embd, n_ff, and n_expert without comment hint."""
    rng = np.random.default_rng(404)
    n_embd, n_ff = 128, 128
    e0 = make_expert_blob(rng, 204, 204, n_embd, n_ff)
    e1 = make_expert_blob(rng, 204, 204, n_embd, n_ff)
    # Uniform v7 layout without `(n_expert N)` in the comment line
    layout_text = f"# experts v7\n0 204 204 0 {len(e0)} 204\n"
    meta = {
        "arch": "deepseek41",
        "geometry": {
            "embedding_length": n_embd,
            "expert_feed_forward_length": n_ff,
            "expert_count": 2,
        },
    }
    pack_path = tmp_path / "ds_uniform.basalt"
    build_synthetic_basalt(
        pack_path,
        [("meta", json.dumps(meta).encode(), 0), ("experts.layout", layout_text.encode(), 0), ("experts", e0 + e1, 0)],
        version=2,
    )
    rep = verify_basalt_pack(pack_path, sample_tensors=0)
    assert rep["ok"] is True
    assert rep["moe_pair1_experts"] == 2
    assert rep["expert_scales_checked"] == 2
    assert rep["expert_sampled"] == 0


def test_exhaustive_nan_scale_detection_and_strict_v8_layout_rejections(tmp_path: Path) -> None:
    rng = np.random.default_rng(505)
    # Put NaN into svh of dense tensor and verify detection even with sample_tensors=0
    raw_blob = bytearray(make_dense_blob(rng, 200, 128, 128))
    raw_blob[-2:] = np.float16("nan").astype("<f2").tobytes()
    meta = {
        "arch": "synthetic_dense",
        "tensors": {
            "blk.0.attn_output.weight": {"section": "stq", "type_id": 200, "shape": [128, 128], "offset": 0, "bytes": len(raw_blob)}
        },
    }
    nan_pack = tmp_path / "nan_scales.basalt"
    build_synthetic_basalt(nan_pack, [("meta", json.dumps(meta).encode(), 0), ("stq", bytes(raw_blob), 0)], version=2)
    rep = verify_basalt_pack(nan_pack, sample_tensors=0)
    assert rep["ok"] is False
    assert any("non-finite suh/svh" in e for e in rep["errors"])
    assert verify_main([str(nan_pack), "--sample-tensors", "0"]) == 1

    # CLI on non-basalt file returns clean exit code 1 (no traceback)
    bad_file = tmp_path / "not_a_pack.basalt"
    bad_file.write_bytes(b"NOPE" * 32)
    assert verify_main([str(bad_file)]) == 1

    # Strict v8 layout error checks matching Basalt expert_layout.cpp
    with pytest.raises(ValueError, match="Duplicate v8 expert"):
        parse_experts_layout_text("# experts v8 (n_expert 2)\n0 204 204 0 100 204\ne 0 0 204 204 204 100\ne 0 0 204 204 204 100\n")
    with pytest.raises(ValueError, match="exceeds layer max_blob"):
        parse_experts_layout_text("# experts v8 (n_expert 1)\n0 204 204 0 100 204\ne 0 0 204 204 204 120\n")
    with pytest.raises(ValueError, match="widest expert"):
        parse_experts_layout_text("# experts v8 (n_expert 1)\n0 204 204 0 120 204\ne 0 0 204 204 204 100\n")
    with pytest.raises(ValueError, match="not contiguous"):
        parse_experts_layout_text("# experts v7 (n_expert 1)\n0 204 204 0 100 204\n1 204 204 200 100 204\n")
    with pytest.raises(ValueError, match="unknown layer"):
        parse_experts_layout_text("# experts v8 (n_expert 1)\n0 204 204 0 100 204\ne 5 0 204 204 204 100\n")


def test_release_meta_hygiene_check(tmp_path: Path) -> None:
    rng = np.random.default_rng(606)
    blob = make_dense_blob(rng, 200, 128, 128)
    dirty_meta = {
        "arch": "synthetic_dense",
        "local_only": True,
        "source_path": "/Users/dev/private/model.gguf",
        "tensors": {
            "blk.0.attn_output.weight": {"section": "stq", "type_id": 200, "shape": [128, 128], "offset": 0, "bytes": len(blob)}
        },
    }
    p_dirty = tmp_path / "dirty.basalt"
    build_synthetic_basalt(p_dirty, [("meta", json.dumps(dirty_meta).encode(), 0), ("stq", blob, 0)], version=2)
    rep_dirty = verify_basalt_pack(p_dirty, check_release_meta=True)
    assert rep_dirty["ok"] is False
    assert any("local_only" in e for e in rep_dirty["errors"])
    assert any("meta.license" in e for e in rep_dirty["errors"])
    assert any("local filesystem path" in e for e in rep_dirty["errors"])

    clean_meta = {
        "arch": "synthetic_dense",
        "license": {"name": "Apache-2.0"},
        "tensors": dirty_meta["tensors"],
    }
    p_clean = tmp_path / "clean.basalt"
    build_synthetic_basalt(p_clean, [("meta", json.dumps(clean_meta).encode(), 0), ("stq", blob, 0)], version=2)
    assert verify_basalt_pack(p_clean, check_release_meta=True)["ok"] is True
    assert verify_main([str(p_clean), "--check-release-meta"]) == 0
