# How `PAIR1 v8` & Trellis Encoding Work

This guide explains the intuition behind **`PAIR1 v8`** alongside the normative binary specification in [`FORMAT.md`](../FORMAT.md).

---

## 1. Why Trellis Quantization Beats Scalar Quants Below 4 Bits

Scalar and block-affine quantization formats (`Q2_K`, `IQ2_XS`, `Q3_K`) quantize small groups of weights independently using a few discrete levels. Below `3.5 bpw`, quantization noise rises sharply because outliers stretch block scales and independent rounding wastes representational capacity.

`PAIR1 v8` eliminates both bottlenecks:
1. **Incoherence Processing (`H_128`):** Every 128-element input and output block is rotated by the normalized 128-point Sylvester-Hadamard matrix $H_{128}$ ($H_{128} = H_{128}^\top = H_{128}^{-1}$), spreading rare heavy-tailed weight outliers evenly across all 128 coordinates so tile weights look near-Gaussian.
2. **Channel Scales (`suh`, `svh`):** FP16 input (`suh`) and output (`svh`) scale vectors preserve per-channel dynamic range before and after the rotation:
   $$W = \mathrm{diag}(\mathrm{svh}) \cdot \mathcal{H}_{n_{\text{out}}} \cdot \mathrm{inner} \cdot \mathcal{H}_{n_{\text{in}}} \cdot \mathrm{diag}(\mathrm{suh})$$
3. **Overlapping Pair Trellis (`PAIR1_ROWS`):** Instead of storing isolated indices, each 16×16 tile stores a circular (tail-biting) bitstream of $16n$ bits ($n \in \{16, 18, \dots, 64\}$ even, giving $n/16 = 1.000 \dots 4.000\text{ bpw}$). Each of the 128 overlapping 16-bit (`W16`) or 18-bit (`W18`) windows decodes via a single 32-bit multiply + rotate + bitmask + FP16 half-sum (`× 4096`) into **two exact IEEE-754 binary16 weights** `(w0, w1)`.
4. **Pair-Major Tensor-Core Layout (`[OT/2, IT, 2, n]`):** Two adjacent output tiles (`32` rows) traverse all input tiles contiguously in memory, while `tensorCorePerm` places `(w0, w1)` directly into warp MMA fragment order — eliminating scatter/gather during CUDA and SIMD decode.

---

## 2. The 36 Normative `PAIR1 v8` Types

| Group | Type IDs | Rate $n$ | Window | Bitrate (`n / 16`) | Primary Role |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **W16 Sub-24** | `213 .. 216` | `16 .. 22` | `16-bit` | `1.000 .. 1.375 bpw` | Ultra-compact cold MoE experts |
| **W16 Standard** | `192 .. 212` | `24 .. 64` | `16-bit` | `1.500 .. 4.000 bpw` | Core MoE & dense matrices (`beamivalice/sushi` origin) |
| **W18 Extended** | `217 .. 227` | `44 .. 64` | `18-bit` | `2.750 .. 4.000 bpw` | Wider codeword state space (`jesdga95/basalt` PR `#4168`) |

All 36 types share the exact same 25-row `PAIR1_ROWS` codebook table and produce exact integer multiples of `1/4096` bounded by `|w * 4096| <= 15464` (`|w| <= 3.775390625`).

---

## 3. Conceptual Offline Encoding Pipeline

```text
BF16 Weight W
  ├─► 1. Estimate channel scales (suh, svh) & rotate via H_128
  ├─► 2. Compute calibration curvature (Hessian) & sensitivity per matrix / expert
  ├─► 3. Allocate mixed bitrates across the 36 PAIR1 types under the VRAM budget
  ├─► 4. Run Hessian-guided Block-16 LDLQ + Viterbi trellis search on PAIR1_ROWS
  └─► 5. Pack pair-major tiles [OT/2, IT, 2, n] + FP16 suh/svh into .basalt
```

### Clean Boundary: Open Spec vs. Curated Release Pipeline
- **Skalith (this repo, open):** Publishes the normative specification, bit-exact CPU reference dequantizer, `.basalt` reader, `skalith-verify` integrity CLI, QuantMark `dequant_ref_only` adapter, and synthetic conformance vectors so any engine or benchmark harness can verify `PAIR1 v8` packs independently.
- **Curated HuggingFace Releases (independent):** Calibration corpus curation, automated multi-stage pack orchestration, and full release QA suites (`417`-conversation BF16 KL/Top-1, `16k <think>` greedy loop tests, and `5/5` multi-turn agentic tool-calling gates) remain separate from this specification repository.
