# SPDX-License-Identifier: Apache-2.0 OR MIT
# Copyright (c) 2026 florian862-art and skalith contributors
"""Generate deterministic synthetic PAIR1 v8 conformance vectors (zero model weights)."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np

from skalith import (
    ALL_PAIR1_TYPE_IDS,
    decode_pair_u16,
    dequant_inner,
    dequant_matrix,
    pair1_row,
    pair1_trellis_bytes,
    pair1_type_info,
)

OUT_PATH = Path(__file__).resolve().parent.parent / "vectors" / "pair1_v8_conformance.json"


def generate() -> dict:
    # 1. Representative codeword pair vectors across all 25 PAIR1_ROWS (n = 16..64 even)
    codeword_samples_w16 = [0x0000, 0x0001, 0x1234, 0x5A5A, 0xA5A5, 0xBEEF, 0xFFFF]
    codeword_samples_w18 = [0x00000, 0x12345, 0x2AAAA, 0x3FFFF]

    codebook_vectors = []
    for n in range(16, 66, 2):
        row = pair1_row(n)
        cws = codeword_samples_w16 + (codeword_samples_w18 if n >= 44 else [])
        decoded = []
        for cw in cws:
            w0_u16, w1_u16 = decode_pair_u16(cw, row)
            decoded.append({"cw": cw, "w0_u16": f"0x{w0_u16:04x}", "w1_u16": f"0x{w1_u16:04x}"})
        codebook_vectors.append({"rate_n": n, "pairs": decoded})

    # 2. Full 128x128 synthetic trellis matrix vectors covering all 36 type IDs (192..227)
    type_vectors = []
    for tid in ALL_PAIR1_TYPE_IDS:
        info = pair1_type_info(tid)
        n_out, n_in = 128, 128
        rng = np.random.default_rng(seed=10000 + tid)
        trellis = rng.integers(0, 256, size=pair1_trellis_bytes(n_out, n_in, info.rate_n), dtype=np.uint8).tobytes()
        suh = rng.uniform(-1.5, 1.5, size=n_in).astype(np.float16)
        svh = rng.uniform(-1.5, 1.5, size=n_out).astype(np.float16)

        inner = dequant_inner(trellis, tid, n_out, n_in)
        inner_f16_bytes = inner.astype(np.float16).tobytes()
        w = dequant_matrix(trellis, suh, svh, tid, n_out, n_in, out_dtype=np.float32)

        type_vectors.append(
            {
                "type_id": tid,
                "group": info.group,
                "rate_n": info.rate_n,
                "window": info.window,
                "bpw": info.bpw,
                "seed": 10000 + tid,
                "shape": [n_out, n_in],
                "trellis_bytes": len(trellis),
                "inner_f16_sha256": hashlib.sha256(inner_f16_bytes).hexdigest(),
                "inner_corner": [float(inner[0, 0]), float(inner[0, 1]), float(inner[15, 15]), float(inner[127, 127])],
                "w_frobenius_norm": round(float(np.linalg.norm(w.astype(np.float64))), 6),
                "w_corner": [round(float(w[0, 0]), 6), round(float(w[63, 64]), 6), round(float(w[127, 127]), 6)],
            }
        )

    return {
        "spec_version": "pair1-v8-1.0",
        "license": "CC-BY-4.0",
        "description": "Synthetic deterministic conformance vectors for all 36 PAIR1 v8 type IDs (zero model weights).",
        "codebook_vectors": codebook_vectors,
        "type_vectors": type_vectors,
    }


def main() -> None:
    payload = generate()
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {OUT_PATH.name} ({len(payload['type_vectors'])} types, {len(payload['codebook_vectors'])} codebook rows)")


if __name__ == "__main__":
    main()
