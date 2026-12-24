# SPDX-License-Identifier: Apache-2.0 OR MIT
# Copyright (c) 2026 florian862-art and skalith contributors
"""Standalone CPU reference dequantizer for PAIR1 v8 trellis tensors (NumPy only)."""
from __future__ import annotations

import numpy as np

from .constants import (
    HADAMARD_BLOCK,
    PAIR1_SCALE,
    PairRow,
    pair1_dense_blob_bytes,
    pair1_expert_blob_bytes,
    pair1_row,
    pair1_trellis_bytes,
    pair1_type_info,
    validate_geometry,
)

# Precomputed tensorCorePerm for pair indices j = 0..127 inside a 16x16 tile:
#   in_local  = 2 * ((j // 4) % 4) + 8 * (j % 2)
#   out_local = (j // 16) + 8 * ((j % 4) // 2)
_J = np.arange(128, dtype=np.int32)
TILE_IN_LOCAL: np.ndarray = 2 * ((_J // 4) % 4) + 8 * (_J % 2)
TILE_OUT_LOCAL: np.ndarray = (_J // 16) + 8 * ((_J % 4) // 2)
_INV_SQRT_128: float = 1.0 / float(np.sqrt(float(HADAMARD_BLOCK)))


def _make_hadamard_128() -> np.ndarray:
    """Normalized 128x128 Sylvester-Hadamard matrix (symmetric, orthogonal, FP64)."""
    h = np.array([[1.0]], dtype=np.float64)
    while h.shape[0] < HADAMARD_BLOCK:
        h = np.block([[h, h], [h, -h]])
    return h * _INV_SQRT_128


H128_F64: np.ndarray = _make_hadamard_128()


def rotl32(v: np.ndarray | int, r: int) -> np.ndarray | int:
    """32-bit unsigned left rotation."""
    if isinstance(v, np.ndarray):
        u = v.astype(np.uint32, copy=False)
        return ((u << np.uint32(r)) | (u >> np.uint32(32 - r))).astype(np.uint32)
    u = int(v) & 0xFFFFFFFF
    return ((u << r) | (u >> (32 - r))) & 0xFFFFFFFF


def half_sum_scaled_u16(h: np.ndarray) -> np.ndarray:
    """Bit-exact PAIR1 halfSumScaled: f16(f16(lo) + f16(hi)) * 4096 -> raw uint16 FP16 bits."""
    u = np.asarray(h, dtype=np.uint32)
    lo = (u & np.uint32(0xFFFF)).astype(np.uint16).view(np.float16).astype(np.float32)
    hi = ((u >> np.uint32(16)) & np.uint32(0xFFFF)).astype(np.uint16).view(np.float16).astype(np.float32)
    sum_f16 = (lo + hi).astype(np.float16)
    scaled_f16 = (sum_f16.astype(np.float32) * np.float32(PAIR1_SCALE)).astype(np.float16)
    return scaled_f16.view(np.uint16)


def decode_pair_u16(codeword: int, row: PairRow) -> tuple[int, int]:
    """Decode one 16-bit or 18-bit codeword to its two raw IEEE-754 binary16 bit patterns."""
    prod = (int(codeword) * row.mult) & 0xFFFFFFFF
    rprod = int(rotl32(prod, row.rot))
    w0 = int(half_sum_scaled_u16(np.uint32(prod & row.mask0)))
    w1 = int(half_sum_scaled_u16(np.uint32(rprod & row.mask1)))
    return w0, w1


def decode_pairs_f32(codewords: np.ndarray, row: PairRow) -> tuple[np.ndarray, np.ndarray]:
    """Vectorized bit-exact PAIR1 codebook decode returning `(w0, w1)` as float32."""
    cw = np.asarray(codewords, dtype=np.uint32)
    prod = (cw * np.uint32(row.mult)).astype(np.uint32)
    rprod = rotl32(prod, row.rot)
    w0 = half_sum_scaled_u16(prod & np.uint32(row.mask0)).view(np.float16).astype(np.float32)
    w1 = half_sum_scaled_u16(rprod & np.uint32(row.mask1)).view(np.float16).astype(np.float32)
    return w0, w1


def extract_tile_codewords(tile_words: np.ndarray, rate_n: int, window: int) -> np.ndarray:
    """Extract 128 tail-biting codewords per tile from uint32 words of shape `(..., rate_n // 2)`."""
    nw = rate_n // 2
    words = np.asarray(tile_words, dtype="<u4")
    if words.shape[-1] != nw:
        raise ValueError(f"Expected trailing uint32 word count {nw} for rate_n={rate_n}, got {words.shape[-1]}")
    e = ((2 * _J + 2) * rate_n) >> 4
    hi = (e - 1) // 32
    lo = (hi + nw - 1) % nw
    shift = ((hi + 1) * 32 - e).astype(np.uint64)
    mask = np.uint64((1 << window) - 1)
    a = words[..., lo].astype(np.uint64)
    b = words[..., hi].astype(np.uint64)
    v = (a << np.uint64(32)) | b
    return ((v >> shift) & mask).astype(np.uint32)


def hadamard128(x: np.ndarray, *, axis: int = -1) -> np.ndarray:
    """Apply block-wise normalized 128-point Sylvester-Hadamard transform along `axis` in FP64."""
    arr = np.asarray(x, dtype=np.float64)
    ax = axis % arr.ndim
    dim = arr.shape[ax]
    if dim <= 0 or (dim % HADAMARD_BLOCK) != 0:
        raise ValueError(f"Axis {axis} length {dim} must be a positive multiple of {HADAMARD_BLOCK}")
    moved = np.moveaxis(arr, ax, -1)
    orig_shape = moved.shape
    blocks = moved.reshape(*orig_shape[:-1], dim // HADAMARD_BLOCK, HADAMARD_BLOCK)
    out = blocks @ H128_F64  # H128 is symmetric: H128 == H128.T
    return np.moveaxis(out.reshape(orig_shape), -1, ax)


def dequant_inner(
    trellis: bytes | bytearray | memoryview | np.ndarray,
    type_id: int,
    n_out: int,
    n_in: int,
) -> np.ndarray:
    """Decode pair-major PAIR1 trellis bytes to inner matrix `[n_out, n_in]` (float32, exact FP16 values)."""
    info = pair1_type_info(type_id)
    expected = pair1_trellis_bytes(n_out, n_in, info.rate_n)
    raw = np.frombuffer(trellis, dtype=np.uint8) if not isinstance(trellis, np.ndarray) else trellis.view(np.uint8).ravel()
    if raw.size != expected:
        raise ValueError(f"Trellis byte size mismatch: got {raw.size}, expected {expected} for type_id={type_id} shape=({n_out}, {n_in})")

    it = n_in // 16
    ot = n_out // 16
    nw = info.rate_n // 2

    # Zero-copy pair-major view: [OT/2, IT, 2, nw] little-endian uint32
    if isinstance(trellis, np.ndarray):
        raw_u8 = np.ascontiguousarray(trellis).view(np.uint8).ravel()
        words = raw_u8.view("<u4").reshape(ot // 2, it, 2, nw)
    else:
        words = np.frombuffer(trellis, dtype="<u4").reshape(ot // 2, it, 2, nw)
    cw = extract_tile_codewords(words, info.rate_n, info.window)  # [OT/2, IT, 2, 128]
    w0, w1 = decode_pairs_f32(cw, pair1_row(info.rate_n))

    tiles = np.empty((ot // 2, it, 2, 16, 16), dtype=np.float32)  # [..., out_local, in_local]
    tiles[..., TILE_OUT_LOCAL, TILE_IN_LOCAL] = w0
    tiles[..., TILE_OUT_LOCAL, TILE_IN_LOCAL + 1] = w1

    # Reorder [OT/2, IT, 2, 16_out, 16_in] -> [OT/2, 2, 16_out, IT, 16_in] -> [n_out, n_in]
    return tiles.transpose(0, 2, 3, 1, 4).reshape(n_out, n_in).copy()


def dequant_matrix(
    trellis: bytes | bytearray | memoryview | np.ndarray,
    suh: np.ndarray,
    svh: np.ndarray,
    type_id: int,
    n_out: int,
    n_in: int,
    *,
    out_dtype: np.dtype | type = np.float32,
) -> np.ndarray:
    """Reconstruct dense weight matrix `W = diag(svh) @ H_128 @ inner @ H_128 @ diag(suh)` of shape `[n_out, n_in]`."""
    validate_geometry(n_out, n_in)
    suh_f64 = np.asarray(suh, dtype=np.float64)
    svh_f64 = np.asarray(svh, dtype=np.float64)
    if suh_f64.shape != (n_in,):
        raise ValueError(f"Expected suh shape ({n_in},), got {suh_f64.shape}")
    if svh_f64.shape != (n_out,):
        raise ValueError(f"Expected svh shape ({n_out},), got {svh_f64.shape}")

    inner = dequant_inner(trellis, type_id, n_out, n_in).astype(np.float64)
    rotated = hadamard128(hadamard128(inner, axis=1), axis=0)
    w = (svh_f64[:, None] * rotated) * suh_f64[None, :]
    return w.astype(out_dtype, copy=False)


def dequant_dense_blob(
    blob: bytes | bytearray | memoryview,
    type_id: int,
    n_out: int,
    n_in: int,
    *,
    out_dtype: np.dtype | type = np.float32,
) -> np.ndarray:
    """Dequantize a `.basalt` dense `stq` blob `[trellis | suh[n_in] f16 | svh[n_out] f16]`."""
    info = pair1_type_info(type_id)
    expected = pair1_dense_blob_bytes(n_out, n_in, info.rate_n)
    mv = memoryview(blob)
    if len(mv) != expected:
        raise ValueError(f"Dense PAIR1 blob size mismatch: got {len(mv)}, expected {expected}")
    t_bytes = pair1_trellis_bytes(n_out, n_in, info.rate_n)
    suh_end = t_bytes + 2 * n_in
    suh = np.frombuffer(mv[t_bytes:suh_end], dtype="<f2")
    svh = np.frombuffer(mv[suh_end:], dtype="<f2")
    return dequant_matrix(mv[:t_bytes], suh, svh, type_id, n_out, n_in, out_dtype=out_dtype)


def dequant_expert_blob(
    blob: bytes | bytearray | memoryview,
    gu_type: int,
    d_type: int,
    n_embd: int,
    n_ff: int,
    *,
    up_type: int | None = None,
    out_dtype: np.dtype | type = np.float32,
) -> dict[str, np.ndarray]:
    """Dequantize a `.basalt` MoE expert blob into `{'gate': [F, E], 'up': [F, E], 'down': [E, F]}`."""
    u_type = gu_type if up_type is None else up_type
    expected = pair1_expert_blob_bytes(n_embd, n_ff, gu_type, d_type, u_type)
    mv = memoryview(blob)
    if len(mv) != expected:
        raise ValueError(f"Expert PAIR1 blob size mismatch: got {len(mv)}, expected {expected}")

    g_bytes = pair1_trellis_bytes(n_ff, n_embd, pair1_type_info(gu_type).rate_n)
    u_bytes = pair1_trellis_bytes(n_ff, n_embd, pair1_type_info(u_type).rate_n)
    d_bytes = pair1_trellis_bytes(n_embd, n_ff, pair1_type_info(d_type).rate_n)

    p0 = 0
    p1 = p0 + g_bytes
    p2 = p1 + u_bytes
    p3 = p2 + d_bytes

    def _f16(off: int, count: int) -> tuple[np.ndarray, int]:
        end = off + 2 * count
        return np.frombuffer(mv[off:end], dtype="<f2"), end

    suh_g, cur = _f16(p3, n_embd)
    svh_g, cur = _f16(cur, n_ff)
    suh_u, cur = _f16(cur, n_embd)
    svh_u, cur = _f16(cur, n_ff)
    suh_d, cur = _f16(cur, n_ff)
    svh_d, cur = _f16(cur, n_embd)
    assert cur == expected

    return {
        "gate": dequant_matrix(mv[p0:p1], suh_g, svh_g, gu_type, n_ff, n_embd, out_dtype=out_dtype),
        "up": dequant_matrix(mv[p1:p2], suh_u, svh_u, u_type, n_ff, n_embd, out_dtype=out_dtype),
        "down": dequant_matrix(mv[p2:p3], suh_d, svh_d, d_type, n_embd, n_ff, out_dtype=out_dtype),
    }
