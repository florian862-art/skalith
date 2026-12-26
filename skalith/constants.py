# SPDX-License-Identifier: Apache-2.0 OR MIT
# Reference implementation Copyright (c) 2026 florian862-art and skalith contributors
# Upstream format constants: PAIR1_ROWS codebook from beamivalice/sushi (MIT License);
# PAIR1 v8 type-ID registry & .basalt container constants from jesdga95/basalt (MIT License).
# See NOTICE and THIRD_PARTY_LICENSES for full upstream attributions.
"""Normative PAIR1 v8 constants, 36 type IDs, PAIR1_ROWS codebook table, and geometry helpers."""
from __future__ import annotations

from dataclasses import dataclass

HADAMARD_BLOCK: int = 128
TILE_SIZE: int = 16
PAIR1_SCALE: float = 4096.0

# Basalt PAIR1 v8 type-ID registry (36 normative types: 21 W16 + 4 Sub-24 + 11 W18)
PAIR1_W16_BASE: int = 192       # n = 24..64 (even), window = 16 -> IDs 192..212
PAIR1_SUB24_BASE: int = 213     # n = 16..22 (even), window = 16 -> IDs 213..216
PAIR1_W18_BASE: int = 217       # n = 44..64 (even), window = 18 -> IDs 217..227

PAIR1_MIN_N: int = 16
PAIR1_MAX_N: int = 64
PAIR1_W18_MIN_N: int = 44
PAIR1_W18_MAX_N: int = 64

# `.basalt` container constants (v2 / v3)
BASALT_MAGIC: bytes = b"BASALTMF"
BASALT_HEADER_BYTES: int = 64 * 1024
BASALT_SECTION_ALIGN: int = 2 * 1024 * 1024
STQ_TENSOR_ALIGN: int = 256


@dataclass(frozen=True)
class PairRow:
    """One codebook row of PAIR1_ROWS (scale is always 4096.0)."""

    mult: int
    rot: int
    mask0: int
    mask1: int

    @property
    def mask1_rot3(self) -> int:
        """Mask1 with 16-bit halves swapped when rot == 19, collapsing all rows to rot == 3."""
        if self.rot == 19:
            return ((self.mask1 >> 16) | ((self.mask1 & 0xFFFF) << 16)) & 0xFFFFFFFF
        return self.mask1


@dataclass(frozen=True)
class PairTypeInfo:
    """Metadata for one normative PAIR1 v8 type ID."""

    type_id: int
    rate_n: int
    window: int
    group: str

    @property
    def bpw(self) -> float:
        return self.rate_n / 16.0

    @property
    def tile_bytes(self) -> int:
        return 2 * self.rate_n


# 25-row PAIR1_ROWS table for even rates n = 16, 18, ..., 64.
# Rates n = 24..64 verbatim from beamivalice/sushi (MIT); Sub-24 n = 16..22 reuse the n = 24 row
# per jesdga95/basalt's public PAIR1 decoder specification.
PAIR1_ROWS: tuple[PairRow, ...] = (
    PairRow(0x58F41BF3, 3, 0x8ED78C13, 0x8EEE8C03),  # n=16
    PairRow(0x58F41BF3, 3, 0x8ED78C13, 0x8EEE8C03),  # n=18
    PairRow(0x58F41BF3, 3, 0x8ED78C13, 0x8EEE8C03),  # n=20
    PairRow(0x58F41BF3, 3, 0x8ED78C13, 0x8EEE8C03),  # n=22
    PairRow(0x58F41BF3, 3, 0x8ED78C13, 0x8EEE8C03),  # n=24
    PairRow(0x58F41BF3, 3, 0x8ED78C13, 0x8EEE8C03),  # n=26
    PairRow(0x7AA2BE15, 3, 0x8ED78C13, 0x8ECE8C03),  # n=28
    PairRow(0x7B229E11, 3, 0x8ED78C13, 0x8ECE8C03),  # n=30
    PairRow(0x3B22BE15, 3, 0x8ED78C13, 0x8ECE8C03),  # n=32
    PairRow(0x46C63E17, 19, 0x8F9A8E6E, 0x8E258FFE),  # n=34
    PairRow(0x46C63E17, 19, 0x8F9A8E6E, 0x8E258FFE),  # n=36
    PairRow(0x46C63E17, 19, 0x8E6E8F9A, 0x8E258FFE),  # n=38
    PairRow(0x46C63E17, 19, 0x8F9A8E6E, 0x8E258FFE),  # n=40
    PairRow(0xF75D60FF, 19, 0x8E6E8F9A, 0x8E258FFE),  # n=42
    PairRow(0xF75D60FF, 19, 0x8E6E8F9A, 0x8E258FFE),  # n=44
    PairRow(0xF75D60FF, 19, 0x8E6E8F9A, 0x8E258FFE),  # n=46
    PairRow(0xF75D60FF, 19, 0x8E6E8F9A, 0x8E258FFE),  # n=48
    PairRow(0xF75D60FF, 19, 0x8E6E8F9A, 0x8E258FFE),  # n=50
    PairRow(0xF75D60FF, 19, 0x8E6E8F9A, 0x8E258FFE),  # n=52
    PairRow(0xF75D60FF, 19, 0x8E6E8F9A, 0x8E258FFE),  # n=54
    PairRow(0x82439F67, 19, 0x8E6E8F9A, 0x8E258FAE),  # n=56
    PairRow(0xE2C7FC0D, 19, 0x8F408FB0, 0x8F918F89),  # n=58
    PairRow(0xE2C7FC0D, 19, 0x8F408FA0, 0x8F118FC9),  # n=60
    PairRow(0xE2C7FC0D, 19, 0x8F408FA0, 0x8F118FC9),  # n=62
    PairRow(0xE2C7FC0D, 19, 0x8F408FA0, 0x8F118FC9),  # n=64
)

ALL_PAIR1_TYPE_IDS: tuple[int, ...] = tuple(range(192, 228))


def is_pair1_type(type_id: int) -> bool:
    """Return True iff `type_id` is one of the 36 normative PAIR1 v8 type IDs (192..227)."""
    return 192 <= int(type_id) <= 227


def pair1_type_info(type_id: int) -> PairTypeInfo:
    """Resolve `type_id` (192..227) into `(rate_n, window, group)` metadata."""
    tid = int(type_id)
    if 192 <= tid <= 212:
        return PairTypeInfo(tid, 24 + 2 * (tid - 192), 16, "w16")
    if 213 <= tid <= 216:
        return PairTypeInfo(tid, 16 + 2 * (tid - 213), 16, "sub24")
    if 217 <= tid <= 227:
        return PairTypeInfo(tid, 44 + 2 * (tid - 217), 18, "w18")
    raise ValueError(f"Unsupported PAIR1 type_id={type_id!r}; expected 192..227")


def pair1_type_id(rate_n: int, window: int = 16) -> int:
    """Map an even rate `n` and window width (`16` or `18`) to its Basalt type ID."""
    n = int(rate_n)
    w = int(window)
    if n % 2 != 0:
        raise ValueError(f"PAIR1 rate_n must be even, got {rate_n}")
    if w == 16:
        if 24 <= n <= 64:
            return PAIR1_W16_BASE + (n - 24) // 2
        if 16 <= n <= 22:
            return PAIR1_SUB24_BASE + (n - 16) // 2
        raise ValueError(f"W16 rate_n must be in 16..64 (even), got {rate_n}")
    if w == 18:
        if 44 <= n <= 64:
            return PAIR1_W18_BASE + (n - 44) // 2
        raise ValueError(f"W18 rate_n must be in 44..64 (even), got {rate_n}")
    raise ValueError(f"PAIR1 window must be 16 or 18, got {window}")


def pair1_row(rate_n: int) -> PairRow:
    """Return the PAIR1_ROWS codebook row for even rate `n` in 16..64."""
    n = int(rate_n)
    if n < PAIR1_MIN_N or n > PAIR1_MAX_N or (n % 2) != 0:
        raise ValueError(f"PAIR1 rate_n must be even in 16..64, got {rate_n}")
    return PAIR1_ROWS[(n - PAIR1_MIN_N) // 2]


def validate_geometry(n_out: int, n_in: int) -> None:
    """Ensure matrix dimensions are positive multiples of 128 (Hadamard block size)."""
    if n_out <= 0 or n_in <= 0 or (n_out % HADAMARD_BLOCK) != 0 or (n_in % HADAMARD_BLOCK) != 0:
        raise ValueError(
            f"PAIR1 matrix shape ({n_out}, {n_in}) must have positive dimensions divisible by {HADAMARD_BLOCK}"
        )


def pair1_trellis_bytes(n_out: int, n_in: int, rate_n: int) -> int:
    """Exact byte length of a pair-major trellis payload: (n_out * n_in * rate_n) // 128."""
    validate_geometry(n_out, n_in)
    pair1_row(rate_n)
    return (int(n_out) * int(n_in) * int(rate_n)) // 128


def pair1_dense_blob_bytes(n_out: int, n_in: int, rate_n: int) -> int:
    """Exact byte length of a dense PAIR1 blob: [trellis | suh[n_in] f16 | svh[n_out] f16]."""
    return pair1_trellis_bytes(n_out, n_in, rate_n) + 2 * (int(n_in) + int(n_out))


def pair1_expert_blob_bytes(n_embd: int, n_ff: int, gu_type: int, d_type: int, up_type: int | None = None) -> int:
    """Exact byte length of a MoE PAIR1 expert blob [gate | up | down | 6 fp16 scale vectors]."""
    validate_geometry(n_ff, n_embd)
    gu_info = pair1_type_info(gu_type)
    up_info = pair1_type_info(gu_type if up_type is None else up_type)
    d_info = pair1_type_info(d_type)
    gate_bytes = pair1_trellis_bytes(n_ff, n_embd, gu_info.rate_n)
    up_bytes = pair1_trellis_bytes(n_ff, n_embd, up_info.rate_n)
    down_bytes = pair1_trellis_bytes(n_embd, n_ff, d_info.rate_n)
    vec_bytes = 6 * (int(n_embd) + int(n_ff))
    return gate_bytes + up_bytes + down_bytes + vec_bytes
