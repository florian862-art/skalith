# SPDX-License-Identifier: Apache-2.0 OR MIT
# Copyright (c) 2026 florian862-art and skalith contributors
"""QuantMark-compatible `dequant_ref_only` adapter draft for `.basalt` PAIR1 v8 packs.

Matches the `QuantAdapter` contract in `kindlingai/quantmark` (`quant/kl_eval/loaders/base.py`).
When PyTorch is installed, `load_tensor` returns `torch.Tensor` (default `torch.bfloat16`).
When PyTorch is not installed (e.g., pure-NumPy CPU environments), `load_tensor` returns a
NumPy array so conformance tests can run with zero heavy dependencies.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import numpy as np

from .basalt_reader import BasaltPackReader
from .constants import BASALT_MAGIC, is_pair1_type, pair1_type_info

EVAL_BACKEND_DEQUANT_REF: str = "dequant_ref_only"

try:
    import torch as _torch  # type: ignore
except Exception:  # pragma: no cover - optional dependency
    _torch = None


def detect_basalt_wire_format_bytes(head: bytes) -> str:
    """Drop-in wire-format detector helper for `quant/kl_eval/loaders/wire_format.py`."""
    if len(head) >= len(BASALT_MAGIC) and head[: len(BASALT_MAGIC)] == BASALT_MAGIC:
        return "basalt"
    return "unknown"


@dataclass(frozen=True)
class BasaltAdapterSpec:
    source: str
    format_name: str = "pair1_v8"
    eval_backend: str = EVAL_BACKEND_DEQUANT_REF
    revision: str | None = None
    kv_cache_dtype: str = "bf16"
    engram_dtype: str = "bf16"
    visibility: str = "public"
    extra: dict[str, Any] = field(default_factory=dict)


class BasaltPair1Adapter:
    """Layer-streamed `.basalt` PAIR1 v8 weight loader matching QuantMark's `QuantAdapter` API."""

    format_name: str = "pair1_v8"
    eval_backend: str = EVAL_BACKEND_DEQUANT_REF

    def __init__(
        self,
        pack_path: Path | str,
        *,
        revision: str | None = None,
        kv_cache_dtype: str = "bf16",
        engram_dtype: str = "bf16",
        visibility: str = "public",
        n_embd: int | None = None,
        n_ff: int | None = None,
    ):
        self.pack_path = Path(pack_path)
        self.reader = BasaltPackReader(self.pack_path)
        self._n_embd = n_embd
        self._n_ff = n_ff
        self._dense = self.reader.list_dense_pair1_tensors()
        self._expert_map: dict[str, tuple[int, int, str]] = {}
        self._build_logical_index()

        self.spec = BasaltAdapterSpec(
            source=self.pack_path.name,
            format_name=self.format_name,
            eval_backend=self.eval_backend,
            revision=revision,
            kv_cache_dtype=kv_cache_dtype,
            engram_dtype=engram_dtype,
            visibility=visibility,
            extra={
                "basalt_version": self.reader.version,
                "n_parts": len(self.reader.part_paths),
                "n_dense_pair1": len(self._dense),
                "n_moe_pair1_projs": len(self._expert_map),
            },
        )

    def _build_logical_index(self) -> None:
        layout = self.reader.expert_layout
        if layout is None:
            return
        for (layer, expert), ref in sorted(layout.experts.items()):
            if is_pair1_type(ref.gu_type) and is_pair1_type(ref.d_type) and is_pair1_type(ref.up_type):
                base = f"blk.{layer}.experts.{expert}"
                self._expert_map[f"{base}.ffn_gate.weight"] = (layer, expert, "gate")
                self._expert_map[f"{base}.ffn_up.weight"] = (layer, expert, "up")
                self._expert_map[f"{base}.ffn_down.weight"] = (layer, expert, "down")

    def list_tensors(self) -> list[str]:
        """Return sorted logical PAIR1 tensor names exposed by this `.basalt` pack."""
        return sorted(set(self._dense.keys()) | set(self._expert_map.keys()))

    def load_tensor(
        self,
        name: str,
        *,
        device: Any = "cpu",
        dtype: Any = None,
    ) -> Any:
        """Dequantize one logical PAIR1 tensor (returns `torch.Tensor` when PyTorch is available)."""
        if name in self._dense:
            arr = self.reader.dequant_dense_tensor(name, out_dtype=np.float32)
        elif name in self._expert_map:
            layer, expert, proj = self._expert_map[name]
            mats = self.reader.dequant_expert(
                layer, expert, n_embd=self._n_embd, n_ff=self._n_ff, out_dtype=np.float32
            )
            arr = mats[proj]
        else:
            raise KeyError(f"Logical PAIR1 tensor {name!r} not found in {self.pack_path.name}")

        if _torch is not None and (dtype is None or isinstance(dtype, _torch.dtype)):
            target_dtype = _torch.bfloat16 if dtype is None else dtype
            return _torch.from_numpy(arr).to(device=device, dtype=target_dtype)
        if dtype is not None:
            return arr.astype(dtype, copy=False)
        return arr

    def iter_layer_tensors(
        self,
        layer_idx: int,
        *,
        device: Any = "cpu",
        dtype: Any = None,
    ) -> dict[str, Any]:
        """Load all logical text-layer PAIR1 tensors belonging to `layer_idx` (excluding `v.blk.*` vision prefixes)."""
        blk_prefix = f"blk.{layer_idx}."
        layers_prefix = f"layers.{layer_idx}."
        layers_mid = f".layers.{layer_idx}."
        return {
            name: self.load_tensor(name, device=device, dtype=dtype)
            for name in self.list_tensors()
            if name.startswith(blk_prefix) or name.startswith(layers_prefix) or layers_mid in name
        }

    def autopsy(self) -> dict[str, Any]:
        """Zero-GPU container & weight footprint autopsy matching QuantMark's `run_meta.json` fields."""
        pair1_bytes = 0
        pair1_params = 0
        routed_bytes = 0
        routed_params = 0
        non_pair1_tensor_bytes = 0
        type_hist: dict[str, int] = {}

        for dt in self._dense.values():
            pair1_bytes += dt.size
            pair1_params += dt.n_in * dt.n_out
            key = f"{pair1_type_info(dt.type_id).group}_n{dt.rate_n}"
            type_hist[key] = type_hist.get(key, 0) + 1

        meta_tensors = self.reader.meta.get("tensors") or {}
        if isinstance(meta_tensors, dict):
            for tname, td in meta_tensors.items():
                if isinstance(td, dict) and tname not in self._dense:
                    non_pair1_tensor_bytes += int(td.get("bytes", 0))

        layout = self.reader.expert_layout
        geo = (self._n_embd, self._n_ff) if (self._n_embd and self._n_ff) else self.reader.expert_geometry()
        if layout is not None and geo is not None:
            n_embd, n_ff = geo
            for ref in layout.experts.values():
                if is_pair1_type(ref.gu_type) and is_pair1_type(ref.d_type) and is_pair1_type(ref.up_type):
                    pair1_bytes += ref.size
                    routed_bytes += ref.size
                    p = 3 * n_embd * n_ff
                    pair1_params += p
                    routed_params += p
                    for tid in (ref.gu_type, ref.up_type, ref.d_type):
                        info = pair1_type_info(tid)
                        key = f"{info.group}_n{info.rate_n}"
                        type_hist[key] = type_hist.get(key, 0) + 1

        disk_bytes = self.reader.pack_bytes
        scope = (
            ".basalt PAIR1 v8 weight payloads only (non-PAIR1 container tensors tracked separately)"
            if non_pair1_tensor_bytes > 0
            else ".basalt PAIR1 v8 weight payloads and complete pack files"
        )
        rep: dict[str, Any] = {
            "format": self.format_name,
            "eval_backend": self.eval_backend,
            "disk_bytes": disk_bytes,
            "disk_size_gib": disk_bytes / float(1 << 30),
            "active_weight_bytes": pair1_bytes,
            "pair1_weight_bytes": pair1_bytes,
            "non_pair1_tensor_bytes": non_pair1_tensor_bytes,
            "total_params": pair1_params,
            "footprint_scope": scope,
            "quant_component_map": {
                "weight_format": "pair1_v8",
                "activation_quant": "none (W*A16 BF16 ref)",
                "kv_cache": self.spec.kv_cache_dtype,
                "ple_or_engram": "engram" if "engram" in self.reader.sections else self.spec.engram_dtype,
                "pair1_rate_histogram": type_hist,
            },
        }
        if pair1_params > 0:
            rep["effective_bpw"] = 8.0 * pair1_bytes / pair1_params
            rep["disk_bpw"] = 8.0 * disk_bytes / pair1_params
        if routed_params > 0:
            rep["routed_bpw"] = 8.0 * routed_bytes / routed_params
        return rep

    def close(self) -> None:
        return None

    def __enter__(self) -> "BasaltPair1Adapter":
        return self

    def __exit__(self, *_exc: Any) -> None:
        self.close()
