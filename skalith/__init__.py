# SPDX-License-Identifier: Apache-2.0 OR MIT
# Copyright (c) 2026 florian862-art and skalith contributors
"""Open PAIR1 v8 trellis format reference dequantizer, .basalt reader, and integrity verifier."""
from .basalt_reader import (
    BasaltPackReader,
    BasaltSection,
    DenseStqTensor,
    ExpertBlobRef,
    ExpertLayout,
    compute_basalt_pack_id,
    parse_experts_layout_text,
)
from .constants import (
    ALL_PAIR1_TYPE_IDS,
    BASALT_HEADER_BYTES,
    BASALT_MAGIC,
    BASALT_SECTION_ALIGN,
    HADAMARD_BLOCK,
    PAIR1_ROWS,
    PAIR1_SCALE,
    STQ_TENSOR_ALIGN,
    PairRow,
    PairTypeInfo,
    is_pair1_type,
    pair1_dense_blob_bytes,
    pair1_expert_blob_bytes,
    pair1_row,
    pair1_trellis_bytes,
    pair1_type_id,
    pair1_type_info,
    validate_geometry,
)
from .dequant import (
    decode_pair_u16,
    decode_pairs_f32,
    dequant_dense_blob,
    dequant_expert_blob,
    dequant_inner,
    dequant_matrix,
    extract_tile_codewords,
    hadamard128,
    half_sum_scaled_u16,
    rotl32,
)
from .quantmark_adapter import BasaltAdapterSpec, BasaltPair1Adapter, detect_basalt_wire_format_bytes


def __getattr__(name: str):
    if name == "verify_basalt_pack":
        from .verify_pack import verify_basalt_pack

        return verify_basalt_pack
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")

__all__ = [
    "ALL_PAIR1_TYPE_IDS",
    "BASALT_HEADER_BYTES",
    "BASALT_MAGIC",
    "BASALT_SECTION_ALIGN",
    "BasaltAdapterSpec",
    "BasaltPackReader",
    "BasaltPair1Adapter",
    "BasaltSection",
    "DenseStqTensor",
    "ExpertBlobRef",
    "ExpertLayout",
    "HADAMARD_BLOCK",
    "PAIR1_ROWS",
    "PAIR1_SCALE",
    "PairRow",
    "PairTypeInfo",
    "STQ_TENSOR_ALIGN",
    "compute_basalt_pack_id",
    "decode_pair_u16",
    "decode_pairs_f32",
    "dequant_dense_blob",
    "dequant_expert_blob",
    "dequant_inner",
    "dequant_matrix",
    "detect_basalt_wire_format_bytes",
    "extract_tile_codewords",
    "hadamard128",
    "half_sum_scaled_u16",
    "is_pair1_type",
    "pair1_dense_blob_bytes",
    "pair1_expert_blob_bytes",
    "pair1_row",
    "pair1_trellis_bytes",
    "pair1_type_id",
    "pair1_type_info",
    "parse_experts_layout_text",
    "rotl32",
    "validate_geometry",
    "verify_basalt_pack",
]
