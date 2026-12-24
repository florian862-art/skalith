# SPDX-License-Identifier: Apache-2.0 OR MIT
# Copyright (c) 2026 florian862-art and skalith contributors
"""Tests for the QuantMark-compatible `BasaltPair1Adapter` draft (CPU-only)."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pytest

from skalith import (
    BASALT_MAGIC,
    BasaltPair1Adapter,
    dequant_dense_blob,
    dequant_expert_blob,
    detect_basalt_wire_format_bytes,
)
from tests.test_basalt_reader import build_synthetic_basalt, make_dense_blob, make_expert_blob


def test_wire_format_detection() -> None:
    assert detect_basalt_wire_format_bytes(BASALT_MAGIC + b"\x00" * 16) == "basalt"
    assert detect_basalt_wire_format_bytes(b"GGUF\x03\x00\x00\x00") == "unknown"


def test_quantmark_adapter_dense_and_moe_contract(tmp_path: Path) -> None:
    rng = np.random.default_rng(303)
    n_embd, n_ff = 128, 128
    d_blob = make_dense_blob(rng, 200, 128, 128)
    e0 = make_expert_blob(rng, 215, 204, n_embd, n_ff)
    e1 = make_expert_blob(rng, 220, 220, n_embd, n_ff)
    layout = "\n".join(
        [
            "# experts v8: adapter-test (n_expert 2)",
            f"0 220 220 0 {max(len(e0), len(e1))} 220",
            f"e 0 0 215 204 215 {len(e0)}",
            f"e 0 1 220 220 220 {len(e1)}",
        ]
    )
    meta = {
        "arch": "synthetic_hybrid",
        "expert_geometry": {"n_embd": n_embd, "n_ff": n_ff},
        "tensors": {
            "blk.0.attn_output.weight": {
                "section": "stq",
                "type_id": 200,
                "rate_n": 40,
                "shape": [128, 128],
                "offset": 0,
                "bytes": len(d_blob),
            },
            "v.blk.0.attn_out.weight": {
                "section": "stq",
                "type_id": 200,
                "rate_n": 40,
                "shape": [128, 128],
                "offset": 0,
                "bytes": len(d_blob),
            },
            "token_embd.weight": {
                "section": "gguf",
                "type_id": 30,
                "shape": [128, 1024],
                "offset": 0,
                "bytes": 262144,
            },
        },
    }
    pack = tmp_path / "qm_test.basalt"
    build_synthetic_basalt(
        pack,
        [
            ("meta", json.dumps(meta).encode(), 0),
            ("stq", d_blob, 0),
            ("experts.layout", layout.encode(), 0),
            ("experts", e0 + e1, 0),
        ],
        version=2,
    )

    with BasaltPair1Adapter(pack) as adapter:
        assert adapter.format_name == "pair1_v8"
        assert adapter.eval_backend == "dequant_ref_only"
        names = adapter.list_tensors()
        assert len(names) == 2 + 2 * 3
        assert "blk.0.attn_output.weight" in names
        assert "v.blk.0.attn_out.weight" in names
        assert "blk.0.experts.1.ffn_down.weight" in names

        # iter_layer_tensors(0) MUST exclude vision tensor `v.blk.0.attn_out.weight`
        layer0 = adapter.iter_layer_tensors(0, dtype=np.float32)
        assert "v.blk.0.attn_out.weight" not in layer0
        assert set(layer0.keys()) == set(names) - {"v.blk.0.attn_out.weight"}
        assert np.allclose(layer0["blk.0.attn_output.weight"], dequant_dense_blob(d_blob, 200, 128, 128))
        assert np.allclose(layer0["blk.0.experts.0.ffn_gate.weight"], dequant_expert_blob(e0, 215, 204, n_embd, n_ff)["gate"])

        rep = adapter.autopsy()
        assert rep["eval_backend"] == "dequant_ref_only"
        assert rep["disk_bytes"] == pack.stat().st_size
        assert rep["active_weight_bytes"] == 2 * len(d_blob) + len(e0) + len(e1)
        assert rep["non_pair1_tensor_bytes"] == 262144
        assert rep["total_params"] == 2 * 128 * 128 + 2 * 3 * n_embd * n_ff
        assert rep["effective_bpw"] > 0
        assert rep["routed_bpw"] > 0

        with pytest.raises(KeyError):
            adapter.load_tensor("blk.99.missing.weight")
