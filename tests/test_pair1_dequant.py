# SPDX-License-Identifier: Apache-2.0 OR MIT
# Copyright (c) 2026 florian862-art and skalith contributors
"""CPU-only unit & conformance tests for the PAIR1 v8 reference dequantizer."""
from __future__ import annotations

import hashlib
import json
import struct
from pathlib import Path

import numpy as np
import pytest

from skalith import (
    ALL_PAIR1_TYPE_IDS,
    PAIR1_ROWS,
    decode_pair_u16,
    decode_pairs_f32,
    dequant_dense_blob,
    dequant_expert_blob,
    dequant_inner,
    dequant_matrix,
    hadamard128,
    half_sum_scaled_u16,
    is_pair1_type,
    pair1_dense_blob_bytes,
    pair1_expert_blob_bytes,
    pair1_row,
    pair1_trellis_bytes,
    pair1_type_id,
    pair1_type_info,
    rotl32,
)
from skalith.dequant import H128_F64

VECTORS_PATH = Path(__file__).resolve().parent.parent / "vectors" / "pair1_v8_conformance.json"


def _int_half_signed(raw: int, mask_abs: int) -> int:
    """Pure-integer FP16 half decode scaled by 2^24 (matches Basalt stq_pair_cpu.cpp bit-for-bit)."""
    x = raw & mask_abs
    u = x + (x - 2048 if x > 2048 else 0)
    mag = u + (u - 4096 if u > 4096 else 0)
    return -mag if (raw & 0x8000) else mag


def _scalar_dequant_inner_reference(trellis: bytes, type_id: int, n_out: int, n_in: int) -> np.ndarray:
    """Independent scalar reference loop matching Basalt stq_pair_cpu.cpp line-for-line."""
    info = pair1_type_info(type_id)
    n = info.rate_n
    window = info.window
    nw = n // 2
    row = pair1_row(n)
    it = n_in // 16
    ot = n_out // 16
    mask = (1 << window) - 1
    out = np.empty((n_out, n_in), dtype=np.float32)

    for nt in range(ot):
        for kt in range(it):
            tile_off = ((nt // 2) * it + kt) * 4 * n + (nt % 2) * 2 * n
            words = struct.unpack_from(f"<{nw}I", trellis, tile_off)
            for j in range(128):
                e = ((2 * j + 2) * n) >> 4
                hi = (e - 1) // 32
                lo = (hi + nw - 1) % nw
                v = (words[lo] << 32) | words[hi]
                cw = (v >> ((hi + 1) * 32 - e)) & mask
                w0_u16, w1_u16 = decode_pair_u16(cw, row)
                w0 = float(np.uint16(w0_u16).view(np.float16))
                w1 = float(np.uint16(w1_u16).view(np.float16))
                in_local = 2 * ((j // 4) % 4) + 8 * (j % 2)
                out_local = (j // 16) + 8 * ((j % 4) // 2)
                out[16 * nt + out_local, 16 * kt + in_local] = w0
                out[16 * nt + out_local, 16 * kt + in_local + 1] = w1
    return out


def test_type_registry_all_36_types() -> None:
    assert len(ALL_PAIR1_TYPE_IDS) == 36
    seen = set()
    for tid in ALL_PAIR1_TYPE_IDS:
        assert is_pair1_type(tid)
        info = pair1_type_info(tid)
        assert pair1_type_id(info.rate_n, info.window) == tid
        assert (info.rate_n, info.window) not in seen
        seen.add((info.rate_n, info.window))
    assert not is_pair1_type(191)
    assert not is_pair1_type(228)
    with pytest.raises(ValueError):
        pair1_type_info(191)
    with pytest.raises(ValueError):
        pair1_type_id(42, window=18)


def test_codebook_bit_exact_against_pure_integer_and_rot3_equivalence() -> None:
    """Verify every 16-bit codeword across all 25 PAIR1_ROWS against integer exactness and rot=3 swap."""
    all_cw = np.arange(65536, dtype=np.uint32)
    for idx, row in enumerate(PAIR1_ROWS):
        w0_f32, w1_f32 = decode_pairs_f32(all_cw, row)

        # Every decoded weight must be an exact integer multiple of 1/4096 with |w * 4096| <= 15464
        q0 = w0_f32 * 4096.0
        q1 = w1_f32 * 4096.0
        assert np.array_equal(q0, np.trunc(q0)), f"Row {idx} w0 not exact multiple of 1/4096"
        assert np.array_equal(q1, np.trunc(q1)), f"Row {idx} w1 not exact multiple of 1/4096"
        assert np.max(np.abs(q0)) <= 15464.0
        assert np.max(np.abs(q1)) <= 15464.0

        # Verify CUDA rot=3 half-swapped mask1 equivalence bit-for-bit across all 65536 codewords
        prod = (all_cw * np.uint32(row.mult)).astype(np.uint32)
        w1_direct = half_sum_scaled_u16(rotl32(prod, row.rot) & np.uint32(row.mask1))
        w1_rot3 = half_sum_scaled_u16(rotl32(prod, 3) & np.uint32(row.mask1_rot3))
        assert np.array_equal(w1_direct, w1_rot3)

        # Spot-check against Basalt's pure-integer int_half_signed unrounded sum:
        # rounding (iq / 4096.0) to binary16 must match decode_pair_u16 bit-for-bit!
        m0_lo, m0_hi = row.mask0 & 0x0FFF, (row.mask0 >> 16) & 0x0FFF
        m1_lo, m1_hi = row.mask1 & 0x0FFF, (row.mask1 >> 16) & 0x0FFF
        for cw in (0, 1, 17, 1023, 32768, 54321, 65535):
            p = (cw * row.mult) & 0xFFFFFFFF
            rp = int(rotl32(p, row.rot))
            iq0 = _int_half_signed(p & 0xFFFF, m0_lo) + _int_half_signed((p >> 16) & 0xFFFF, m0_hi)
            iq1 = _int_half_signed(rp & 0xFFFF, m1_lo) + _int_half_signed((rp >> 16) & 0xFFFF, m1_hi)
            w0_u16, w1_u16 = decode_pair_u16(cw, row)
            assert int(np.float16(iq0 / 4096.0).view(np.uint16)) == w0_u16
            assert int(np.float16(iq1 / 4096.0).view(np.uint16)) == w1_u16


def test_hadamard128_orthogonal_and_symmetric() -> None:
    ident = H128_F64 @ H128_F64.T
    assert np.allclose(H128_F64, H128_F64.T, atol=1e-15)
    assert np.allclose(ident, np.eye(128), atol=1e-13)

    rng = np.random.default_rng(42)
    x = rng.standard_normal((3, 256))
    y = hadamard128(hadamard128(x, axis=1), axis=1)
    assert np.allclose(y, x, atol=1e-12)


@pytest.mark.parametrize("type_id", [192, 200, 212, 213, 216, 217, 222, 227])
def test_vectorized_matches_scalar_reference_across_groups(type_id: int) -> None:
    info = pair1_type_info(type_id)
    n_out, n_in = 128, 256
    rng = np.random.default_rng(seed=500 + type_id)
    trellis = rng.integers(0, 256, size=pair1_trellis_bytes(n_out, n_in, info.rate_n), dtype=np.uint8).tobytes()

    vec = dequant_inner(trellis, type_id, n_out, n_in)
    ref = _scalar_dequant_inner_reference(trellis, type_id, n_out, n_in)
    assert np.array_equal(vec, ref), f"Bit mismatch for type_id={type_id}"


def test_linear_operator_matches_basalt_inference_chain() -> None:
    """Verify `W @ x == svh * H_128(inner @ H_128(suh * x))` for dense and MoE blobs."""
    rng = np.random.default_rng(seed=2026)
    n_in, n_out = 256, 128
    tid = 220  # W18 n=50
    info = pair1_type_info(tid)
    trellis = rng.integers(0, 256, size=pair1_trellis_bytes(n_out, n_in, info.rate_n), dtype=np.uint8).tobytes()
    suh = rng.uniform(-2.0, 2.0, size=n_in).astype(np.float16)
    svh = rng.uniform(-2.0, 2.0, size=n_out).astype(np.float16)

    blob = trellis + suh.astype("<f2").tobytes() + svh.astype("<f2").tobytes()
    assert len(blob) == pair1_dense_blob_bytes(n_out, n_in, info.rate_n)

    W = dequant_dense_blob(blob, tid, n_out, n_in, out_dtype=np.float64)
    inner = dequant_inner(trellis, tid, n_out, n_in).astype(np.float64)

    x = rng.standard_normal(n_in)
    y_mat = W @ x
    xr = hadamard128(x * suh.astype(np.float64), axis=0)
    u = inner @ xr
    y_chain = hadamard128(u, axis=0) * svh.astype(np.float64)
    assert np.allclose(y_mat, y_chain, atol=1e-11, rtol=1e-11)


def test_dequant_expert_blob_mixed_rates() -> None:
    rng = np.random.default_rng(seed=777)
    n_embd, n_ff = 128, 256
    gu_type, d_type = 214, 221  # Sub-24 n=18 for gate/up, W18 n=52 for down
    g_t = rng.integers(0, 256, size=pair1_trellis_bytes(n_ff, n_embd, pair1_type_info(gu_type).rate_n), dtype=np.uint8).tobytes()
    u_t = rng.integers(0, 256, size=pair1_trellis_bytes(n_ff, n_embd, pair1_type_info(gu_type).rate_n), dtype=np.uint8).tobytes()
    d_t = rng.integers(0, 256, size=pair1_trellis_bytes(n_embd, n_ff, pair1_type_info(d_type).rate_n), dtype=np.uint8).tobytes()
    vecs = [
        rng.uniform(-1, 1, size=n_embd).astype("<f2"),
        rng.uniform(-1, 1, size=n_ff).astype("<f2"),
        rng.uniform(-1, 1, size=n_embd).astype("<f2"),
        rng.uniform(-1, 1, size=n_ff).astype("<f2"),
        rng.uniform(-1, 1, size=n_ff).astype("<f2"),
        rng.uniform(-1, 1, size=n_embd).astype("<f2"),
    ]
    blob = g_t + u_t + d_t + b"".join(v.tobytes() for v in vecs)
    assert len(blob) == pair1_expert_blob_bytes(n_embd, n_ff, gu_type, d_type)

    mats = dequant_expert_blob(blob, gu_type, d_type, n_embd, n_ff)
    assert mats["gate"].shape == (n_ff, n_embd)
    assert mats["up"].shape == (n_ff, n_embd)
    assert mats["down"].shape == (n_embd, n_ff)
    assert np.allclose(mats["gate"], dequant_matrix(g_t, vecs[0], vecs[1], gu_type, n_ff, n_embd))
    assert np.allclose(mats["up"], dequant_matrix(u_t, vecs[2], vecs[3], gu_type, n_ff, n_embd))
    assert np.allclose(mats["down"], dequant_matrix(d_t, vecs[4], vecs[5], d_type, n_embd, n_ff))


def test_conformance_vectors_all_36_types() -> None:
    data = json.loads(VECTORS_PATH.read_text(encoding="utf-8"))
    assert len(data["codebook_vectors"]) == 25
    assert len(data["type_vectors"]) == 36

    for cv in data["codebook_vectors"]:
        row = pair1_row(cv["rate_n"])
        for entry in cv["pairs"]:
            w0, w1 = decode_pair_u16(entry["cw"], row)
            assert f"0x{w0:04x}" == entry["w0_u16"]
            assert f"0x{w1:04x}" == entry["w1_u16"]

    for tv in data["type_vectors"]:
        tid = tv["type_id"]
        n_out, n_in = tv["shape"]
        rng = np.random.default_rng(seed=tv["seed"])
        trellis = rng.integers(0, 256, size=tv["trellis_bytes"], dtype=np.uint8).tobytes()
        suh = rng.uniform(-1.5, 1.5, size=n_in).astype(np.float16)
        svh = rng.uniform(-1.5, 1.5, size=n_out).astype(np.float16)

        inner = dequant_inner(trellis, tid, n_out, n_in)
        digest = hashlib.sha256(inner.astype(np.float16).tobytes()).hexdigest()
        assert digest == tv["inner_f16_sha256"]
        w = dequant_matrix(trellis, suh, svh, tid, n_out, n_in, out_dtype=np.float32)
        assert round(float(np.linalg.norm(w.astype(np.float64))), 6) == tv["w_frobenius_norm"]


def test_w18_exhaustive_262144_codewords() -> None:
    """Verify every single 18-bit codeword (0..262143) across all W18 rates (n=44..64)."""
    all_w18 = np.arange(1 << 18, dtype=np.uint32)
    for n in range(44, 66, 2):
        row = pair1_row(n)
        w0, w1 = decode_pairs_f32(all_w18, row)
        q0 = w0 * 4096.0
        q1 = w1 * 4096.0
        assert np.array_equal(q0, np.trunc(q0))
        assert np.array_equal(q1, np.trunc(q1))
        assert np.max(np.abs(q0)) <= 15464.0
        assert np.max(np.abs(q1)) <= 15464.0
        prod = (all_w18 * np.uint32(row.mult)).astype(np.uint32)
        w1_direct = half_sum_scaled_u16(rotl32(prod, row.rot) & np.uint32(row.mask1))
        w1_rot3 = half_sum_scaled_u16(rotl32(prod, 3) & np.uint32(row.mask1_rot3))
        assert np.array_equal(w1_direct, w1_rot3)


def test_dequant_inner_accepts_bytes_memoryview_and_ndarray() -> None:
    rng = np.random.default_rng(999)
    tid = 204
    raw = rng.integers(0, 256, size=pair1_trellis_bytes(128, 128, 48), dtype=np.uint8)
    b = raw.tobytes()
    a_bytes = dequant_inner(b, tid, 128, 128)
    a_mv = dequant_inner(memoryview(b), tid, 128, 128)
    a_arr = dequant_inner(raw, tid, 128, 128)
    assert np.array_equal(a_bytes, a_mv)
    assert np.array_equal(a_bytes, a_arr)


def test_invalid_inputs_rejected() -> None:
    with pytest.raises(ValueError):
        dequant_inner(b"\x00" * 16, 192, 64, 128)  # n_out not multiple of 128
    with pytest.raises(ValueError):
        dequant_inner(b"\x00" * 16, 192, 128, 128)  # wrong byte length
