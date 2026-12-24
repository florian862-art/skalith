# SPDX-License-Identifier: Apache-2.0 OR MIT
# Copyright (c) 2026 florian862-art and skalith contributors
"""Minimal read-only `.basalt` v2/v3 container and PAIR1 v8 section reader."""
from __future__ import annotations

import hashlib
import json
import re
import struct
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from .constants import (
    BASALT_HEADER_BYTES,
    BASALT_MAGIC,
    BASALT_SECTION_ALIGN,
    STQ_TENSOR_ALIGN,
    is_pair1_type,
    pair1_dense_blob_bytes,
    pair1_expert_blob_bytes,
    pair1_type_info,
)
from .dequant import dequant_dense_blob, dequant_expert_blob

_FILE_HDR_FMT = "<8sIIQBB6s32s"
_SECTION_FMT = "<64sQQ32sB15s"
_PART_FMT = "<Q32s"
_MAX_SECTIONS = (BASALT_HEADER_BYTES - 64) // 128


@dataclass(frozen=True)
class BasaltSection:
    name: str
    offset: int
    size: int
    sha256: str
    part: int
    part_path: Path


@dataclass(frozen=True)
class DenseStqTensor:
    name: str
    type_id: int
    rate_n: int
    window: int
    n_in: int
    n_out: int
    offset: int
    size: int


@dataclass(frozen=True)
class ExpertBlobRef:
    layer: int
    expert: int
    gu_type: int
    d_type: int
    up_type: int
    offset: int
    size: int


@dataclass(frozen=True)
class ExpertLayout:
    version: int
    n_layers: int
    n_experts: int
    experts: dict[tuple[int, int], ExpertBlobRef]
    layer_offsets: dict[int, int]
    layer_max_blob: dict[int, int]
    total_bytes: int


def compute_basalt_pack_id(table: list[tuple[str, int, int, int, bytes]]) -> bytes:
    """Compute Basalt's multi-part pack_id: SHA-256 of `(name, part, offset, bytes, sha256)` entries."""
    h = hashlib.sha256()
    for name, part, off, size, digest in table:
        h.update(name.encode("utf-8") + b"\x00" + struct.pack("<BQQ", part, off, size) + digest)
    return h.digest()


def _as_positive_int(val: Any) -> int | None:
    if isinstance(val, bool) or val is None:
        return None
    try:
        iv = int(val)
    except (TypeError, ValueError):
        return None
    return iv if iv > 0 else None


def parse_experts_layout_text(text: str, *, n_experts: int | None = None) -> ExpertLayout:
    """Parse Basalt `experts.layout` v6/v7/v8 text into verified per-(layer, expert) blob offsets."""
    version = 0
    resolved_n_experts = _as_positive_int(n_experts) or 0
    layer_rows: dict[int, tuple[int, int, int, int, int]] = {}
    elines: dict[int, dict[int, tuple[int, int, int, int]]] = {}

    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if line.startswith("#"):
            m_ver = re.match(r"#\s*experts\s+v(\d+)", line)
            if m_ver:
                version = int(m_ver.group(1))
                if version > 8:
                    raise ValueError(f"Unsupported experts.layout version v{version} (max v8)")
            m_ne = re.search(r"\(n_expert\s+(\d+)\)", line)
            if m_ne:
                resolved_n_experts = int(m_ne.group(1))
            continue

        parts = line.split()
        if version >= 8 and parts[0] == "e":
            if len(parts) < 7:
                raise ValueError(f"Malformed v8 per-expert line: {raw_line!r}")
            layer, expert = int(parts[1]), int(parts[2])
            gt, dt, ut, blob = int(parts[3]), int(parts[4]), int(parts[5]), int(parts[6])
            if layer < 0 or expert < 0 or blob <= 0:
                raise ValueError(f"Out-of-range v8 per-expert line: {raw_line!r}")
            layer_map = elines.setdefault(layer, {})
            if expert in layer_map:
                raise ValueError(f"Duplicate v8 expert {expert} in layer {layer}")
            layer_map[expert] = (gt, dt, ut, blob)
            if resolved_n_experts == 0 or (n_experts is None and expert + 1 > resolved_n_experts):
                resolved_n_experts = max(resolved_n_experts, expert + 1)
            continue

        if len(parts) < (6 if version >= 7 else 5):
            raise ValueError(f"Malformed layer line in experts.layout: {raw_line!r}")
        layer = int(parts[0])
        gt, dt = int(parts[1]), int(parts[2])
        off, blob = int(parts[3]), int(parts[4])
        ut = int(parts[5]) if version >= 7 else gt
        if layer < 0 or off < 0 or blob <= 0:
            raise ValueError(f"Out-of-range layer line in experts.layout: {raw_line!r}")
        if layer in layer_rows:
            raise ValueError(f"Duplicate layer {layer} in experts.layout")
        layer_rows[layer] = (gt, dt, ut, off, blob)

    if not layer_rows:
        raise ValueError("experts.layout contains no layer definitions")
    if resolved_n_experts <= 0:
        raise ValueError("experts.layout missing n_expert count (neither in header nor pack meta)")

    unknown_e_layers = set(elines.keys()) - set(layer_rows.keys())
    if unknown_e_layers:
        raise ValueError(f"v8 per-expert lines reference unknown layer(s): {sorted(unknown_e_layers)}")

    n_layers = max(layer_rows) + 1
    experts: dict[tuple[int, int], ExpertBlobRef] = {}
    layer_offsets: dict[int, int] = {}
    layer_max_blob: dict[int, int] = {}
    expected_layer_off = 0

    for layer in range(n_layers):
        if layer not in layer_rows:
            raise ValueError(f"experts.layout missing layer {layer}")
        gt, dt, ut, layer_off, max_blob = layer_rows[layer]
        if layer_off != expected_layer_off:
            raise ValueError(
                f"experts.layout layer {layer} offset {layer_off} is not contiguous (expected {expected_layer_off})"
            )
        layer_offsets[layer] = layer_off
        layer_max_blob[layer] = max_blob

        if layer in elines:
            if len(elines[layer]) != resolved_n_experts:
                raise ValueError(
                    f"experts.layout layer {layer} lists {len(elines[layer])} experts, expected {resolved_n_experts}"
                )
            running = layer_off
            max_seen = 0
            for ex in range(resolved_n_experts):
                if ex not in elines[layer]:
                    raise ValueError(f"Missing v8 expert {ex} in layer {layer}")
                e_gt, e_dt, e_ut, e_blob = elines[layer][ex]
                if e_blob > max_blob:
                    raise ValueError(
                        f"experts.layout layer {layer} expert {ex} blob {e_blob} exceeds layer max_blob {max_blob}"
                    )
                experts[(layer, ex)] = ExpertBlobRef(layer, ex, e_gt, e_dt, e_ut, running, e_blob)
                running += e_blob
                if e_blob > max_seen:
                    max_seen = e_blob
            if max_seen != max_blob:
                raise ValueError(
                    f"experts.layout layer {layer} max_blob {max_blob} != widest expert {max_seen}"
                )
            expected_layer_off = running
        else:
            for ex in range(resolved_n_experts):
                experts[(layer, ex)] = ExpertBlobRef(layer, ex, gt, dt, ut, layer_off + ex * max_blob, max_blob)
            expected_layer_off = layer_off + resolved_n_experts * max_blob

    return ExpertLayout(
        version=version,
        n_layers=n_layers,
        n_experts=resolved_n_experts,
        experts=experts,
        layer_offsets=layer_offsets,
        layer_max_blob=layer_max_blob,
        total_bytes=expected_layer_off,
    )


def _part_path_for(part1: Path, part_idx: int) -> Path:
    if part_idx == 0:
        return part1
    stem = part1.name
    if not stem.endswith("-01.basalt"):
        raise ValueError(f"Multi-part pack must start at NAME-01.basalt, got {stem!r}")
    return part1.with_name(stem[: -len("-01.basalt")] + f"-{part_idx + 1:02d}.basalt")


class BasaltPackReader:
    """Read-only `.basalt` v2/v3 container reader with PAIR1 dense and MoE helpers."""

    def __init__(self, path: str | Path):
        self.path = Path(path)
        if not self.path.is_file():
            raise FileNotFoundError(f".basalt file not found: {self.path}")

        raw_hdr = self._read_exact(self.path, 0, BASALT_HEADER_BYTES)
        magic, version, n_sections, file_bytes, part, extra_parts, _res, pack_id = struct.unpack_from(
            _FILE_HDR_FMT, raw_hdr, 0
        )
        if magic != BASALT_MAGIC:
            raise ValueError(f"{self.path.name}: bad magic {magic!r} (expected {BASALT_MAGIC!r})")
        if version not in (2, 3):
            raise ValueError(f"{self.path.name}: unsupported .basalt version {version} (expected 2 or 3)")
        if part != 0:
            raise ValueError(f"{self.path.name}: not part 1 (header part={part})")
        if version == 2 and extra_parts != 0:
            raise ValueError(f"{self.path.name}: v2 pack cannot declare extra_parts={extra_parts}")
        if n_sections > _MAX_SECTIONS:
            raise ValueError(f"{self.path.name}: n_sections={n_sections} exceeds max {_MAX_SECTIONS}")
        actual_size = self.path.stat().st_size
        if actual_size != file_bytes:
            raise ValueError(f"{self.path.name}: file size {actual_size} != header file_bytes {file_bytes}")

        self.version: int = version
        self.pack_id: bytes = pack_id
        self.part_paths: list[Path] = [self.path]
        self.part_sizes: list[int] = [file_bytes]

        part_table_off = 64 + n_sections * 128
        if part_table_off + extra_parts * 40 > BASALT_HEADER_BYTES:
            raise ValueError(f"{self.path.name}: part table overflows 64 KiB header")

        for i in range(extra_parts):
            p_bytes, p_id = struct.unpack_from(_PART_FMT, raw_hdr, part_table_off + i * 40)
            pp = _part_path_for(self.path, i + 1)
            if not pp.is_file():
                raise FileNotFoundError(f"{pp.name}: missing part {i + 2}")
            if pp.stat().st_size != p_bytes:
                raise ValueError(f"{pp.name}: truncated (got {pp.stat().st_size}, expected {p_bytes})")
            p_hdr = self._read_exact(pp, 0, 64)
            pm, pv, _pn, pfb, pidx, _pe, _pr, phid = struct.unpack(_FILE_HDR_FMT, p_hdr)
            if pm != BASALT_MAGIC or pv != version or pidx != i + 1 or pfb != p_bytes or phid != p_id or phid != pack_id:
                raise ValueError(f"{pp.name}: not this pack or corrupted part header")
            self.part_paths.append(pp)
            self.part_sizes.append(p_bytes)

        self.sections: dict[str, BasaltSection] = {}
        raw_table: list[tuple[str, int, int, int, bytes]] = []
        for i in range(n_sections):
            name_b, off, size, sha_b, sec_part, _sres = struct.unpack_from(_SECTION_FMT, raw_hdr, 64 + i * 128)
            name = name_b.split(b"\x00", 1)[0].decode("utf-8")
            if sec_part >= len(self.part_paths):
                raise ValueError(f"{self.path.name}: section {name!r} references invalid part {sec_part}")
            if off % BASALT_SECTION_ALIGN != 0:
                raise ValueError(f"{self.path.name}: section {name!r} offset {off} not 2 MiB aligned")
            if off + size > self.part_sizes[sec_part]:
                raise ValueError(f"{self.path.name}: section {name!r} extends past part {sec_part}")
            if name in self.sections:
                raise ValueError(f"{self.path.name}: duplicate section {name!r}")
            raw_table.append((name, sec_part, off, size, sha_b))
            self.sections[name] = BasaltSection(
                name=name,
                offset=off,
                size=size,
                sha256=sha_b.hex(),
                part=sec_part,
                part_path=self.part_paths[sec_part],
            )

        if extra_parts > 0:
            expected_pack_id = compute_basalt_pack_id(raw_table)
            if pack_id != expected_pack_id:
                raise ValueError(f"{self.path.name}: header pack_id does not match section table SHA-256")

        self._meta_cache: dict[str, Any] | None = None
        self._expert_layout_cache: ExpertLayout | None = None

    @staticmethod
    def _read_exact(path: Path, offset: int, size: int) -> bytes:
        with path.open("rb") as f:
            f.seek(offset)
            data = f.read(size)
        if len(data) != size:
            raise ValueError(f"{path.name}: short read at offset {offset} (got {len(data)}, expected {size})")
        return data

    @property
    def pack_bytes(self) -> int:
        return sum(self.part_sizes)

    def read_section(self, name: str) -> bytes:
        sec = self.sections[name]
        return self._read_exact(sec.part_path, sec.offset, sec.size)

    def read_section_slice(self, name: str, rel_offset: int, size: int) -> bytes:
        sec = self.sections[name]
        if rel_offset < 0 or size < 0 or rel_offset + size > sec.size:
            raise ValueError(f"Slice [{rel_offset}, {rel_offset + size}) out of bounds for section {name!r} ({sec.size} B)")
        return self._read_exact(sec.part_path, sec.offset + rel_offset, size)

    def verify_section_sha256(self, name: str, *, chunk_bytes: int = 4 << 20) -> bool:
        sec = self.sections[name]
        h = hashlib.sha256()
        remaining = sec.size
        with sec.part_path.open("rb") as f:
            f.seek(sec.offset)
            while remaining > 0:
                buf = f.read(min(chunk_bytes, remaining))
                if not buf:
                    raise ValueError(f"{sec.part_path.name}: unexpected EOF hashing section {name!r}")
                h.update(buf)
                remaining -= len(buf)
        return h.hexdigest() == sec.sha256

    @property
    def meta(self) -> dict[str, Any]:
        if self._meta_cache is None:
            if "meta" not in self.sections:
                self._meta_cache = {}
            else:
                self._meta_cache = json.loads(self.read_section("meta").decode("utf-8"))
        return self._meta_cache

    def _lookup_kv_int(self, suffix: str) -> int | None:
        kv = self.meta.get("gguf_kv")
        if not isinstance(kv, dict):
            return None
        arch = str(kv.get("general.architecture") or self.meta.get("arch") or "")
        if arch:
            v = _as_positive_int(kv.get(f"{arch}.{suffix}"))
            if v is not None:
                return v
        for k, raw in kv.items():
            if isinstance(k, str) and (k == suffix or k.endswith(f".{suffix}")):
                v = _as_positive_int(raw)
                if v is not None:
                    return v
        return None

    def expert_count(self) -> int | None:
        """Infer MoE routed expert count from `meta.geometry`, `meta.expert_geometry`, or `meta.gguf_kv`."""
        for block_key in ("geometry", "expert_geometry"):
            blk = self.meta.get(block_key)
            if isinstance(blk, dict):
                for key in ("expert_count", "n_expert"):
                    v = _as_positive_int(blk.get(key))
                    if v is not None:
                        return v
        return self._lookup_kv_int("expert_count")

    def expert_geometry(self) -> tuple[int, int] | None:
        """Infer `(n_embd, n_ff)` from `meta.geometry`, `meta.expert_geometry`, or `meta.gguf_kv`."""
        for block_key in ("geometry", "expert_geometry"):
            blk = self.meta.get(block_key)
            if isinstance(blk, dict):
                ne = _as_positive_int(blk.get("embedding_length")) or _as_positive_int(blk.get("n_embd"))
                nf = (
                    _as_positive_int(blk.get("expert_feed_forward_length"))
                    or _as_positive_int(blk.get("n_ff"))
                    or _as_positive_int(blk.get("feed_forward_length"))
                )
                if ne is not None and nf is not None:
                    return ne, nf
        ne = self._lookup_kv_int("embedding_length")
        nf = self._lookup_kv_int("expert_feed_forward_length") or self._lookup_kv_int("feed_forward_length")
        if ne is not None and nf is not None:
            return ne, nf
        return None

    def list_dense_pair1_tensors(self) -> dict[str, DenseStqTensor]:
        """Return all dense PAIR1 tensors indexed in `meta.tensors` (`section == 'stq'`)."""
        out: dict[str, DenseStqTensor] = {}
        tensors = self.meta.get("tensors") or {}
        if not isinstance(tensors, dict):
            return out
        for name, td in tensors.items():
            if not isinstance(td, dict):
                continue
            tid = int(td.get("type_id", 0))
            if not is_pair1_type(tid):
                continue
            info = pair1_type_info(tid)
            section = str(td.get("section", "gguf"))
            if section != "stq":
                raise ValueError(f"Dense PAIR1 tensor {name!r} must be in section 'stq', got {section!r}")
            shape = td.get("shape") or []
            if len(shape) != 2:
                raise ValueError(f"Dense PAIR1 tensor {name!r} must have 2-D shape [K, rows], got {shape!r}")
            n_in, n_out = int(shape[0]), int(shape[1])
            offset = int(td["offset"])
            size = int(td["bytes"])
            if offset % STQ_TENSOR_ALIGN != 0:
                raise ValueError(f"Dense PAIR1 tensor {name!r} offset {offset} not {STQ_TENSOR_ALIGN}-byte aligned")
            expected = pair1_dense_blob_bytes(n_out, n_in, info.rate_n)
            if size != expected:
                raise ValueError(f"Dense PAIR1 tensor {name!r} size {size} != expected {expected}")
            if "rate_n" in td and int(td["rate_n"]) != info.rate_n:
                raise ValueError(f"Dense PAIR1 tensor {name!r} rate_n {td['rate_n']} != type_id rate {info.rate_n}")
            out[name] = DenseStqTensor(name, tid, info.rate_n, info.window, n_in, n_out, offset, size)
        return out

    def read_dense_scales(self, name: str) -> tuple[np.ndarray, np.ndarray]:
        """Read only the FP16 `(suh, svh)` scale tail of a dense `stq` tensor."""
        t = self.list_dense_pair1_tensors()[name]
        tail_bytes = 2 * (t.n_in + t.n_out)
        raw = self.read_section_slice("stq", t.offset + t.size - tail_bytes, tail_bytes)
        suh = np.frombuffer(raw[: 2 * t.n_in], dtype="<f2").copy()
        svh = np.frombuffer(raw[2 * t.n_in :], dtype="<f2").copy()
        return suh, svh

    def dequant_dense_tensor(self, name: str, *, out_dtype: np.dtype | type = np.float32) -> np.ndarray:
        tensors = self.list_dense_pair1_tensors()
        t = tensors[name]
        blob = self.read_section_slice("stq", t.offset, t.size)
        return dequant_dense_blob(blob, t.type_id, t.n_out, t.n_in, out_dtype=out_dtype)

    @property
    def expert_layout(self) -> ExpertLayout | None:
        if self._expert_layout_cache is None and "experts.layout" in self.sections:
            text = self.read_section("experts.layout").decode("utf-8")
            self._expert_layout_cache = parse_experts_layout_text(text, n_experts=self.expert_count())
        return self._expert_layout_cache

    def read_expert_scales(self, layer: int, expert: int, *, n_embd: int, n_ff: int) -> np.ndarray:
        """Read only the `6 * (n_embd + n_ff)`-byte FP16 scale tail of a MoE PAIR1 expert."""
        layout = self.expert_layout
        if layout is None:
            raise KeyError("Pack has no experts.layout section")
        ref = layout.experts[(layer, expert)]
        tail_bytes = 6 * (n_embd + n_ff)
        raw = self.read_section_slice("experts", ref.offset + ref.size - tail_bytes, tail_bytes)
        return np.frombuffer(raw, dtype="<f2").copy()

    def dequant_expert(
        self,
        layer: int,
        expert: int,
        *,
        n_embd: int | None = None,
        n_ff: int | None = None,
        out_dtype: np.dtype | type = np.float32,
    ) -> dict[str, np.ndarray]:
        layout = self.expert_layout
        if layout is None:
            raise KeyError("Pack has no experts.layout section")
        if n_embd is None or n_ff is None:
            geo = self.expert_geometry()
            if geo is None:
                raise ValueError("Cannot infer (n_embd, n_ff) from pack meta; pass explicitly")
            n_embd, n_ff = geo
        ref = layout.experts[(layer, expert)]
        expected = pair1_expert_blob_bytes(n_embd, n_ff, ref.gu_type, ref.d_type, ref.up_type)
        if ref.size != expected:
            raise ValueError(f"Expert ({layer}, {expert}) size {ref.size} != expected {expected}")
        blob = self.read_section_slice("experts", ref.offset, ref.size)
        return dequant_expert_blob(
            blob, ref.gu_type, ref.d_type, n_embd, n_ff, up_type=ref.up_type, out_dtype=out_dtype
        )
