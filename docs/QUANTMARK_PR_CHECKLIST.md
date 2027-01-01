# QuantMark Integration Checklist (`dequant_ref_only` & `Verified`)

> **Status (`2027-01-01`):** **✅ Upstream Merged!** The clean-room Apache-2.0 **`STQAdapter`** (`quant/kl_eval/loaders/stq_adapter.py`, `quantmark eval --format stq` & `verify-fast --backend stq`) is merged upstream in `kindlingai/quantmark` via [**PR `#153`**](https://github.com/kindlingai/quantmark/pull/153) (`.basalt` v2/v3 & `PAIR1 v8`) and [**PR `#157`**](https://github.com/kindlingai/quantmark/pull/157) (`deepseek41` support).

This checklist documents how `PAIR1 v8` (`.basalt`) packs integrate with [`kindlingai/quantmark`](https://github.com/kindlingai/quantmark) under QuantMark's **`dequant_ref_only`** backend for independent **`Verified` (`444`-row vault)** verification.

---

## 1. Compatibility & Licensing Check

- [x] **License compatibility:** All code in `skalith/` is dual-licensed `Apache-2.0 OR MIT`. `kindlingai/quantmark` is `Apache-2.0`, so the reference decoder and adapter can be imported as a dependency or vendored directly under Apache-2.0 with zero license friction.
- [x] **Clean-room & zero-GPU dequant reference:** `skalith.dequant` uses pure Python + NumPy (exact binary16 codebook + FP64/FP32 `H_128`), requiring no CUDA build or external binary runtime.
- [x] **Weight-quantization isolation (`W*A16`, BF16 acts):** `PAIR1 v8` is a weight-only trellis format; `BasaltPair1Adapter` dequantizes weights into BF16 (`eval_backend = "dequant_ref_only"`), matching QuantMark `SPEC.md § 4`.

---

## 2. Minimal Patch Points in `kindlingai/quantmark`

1. **`quant/kl_eval/loaders/wire_format.py`:**
   - Extend `detect_wire_format_bytes(head: bytes)`:
     ```python
     if len(head) >= 8 and head[:8] == b"BASALTMF":
         return "basalt"
     ```
   - Include `.basalt` in candidate file extensions (filtering out `-02.basalt`, `-03.basalt`, ... non-part-1 shards and `mmproj` files) and map `wire == "basalt"` to:
     - `recommended_adapter = "basalt_pair1"`
     - `recommended_eval_backend = EVAL_BACKEND_DEQUANT_REF`

2. **`quant/kl_eval/loaders/basalt_pair1_adapter.py`:**
   - Subclass `quant.kl_eval.loaders.base.QuantAdapter` wrapping `skalith.quantmark_adapter.BasaltPair1Adapter`.
   - Expose:
     - `format_name = "pair1_v8"` (or `"basalt_pair1"`)
     - `eval_backend = EVAL_BACKEND_DEQUANT_REF`
     - `list_tensors() -> list[str]` (sorted logical tensor names for both dense `stq` projections and MoE `experts` per-layer/per-expert `gate`/`up`/`down` tensors)
     - `load_tensor(name, *, device="cpu", dtype=torch.bfloat16) -> torch.Tensor`
     - `iter_layer_tensors(layer_idx, *, device="cpu", dtype=torch.bfloat16) -> dict[str, torch.Tensor]`
     - `autopsy() -> dict[str, Any]` returning exact `active_weight_bytes`, `disk_bytes`, `total_params`, `effective_bpw`, `routed_bpw` (for MoE), `footprint_scope`, and `quant_component_map`.

3. **`quant/kl_eval/loaders/__init__.py`:**
   - Export `BasaltPair1Adapter` and handle `wire == "basalt"` in `resolve_adapter(...)`.

4. **Non-PAIR1 Auxiliary Tensors inside `.basalt` (`gguf` / `engram` sections):**
   - Dense `PAIR1` packs (e.g. `Muse-Glimmer-1.5-30B`) store embeddings, norms, and `lm_head` in `gguf` (MXFP8 / BF16 / NVFP4).
   - MoE `PAIR1` packs (e.g. `Qwen4-35B-A3B`, `DeepSeek-V4.1-Flash`) store attention/trunk/PLE/norms in `gguf` and routed experts in `experts` (`experts.layout` v8).
   - Delegate non-PAIR1 `gguf` section tensors to QuantMark's existing GGUF/BF16/MXFP8 dequantizers while routing all `type_id in 192..227` tensors to `skalith.dequant`.

---

## 3. Pre-PR Verification Gates

- [ ] **Conformance vectors pass:** `pytest -v` in `skalith` passes on all 36 `PAIR1 v8` types (`192..227`).
- [ ] **Numerical parity against native Basalt CPU reference:** Verify `max_abs_err <= 1e-6` (FP32) between `skalith.dequant_matrix` and `jesdga95/basalt`'s `stq_dequant_inner` + `H_128` on real dense and MoE tensors.
- [ ] **Pack integrity check:** `skalith-verify <pack>.basalt --check-sha256` passes with zero errors and zero non-finite `suh`/`svh` values.
- [ ] **Footprint audit (`SPEC.md § 4`):** Confirm `autopsy()` reports exact byte-measured `disk_bytes` (including all multi-part `.basalt` files), `active_weight_bytes`, `effective_bpw`, and `ple_mode` (e.g., `iq4_nl` vs `bf16`).
- [ ] **Submission validation:**
  ```bash
  python3 -m quant.kl_eval validate --check-hf submissions/<model>/<provider>/<quant>.json
  ```
- [ ] **Benchmax & Clean-Base policy:** Confirm unmodified clean-base teacher SHA, exact pinned HuggingFace commit SHA, zero behavior-modified or fine-tuned weights, and reproducible receipt digest (`run_digest_sha256`).
