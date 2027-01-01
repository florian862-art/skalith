<p align="center">
  <img src="assets/skalith-banner.svg" alt="Skalith — High-Quality Sub-4-Bit" width="460">
</p>

<p align="center">
  <a href="LICENSE-APACHE"><img src="https://img.shields.io/badge/code-Apache--2.0%20OR%20MIT-blue?style=flat-square" alt="Code License: Apache-2.0 OR MIT"></a>
  <a href="LICENSE-CC-BY-4.0"><img src="https://img.shields.io/badge/spec%20%26%20vectors-CC%20BY%204.0-lightgrey?style=flat-square" alt="Spec License: CC BY 4.0"></a>
  <a href="FORMAT.md"><img src="https://img.shields.io/badge/PAIR1%20v8-36%20Types%20(W16%20%2B%20W18)-ff7a2f?style=flat-square" alt="PAIR1 v8 36 Types"></a>
  <a href="pyproject.toml"><img src="https://img.shields.io/badge/python-3.10%2B%20(CPU--only)-3776ab?style=flat-square" alt="Python 3.10+"></a>
  <a href="tests/"><img src="https://img.shields.io/badge/tests-24%20CPU%20conformance-22c55e?style=flat-square" alt="24 CPU Conformance Tests"></a>
  <a href="https://huggingface.co/florian862-art"><img src="https://img.shields.io/badge/HF%20downloads-5.4M%2B%20%2F%2030d-6366f1?style=flat-square" alt="5.4M+ 30-day HuggingFace Downloads"></a>
</p>

<p align="center">
  <strong>High-Quality Sub-4-Bit Model Packs · <code>.basalt</code> <code>PAIR1 v8</code> Specification · CPU Reference Decoder &amp; Verifier</strong>
</p>

<p align="center">
  <a href="#why-skalith">Why Skalith?</a> ·
  <a href="#release-quality-standards">Quality Standards</a> ·
  <a href="#available-model-packs">Model Packs</a> ·
  <a href="#supported-engine">Engine</a> ·
  <a href="#evaluation-methodology--pack-trustworthiness">Methodology</a> ·
  <a href="#core-benchmarks">Benchmarks</a> ·
  <a href="FORMAT.md"><code>FORMAT.md</code></a> ·
  <a href="https://florian862-art.github.io/skalith/">Interactive Explorer</a>
</p>

---

## Why Skalith?

**The problem:** Frontier AI models usually demand expensive datacenter GPUs. Typical 2–3-bit quants shrink them onto local hardware, but quality breaks down — causing coding errors, broken tool calls, and endless repetition loops.

**The solution:** **Skalith** (*scale* + *lithos*) focuses on rigorously verified **high-quality sub-4-bit model packs** scaling from **consumer PCs** to **SOHO and small/medium team AI servers**. Built today around the open **`PAIR1`** (`STQ`) trellis weight encoding originated by **`beamster`** ([`beamivalice/sushi`](https://github.com/beamivalice/sushi), MIT) on top of [`ExLlamaV3`](https://github.com/turboderp-org/exllamav3)'s `H_128` framing and extended in [`jesdga95/basalt`](https://github.com/jesdga95/basalt) (MIT), this repository provides independent OSI-licensed **`.basalt` `PAIR1 v8`** reference documentation (`1.000–4.000 bpw`, 36 types), a bit-exact CPU reference decoder, and a pack integrity verifier.

### What You Get
- **Clean scaling from Consumer PC to Team Server:** Runs 30B–35B models on **consumer PCs** (6–16 GB GPUs with consumer RAM footprint), scales up through **24 GB GPUs & DGX Spark**, and powers **SOHO & small/medium team AI servers** (e.g. RTX PRO servers running 763B DeepSeek for shared team workloads).
- **Stronger quality than heavier 4-bit formats:** Achieves **−28% lower BF16 KLD** than official 4-bit (`QAD-NVFP4`) on dense 30B in 2.7 GiB less VRAM, and **1.9× lower sub-2-bit MoE KLD** at equal byte size.
- **Zero black-box trust:** Verify any `.basalt` `PAIR1 v8` pack bit-for-bit on a plain CPU (`skalith-verify`) — no GPU or CUDA build required.
- **Engine-agnostic tensor standard:** [`FORMAT.md`](FORMAT.md) separates **Part I (pure tensor math)** from **Part II (`.basalt` container layout)** so independent engines can share exact tensor compatibility while keeping containers and runtimes autonomous.

<p align="center">
  <img src="assets/pair1_pipeline.svg" alt="PAIR1 v8 Format and Native Hardware Decoder Pipeline" width="100%">
</p>

---

## Release Quality Standards

**Why format alone is never the full story:** Asking *"which sub-4-bit format is best?"* cannot be answered in isolation. Real-world pack quality depends on **two pillars**: (1) the underlying **format & runtime technology**, and (2) at least as much on the **quantizer, calibration, and verification engineering** behind the pack — two packs using the exact same file format can behave very differently in real coding, tool calling, and long-context work. Our ambition is to push **both** pillars together, which is why we continuously ship upgraded pack generations (such as **`Qwen4 v4`** and iterative **`DeepSeek-1214`** updates) whenever a measurable lever opens up.

**Why sub-4-bit verification matters:** At 1.5–3.5 bits per weight — especially on 256–384-expert MoE models — quantization is far more sensitive than standard 4-bit or 8-bit formats. **The core risk is that weak sub-4-bit packs look completely normal during initial setup and short smoke tests**, while silent regressions only appear later in real workloads:
- **Long-context `<think>` loops:** Short replies look fine, but reasoning spirals into endless repetition or fails to close cleanly past 8k–16k tokens.
- **Subtle code regressions:** Output stays syntactically clean, yet edge-case bugs, hallucinated API arguments, or broken multi-file edits creep in.
- **Partial domain & cold-expert degradation:** Narrow calibration preserves surface chat fluency while quietly eroding math, non-English languages, niche technical facts, or rarely routed MoE experts that only trigger on specific topics.
- **Multi-turn tool-calling & schema drift:** Single prompts pass, but automated 3–5+ turn agentic workflows fail on subtle JSON/parameter errors.
- **Silent double-quantization ("downquanting"):** Re-quantizing from an already compressed checkpoint (e.g. FP8, NVFP4, or 4-bit) instead of clean full-precision weights compounds error across every layer — completely invisible from the filename or a short test.

**How every published Skalith pack guards against this:**
- **Strictly Full-Precision Source Weights — Or No Release:** Every pack is quantized directly from unmodified full-precision (**BF16 / FP16**) master weights — **never** downquanted from FP8, NVFP4, or pre-quantized checkpoints. If clean full-precision weights are unavailable, we prefer not to publish a pack at all.
- **Unmodified Base Behavior Only + Native Runtime LoRA (`--adapter`):** We do not release behavior-modified packs — our focus is maximum fidelity to the official base model. For custom behavior or domain adaptation, `jesdga95/basalt` (`main`) natively supports loading **runtime LoRA adapters (`--adapter`)** directly on STQ packs across `Qwen4-35B-A3B` ([`#5681`](https://github.com/jesdga95/basalt/pull/5681)), `Hy4.1-flash` ([`#5682`](https://github.com/jesdga95/basalt/pull/5682)), `DeepSeek-V4.1` ([`#5683`](https://github.com/jesdga95/basalt/pull/5683)), and `Muse-Glimmer-1.5-30B` without degrading the base weights.
- **Workload-Matched Calibration:** Full multi-domain calibration (chat, code, math, reasoning, structured output, tool calling) for general-purpose packs — plus dedicated workload focus where tailored (such as English & coding calibration for DGX Spark developer packs).
- **Multi-Domain BF16 Quality Gates:** Evaluated against unmodified official **BF16** logits across broad suites (including the official Basalt 417-conversation `jesdga/basalt-quality-v2` suite) — never relying on narrow WikiText perplexity alone.
- **Long-Context Anti-Loop Stress Tests:** Verified with **`16k <think>` greedy stability loops (`T = 0`, loop-breaker disabled)** to catch silent degeneration before release.
- **Agentic Tool-Calling & Pack Integrity:** Multi-turn tool-calling & structured-output verification, followed by deterministic structural, finiteness, and hash/metadata audits via `skalith-verify`.

---

## What We Provide vs. What You Can Do Yourself

### Ready-to-Run Packs (Provided by Us)
- **Built for the best balance of quality, VRAM savings, and speed:** Pre-verified `.basalt` (`STQ` / `PAIR1 v8`) packs on [`huggingface.co/florian862-art`](https://huggingface.co/florian862-art) produced by our internal, continuously refined quantization pipeline — engineered to push accuracy, memory footprint, and real-world throughput together across consumer PCs, DGX Spark appliances, and SOHO/team AI servers.
- **Strict minimum quality floor:** We do not publish tiers that drop below our quality and stability bar. Packs pushed noticeably smaller than our lowest published tier for a given model should be viewed critically for silent degradation.
- **Explicit specialty & experimental labeling:** When building hardware-constrained specialty packs (such as a **DGX Spark** pack where a full all-domain quant would exceed memory), we state with 100% precision what the pack is tuned for and **where quality trade-offs or domain degradation occur** to fit memory. Any **experimental or preview packs** are always labeled clearly as such.
- **Continuous upgrades on active models:** We continuously refine our quantization methods and revisit **current model generations** (rather than maintaining legacy checkpoints) — releasing updated versions (such as `Qwen4 v4` and iterative `DeepSeek-1214` updates) whenever measurable quality or efficiency gains justify an upgrade.
- **Reproducible setup & engine guidance:** Every model card documents the exact tested `jesdga95/basalt` baseline, measured **VRAM / host-RAM footprints**, and **recommended engine settings** — quantized strictly from unmodified BF16/FP16 weights with full multi-domain, anti-loop, tool-calling, and `skalith-verify` checks cleared.

### What You Can Do Yourself (Open Toolkit, Verification & Guardrails)
This repository ships a zero-build, CPU-only Python toolkit (no GPU quantizer included):
- **Audit any `.basalt` `PAIR1 v8` pack on CPU:** Run `skalith-verify model.basalt --check-sha256 --check-release-meta` to check container structure, 36-type IDs, finite `suh`/`svh` scales, SHA-256 digests, and metadata before deploying.
- **Decode & build custom encoders, decoders, or tooling against the open format:** Use [`FORMAT.md`](FORMAT.md), `skalith.dequant`, `BasaltPackReader`, and `vectors/` (pure Python + NumPy) to reconstruct exact reference weights, verify bit parity across custom implementations, or integrate evaluation harnesses.
- **Practical guardrails when deploying or building your own sub-4-bit packs:**
  1. **Start strictly from clean BF16/FP16 weights** — never downquant from FP8, NVFP4, or 4-bit checkpoints.
  2. **Do not trust short smoke tests or WikiText perplexity alone** — test real coding, structured JSON, multi-turn tool calls, and long-context `8k–16k` greedy (`T = 0`, loop-breaker off) runs.
  3. **Size for real OS VRAM headroom** — check the [OS VRAM matrix](docs/BASALT_DECODER_AND_SUPPORT.md#3-os-aware-vram--context-matrix) (especially Windows WDDM's `~1.5–2.0 GiB` overhead) to avoid heavy SSD spill.
  4. **Customize behavior with runtime LoRAs** — use Basalt's native `--adapter` support instead of modifying base model weights.

> *Format origin & toolkit attribution:* The core `PAIR1` tensor encoding originates from `beamster` ([`beamivalice/sushi`](https://github.com/beamivalice/sushi), MIT), building on [`turboderp-org/exllamav3`](https://github.com/turboderp-org/exllamav3) (MIT); the `.basalt` container and Sub-24/`W18` extensions originate from [`jesdga95/basalt`](https://github.com/jesdga95/basalt) (MIT). This repository adds an independent, OSI-licensed (`Apache-2.0 OR MIT` / `CC BY 4.0`) written reference documentation, 36-type CPU decoder, `skalith-verify` auditor, conformance vectors, and evaluation adapter.

---

## Available Model Packs

Published `PAIR1 v8` (`STQ` `.basalt`) packs on **[`huggingface.co/florian862-art`](https://huggingface.co/florian862-art)** (**`5.4M+` 30-day Hugging Face downloads** across active flagship lines — `2.5M+` DeepSeek-V4.1, `1.5M+` Qwen4-35B-A3B, `520K+` Muse-Glimmer-1.5-30B with `320+` likes, `300K+` Hy4.1-flash; snapshot `2027-01-01`), grouped by hardware scaling segment *(official releases are published exclusively on Hugging Face and GitHub; third-party mirrors are community-maintained)*:

| Model | Base License | Target Segment | Available Variants / Tiers | Primary Engine | HuggingFace |
| :--- | :---: | :--- | :--- | :---: | :--- |
| **Qwen4-35B-A3B** *(MoE, 256 experts)* | `Apache-2.0` | **Consumer PC** *(6–16 GB GPU, consumer RAM)* → **24 GB Prosumer** | `v4`: `2.000bpw-6GB-8GB` · `2.500bpw-8GB` · `3.000bpw-16GB` · `3.200bpw-16GB` · `4.000bpw-24GB` *(10.73 GiB IQ4_NL PLE + native LoRA)* | **`Basalt`** *(`main`)* | [Qwen4-35B-A3B-STQ-Basalt](https://huggingface.co/florian862-art/Qwen4-35B-A3B-STQ-Basalt) |
| **Muse-Glimmer-1.5-30B** *(Dense)* | `Apache-2.0` *(+ Usage Policy)* | **Consumer PC** *(12–16 GB GPU)* → **24 GB+ Dev / Workstation** | `2.00bpw-Attn2.50` · `2.50bpw-Attn3.00` · `3.00bpw-Attn3.50` · `3.50bpw-Attn4.00` *(+ opt-in `*-STQDrafter.basalt`)* | **`Basalt`** | [Muse-Glimmer-1.5-30B-STQ-Basalt](https://huggingface.co/florian862-art/Muse-Glimmer-1.5-30B-STQ-Basalt) |
| **Hy4.1-flash** *(MoE, Vision + DFly2.1)* | `Tencent Hy v1.0` | **Workstation / Team Server** *(64–96 GB RAM or 96 GB GPU)* | `3.000bpw` · `3.500bpw` · `4.000bpw` *(60.9–78.2 GiB active + 0 GiB RAM NVMe Engram)* | **`Basalt`** *(`main`)* | [Hy4.1-flash-STQ-Basalt](https://huggingface.co/florian862-art/Hy4.1-flash-STQ-Basalt) |
| **DeepSeek-V4.1-Flash-1214 · DGX Spark** | `MIT` | **Compact AI Dev Appliance** *(DGX Spark `128 GB` UMA & `96–128 GB` RAM PCs)* | `1.550bpw Core` *(109.4 GiB active, English & Coding specialty)* | **`Basalt`** *(`main`)* | [DGX-Spark-DeepSeek-V4.1-1214-STQ-Exp](https://huggingface.co/florian862-art/DGX-Spark-DeepSeek-V4.1-1214-STQ-Exp) |
| **DeepSeek-V4.1-Flash-1214** *(763B MoE)* | `MIT` | **SOHO & Small/Medium Team AI Servers** *(e.g. RTX PRO / Multi-GPU + high RAM)* | `1.750bpw-v2` · `2.250bpw` · `2.750bpw` · `3.250bpw` *(0 GiB RAM Direct-I/O Engram)* | **`Basalt`** | [DeepSeek-V4.1-Flash-1214-STQ-Basalt](https://huggingface.co/florian862-art/DeepSeek-V4.1-Flash-1214-STQ-Basalt) |
| **Hy4-flash** *(MoE)* | `Tencent Hy v1.0` | **Workstation / Team Server** | `4.000bpw-v2` | **`Basalt`** *(`main`)* | [Hy4-flash-STQ-Basalt](https://huggingface.co/florian862-art/Hy4-flash-STQ-Basalt) |
| **ERNIE-5.5-Flash-Preview** *(MoE)* | `Apache-2.0` | **Workstation / Team Server** *(128–192 GB RAM + ≥16 GB GPU)* | `2.750bpw-v2` *(108.5 GiB active, DSpark)* | **`Basalt`** *(`main`)* | [ERNIE-5.5-Flash-Preview-STQ-Basalt](https://huggingface.co/florian862-art/ERNIE-5.5-Flash-Preview-STQ-Basalt) |

---

## Supported Engine

All published `.basalt` packs are built and tested for upstream **`jesdga95/basalt`**, where full native hardware decoders for all **36 `PAIR1 v8` types** (`W16` + `Sub-24` + `W18`) are implemented:

| Engine | Platforms | `PAIR1 v8` Coverage | Upstream Docs |
| :--- | :--- | :--- | :--- |
| **`jesdga95/basalt`** | NVIDIA Blackwell (`sm_120`, DGX Spark `sm_121`), Ampere+, x86 (`AVX2`/`AVX-512 VNNI`), Arm64 (`NEON`) | Full native decoders for all **36 `PAIR1 v8` types** (`W16` + `Sub-24` + `W18`), dense & MoE, opt-in `STQ_PAIR1` DFlash-2 drafter ([`#5181`](https://github.com/jesdga95/basalt/pull/5181)), and native runtime LoRA (`--adapter`, [`#5681`](https://github.com/jesdga95/basalt/pull/5681)–[`#5683`](https://github.com/jesdga95/basalt/pull/5683)) | [Basalt README](https://github.com/jesdga95/basalt#readme) |

> **Note on downstream forks:** Independent forks such as [`KurrynDev13/Basalt-Ada`](https://github.com/KurrynDev13/Basalt-Ada) (NVIDIA RTX 40-series / Ada Lovelace) inherit upstream Basalt's `PAIR1 W16` MoE and dense decoders, so W16 packs often run there as well. Our primary focus and testing target upstream `jesdga95/basalt` without a separate support commitment for downstream forks.

---

## Evaluation Methodology & Pack Trustworthiness

KL-divergence (KLD) and speed numbers only mean something when the evaluation protocol is transparent — and users need to know a sub-4-bit pack is safe to adopt without hidden regressions or model tampering. Every published pack and benchmark follows six fixed rules:

- **Unmodified Official Base Models (Zero Tampering):** Packs are quantized directly from unmodified official **BF16** base checkpoints — no fine-tuning, no hidden behavioral edits, and full upstream model licenses preserved verbatim (customize cleanly via Basalt runtime `--adapter` LoRAs).
- **Public BF16 Quality Reference:** Dense quality (`Muse-Glimmer-1.5-30B`) is measured against official BF16 logits on the public Basalt 417-conversation suite (**`jesdga/basalt-quality-v2`**, `205,459` assistant tokens across 6 domains). MoE packs (`DeepSeek-V4.1`, `Qwen4`) use byte-matched multi-domain comparisons against BF16 logits with greedy decoding (`T = 0`, loop-breaker off).
- **Controlled End-to-End Hardware Runs (`ABBA`):** Speed and memory are measured interleaved (**`A → B → B → A`**) on identical hardware (**`1× RTX 5070 Ti 16 GB`**, warm cache, native `jesdga95/basalt` C++/CUDA binaries) — always counting full disk footprint (weights + host tables such as PLE/Engram).
- **Independent CPU Verification (`skalith-verify`):** Anyone can audit pack structure, type IDs, finite `suh`/`svh` scales, SHA-256 digests, and release metadata locally without a GPU.
- **Cross-Format Reference (`QuantMark`):** All **14** signed flagship dense & MoE packs (`DeepSeek-V4.1-Flash-1214`, `Muse-Glimmer-1.5-30B`, `Qwen4-35B-A3B` incl. 5× `v4`) are live on the official **QuantMark** leaderboard using 100% **`exact_full_vocab` FP64** (`full_standard` v1.1, merged [`#46`](https://github.com/kindlingai/quantmark/pull/46), [`#54`](https://github.com/kindlingai/quantmark/pull/54), [`#60`](https://github.com/kindlingai/quantmark/pull/60) & [`#154`](https://github.com/kindlingai/quantmark/pull/154)), and our clean-room Apache-2.0 **`STQAdapter`** (`dequant_ref_only`) is **merged upstream** in `kindlingai/quantmark` ([`#153`](https://github.com/kindlingai/quantmark/pull/153) & [`#157`](https://github.com/kindlingai/quantmark/pull/157)).
- **Third-Party Reports Separated:** Public community measurements are always listed separately from controlled ABBA runs with user handle and hardware spec.

---

## Core Benchmarks

<p align="center">
  <img src="assets/kpi_overview.svg" alt="Skalith PAIR1 v8 Core Benchmark KPIs" width="100%">
</p>

> **Interactive Explorer & OS VRAM Guide:** Open [`site/index.html`](site/index.html) locally in any browser (works directly via `file://` or `python3 -m http.server -d site`) or live via [GitHub Pages](https://florian862-art.github.io/skalith/). For technical decoder notes and Linux/Windows WDDM VRAM budgets, see [`docs/BASALT_DECODER_AND_SUPPORT.md`](docs/BASALT_DECODER_AND_SUPPORT.md).

### Cross-Format QuantMark Leaderboard — Live ([`kindlingai.github.io/quantmark`](https://kindlingai.github.io/quantmark/#model=ds41&scope=all&layout=flat&rank=kl&comm_frontier=1&makers=florian862-art,EXLR8,vcruz305) · Merged [`#46`](https://github.com/kindlingai/quantmark/pull/46), [`#54`](https://github.com/kindlingai/quantmark/pull/54), [`#60`](https://github.com/kindlingai/quantmark/pull/60), [`#154`](https://github.com/kindlingai/quantmark/pull/154) + `STQAdapter` [`#153`](https://github.com/kindlingai/quantmark/pull/153)/[`#157`](https://github.com/kindlingai/quantmark/pull/157))

All **14** live HuggingFace STQ packs (`6× Qwen4` incl. `5× v4`, `4× DeepSeek-V4.1`, `4× Muse-Glimmer`) are merged and published on **QuantMark** (**100% `exact_full_vocab` FP64**, `full_standard` v1.1, 210 prompts, `format: stq`, FP16 KV cache). *Note on QuantMark's table order:* QuantMark currently sorts all **`Community` tier** submissions below `Verified` rows regardless of KL — compare `Macro KL` / `Fidelity` directly or use our pre-filtered flat KL links ([DeepSeek-V4.1](https://kindlingai.github.io/quantmark/#model=ds41&scope=all&layout=flat&rank=kl&comm_frontier=1&makers=florian862-art,EXLR8,vcruz305) · [Qwen4](https://kindlingai.github.io/quantmark/#model=qwen4&scope=all&layout=flat&rank=kl&comm_frontier=1&makers=florian862-art,wrldsuksgo2mars,BobClawblaw,EXLR8,swbiggart,spiritbuun) · [Muse-Glimmer](https://kindlingai.github.io/quantmark/#model=muse-glimmer-30b&scope=all&layout=flat&rank=kl&comm_frontier=1&makers=florian862-art,bobmaster,netprojects,Unsloth,EXLR8,Meta)) with **"Include Community in frontier"** enabled. Our Apache-2.0 `STQAdapter` (`#153` & `#157`) was merged upstream on `2027-01-01` to enable **`Verified` (`444`-row vault)** promotion.

> **Built for real hardware, not leaderboard gaming:** We size our packs around practical GPU/RAM tiers, real OS headroom, and daily-driver usability — we do **not** build "benchmark-only" quants tuned to chase specific QuantMark buckets. When a real hardware tier lines up cleanly (such as `1×` and `2× DGX Spark`), our production packs still achieve the top exact scores in those brackets.

| Model Family | Live Pack | Hardware Bracket / VRAM Highlight *(Community Exact)* | Macro KL *(lower better)* | Fidelity | Top-1 | VRAM / Disk |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **DeepSeek-V4.1-Flash-1214** *(MoE)* | `STQ 3.250bpw (Q6_K Engram)` | **Top Exact Score · `256 GB (2× Spark)`** *(QM `85.2` vs. Verified `#1` `82.8` · `1.0M` ctx)* | **`0.03011`** | **`97.03%`** | **`93.17%`** | `215.9` VRAM + `150.2` Engram / `374.4 GiB` |
| **DeepSeek-V4.1-Flash-1214** *(MoE)* | `STQ 2.250bpw (Q6_K Engram)` | **Lowest Exact KL ≤ 165 GiB** *(97.9% agentic)* | **`0.06688`** | **`93.53%`** | **`89.41%`** | `152.6` VRAM + `150.2` Engram / `311.1 GiB` |
| **DeepSeek-V4.1-Flash-1214** *(MoE)* | `STQ 1.750bpw-v2 (Q6_K Engram)` | **Lowest Exact KL ≤ 135 GiB** *(95.9% reasoning)* | **`0.11941`** | **`88.74%`** | **`85.59%`** | `120.9` VRAM + `150.2` Engram / `279.5 GiB` |
| **DeepSeek-V4.1-Flash-1214** *(MoE)* | `STQ 1.550bpw (1× Spark, Q6_K Engram)` | **Top Exact Score · `128 GB (1× Spark)`** *(QM `13.4` vs. Verified `#1` `8.4` · `730K` ctx)* | **`0.19021`** | **`82.68%`** | **`81.83%`** | `108.3` VRAM + `150.2` Engram / `266.8 GiB` |
| **Qwen4-35B-A3B** *(MoE)* | `STQ v4 4.000bpw (24GB)` | **24 GB Flagship · `95.1%` Fid** *(beats `Q4_K_M`)* | **`0.05011`** | **`95.11%`** | **`91.32%`** | `17.90` VRAM + `10.73` PLE / `30.29 GiB` |
| **Qwen4-35B-A3B** *(MoE)* | `STQ v4 3.200bpw (16GB)` | **Lowest 32 GB PC KL ≤ 14.5 GiB** *(beats FITQ2 / UTQ / EXL3-KFC)* | **`0.07743`** | **`92.55%`** | **`89.59%`** | `14.47` VRAM + `10.73` PLE / `26.88 GiB` |
| **Qwen4-35B-A3B** *(MoE)* | `STQ 3.000bpw (16GB, v3)` | `16 GB v3 Baseline` | **`0.08648`** | **`91.72%`** | **`88.80%`** | `14.15` VRAM + `10.73` PLE / `26.55 GiB` |
| **Qwen4-35B-A3B** *(MoE)* | `STQ v4 3.000bpw (16GB)` | `16 GB High-Headroom` *(beats 51.9 GiB EXLR8 2.66)* | **`0.08800`** | **`91.58%`** | **`88.91%`** | `13.72` VRAM + `10.73` PLE / `26.13 GiB` |
| **Qwen4-35B-A3B** *(MoE)* | `STQ v4 2.500bpw (8GB)` | `8–12 GB Consumer` *(22.6 GiB active)* | **`0.12766`** | **`88.01%`** | **`86.73%`** | `11.84` VRAM + `10.73` PLE / `24.25 GiB` |
| **Qwen4-35B-A3B** *(MoE)* | `STQ v4 2.000bpw (6GB-8GB)` | `6–8 GB Entry Consumer` *(20.7 GiB active)* | **`0.19477`** | **`82.30%`** | **`83.19%`** | `9.97` VRAM + `10.73` PLE / `22.38 GiB` |
| **Muse-Glimmer-1.5-30B** *(Dense)* | `STQ 3.50bpw (Attn 4.00, DF2)` | **Lowest Exact KL ≤ 12 GiB Text** *(+DF2)* | **`0.01780`** | **`98.24%`** | **`94.57%`** | `11.93` text (`13.67` +DF2) / `15.32 GiB` |
| **Muse-Glimmer-1.5-30B** *(Dense)* | `STQ 3.00bpw (Attn 3.50, DF2)` | `16 GB All-In (+DF2)` | **`0.03138`** | **`96.91%`** | **`92.90%`** | `10.47` text (`12.21` +DF2) / `13.86 GiB` |
| **Muse-Glimmer-1.5-30B** *(Dense)* | `STQ 2.50bpw (Attn 3.00, DF2)` | `12 GB Consumer` | **`0.06120`** | **`94.06%`** | **`90.24%`** | `9.00` text (`10.75` +DF2) / `12.39 GiB` |
| **Muse-Glimmer-1.5-30B** *(Dense)* | `STQ 2.00bpw (Attn 2.50, DF2)` | `12 GB +DF2 Entry` | **`0.12673`** | **`88.10%`** | **`86.12%`** | `7.54` text (`9.28` +DF2) / `10.93 GiB` |

**Real-world advantages beyond raw KL:**
- **DeepSeek-V4.1-Flash (`Top Exact Score` in `256 GB` & `128 GB` + `Lowest Exact KL ≤ 165 GiB` & `≤ 135 GiB`):** `STQ 3.250bpw` (`215.9 GiB` VRAM, `1.0M` ctx, `99.2%` agentic / `99.1%` reasoning / `97.3%` code) achieves **`QM 85.2`** vs. QuantMark's current `Verified #1` `EXLR8 k3` (`QM 82.8`) in `256 GB (2× Spark)`. `STQ 1.550bpw` (`108.3 GiB` VRAM, `730K` ctx, `94.9%` reasoning / `94.7%` agentic / `90.2%` code) achieves **`QM 13.4`** vs. `Verified #1` `SAGE REXL3` (`QM 8.4` / `336K` ctx) in `128 GB (1× Spark)`. Meanwhile, `STQ 2.250bpw` (`152.6 GiB`) beats matched-VRAM `EXL3 2.25bpw v5` (`0.07082`) and `Unsloth UD-IQ2_XXS` (`−31%` KL), and `STQ 1.750bpw-v2` (`120.9 GiB`) beats `130 GiB` `Unsloth UD-IQ1_M` (`−16%` KL) and `139 GiB` `Project Maya-S` — all four with `0 GiB` host-RAM Direct-I/O `Q6_K` Engram.
- **Qwen4-35B-A3B (`5× v4 Live` · `Lowest 32 GB PC KL ≤ 14.5 GiB`):** `STQ v4 3.200bpw-16GB` (`0.07743 KL`, `92.55% Fid`, `14.47 GiB` VRAM) outperforms `FITQ 2.0 K3-cal-v5` (`0.08095`), `UTQ 3.0bpw-16G` (`0.08292`), `EXL3-KFC 3.00bpw` (`0.08516`), and every published `≤ 15.5 GiB` GGUF — trailing only FP8-PLE `EXLR8 v2` (`0.07683`) by `0.00060 KL` while using **`8.6 GiB` less host RAM** (`25.20 GiB` active / `26.88 GiB` disk via `10.73 GiB` `IQ4_NL` PLE — true 32 GB RAM PC fit, Vision + MTP included) and measured natively in `jesdga95/basalt`. At 24 GB, `STQ v4 4.000bpw` reaches `0.05011 KL` (`95.11% Fid`), beating `ggml-org Q4_K_M` (`0.05089` @ `19.88 GiB`).
- **Muse-Glimmer-1.5-30B (`Lowest Exact KL ≤ 12 GiB Text`):** Uses only `11.93 GiB` text weights (`1.40–1.53 GiB` smaller than text-only `FITQ 1.0 3.80bpw` and `LayerFit-TCQ-MLX-4bit`) while bundling the `1.74 GiB` DFlash-2 speculative drafter (`up to 572 t/s` struct) — plus new opt-in `*-STQDrafter.basalt` compact drafter variants on `Basalt main` (`#5181`). At matched `≤ 12 GiB` text VRAM, `STQ 3.50bpw` (`0.01780 KL`) beats `LayerFit-TCQ-MLX-3.5bit` (`0.02440`, `−27%` KL), `FITQ 1.0 t3` (`0.04013`, `2.25×` lower KL), and Meta's official QAT INT4 (`0.04087`, `2.30×` lower KL).

> *Apples-to-apples transparency & visibility note:* All 14 STQ entries use QuantMark's identical `exact_full_vocab` FP64 `full_standard` protocol (210 public rows, live board snapshot `2027-01-01`, `784` total arms) and are measured through the live native `jesdga95/basalt` engine. Because all 14 arms are currently in QuantMark's **`Community` tier** (`is_primary_ranked: false`), QuantMark sorts them below `Verified` rows in tables and `By Hardware` views until independent private-vault reproduction runs (enable **"Include Community in frontier"** on the Pareto chart to display them on the frontier). Our clean-room Apache-2.0 `STQAdapter` (`#153` & `#157`) was merged upstream on `2027-01-01` to enable **`Verified` (`444`-row vault)** promotion. Hardware-bracket `QM Scores` (`256 GB 2× Spark`: `220.90 GiB` usable; `128 GB 1× Spark`: `110.45 GiB` usable, `≥128K` BF16 KV context) match QuantMark's live formula 1:1. On Muse-Glimmer-1.5-30B, bundled DFlash-2 (`+1.74 GiB`) is included in STQ's GPU VRAM per QuantMark convention (Vision `1.61 GiB` excluded).

### Next Open Steps
1. **QuantMark `STQAdapter` (`dequant_ref_only`) — ✅ Merged Upstream ([`#153`](https://github.com/kindlingai/quantmark/pull/153) & [`#157`](https://github.com/kindlingai/quantmark/pull/157)):** Clean-room Apache-2.0 `.basalt` v2/v3 & `deepseek41` adapter is live on `kindlingai/quantmark` `main`; next step is independent **`Verified` (`444`-row vault)** verification across our 14 live STQ arms.
2. **Pack coverage & refinements:** Continue expanding active model coverage and releasing updated tiers as measurable quality and efficiency gains justify new builds.
3. **Open tensor-standard maintenance:** Keep `FORMAT.md` Part I clean and engine-agnostic for any compliant decoder implementation.

---

## Honest Trade-offs

| Trade-off | Reality & Why the Advantages Win |
| :--- | :--- |
| **Dedicated runtime vs. GGUF** | Needs native trellis decoders (`jesdga95/basalt`) instead of `llama.cpp`. That enables **94–98% Blackwell SOL**, `10.73 GiB` PLE, and `0 GiB` Direct-I/O Engram. **Rule of thumb:** GGUF for ≥4-bit portability; `PAIR1 v8` for sub-4-bit quality & speed. |
| **NVFP4 speed with spare VRAM** | On 24–32 GB GPUs with free VRAM, native `NVFP4` is ~6–13% faster on Qwen4 `4.000bpw` vs. earlier FP16 prefill. But `NVFP4` stops at `~4.5 bpw`, while `PAIR1 v8` scales from 6–16 GB consumer GPUs to SOHO servers, cuts dense KLD by **−28.2%**, and runs **16–30% faster at Batch-64**. |
| **Offline encode time & `128`-alignment** | Trellis quantization takes longer offline and requires multiples of `128`. Paid **once** offline for up to **1.94× lower sub-2-bit KLD** and zero runtime tax; non-128 tensors stay lossless in BF16/MXFP8. |
| **Windows WDDM & heavy CPU spill** | Windows reserves ~1.5–2.0 GiB extra VRAM vs. Linux headless, and 8-core CPUs struggle under 30+ GiB SSD spill. Picking the right tier via our [OS VRAM matrix](docs/BASALT_DECODER_AND_SUPPORT.md#3-os-aware-vram--context-matrix) keeps 95–100% residency and beats GGUF by **15–34%**. |

---

## Quickstart & Repository Map

| Component | Path | Purpose |
| :--- | :--- | :--- |
| **Normative Spec** | [`FORMAT.md`](FORMAT.md) | Part I: engine-agnostic `PAIR1 v8` tensor encoding · Part II: `.basalt` v2/v3 mapping |
| **CPU Reference Decoder** | [`skalith/constants.py`](skalith/constants.py) · [`skalith/dequant.py`](skalith/dequant.py) | All 36 types (`192..227`), 25-row `PAIR1_ROWS`, bit-exact FP16 decode, `H_128` |
| **Reader & Verifier CLI** | [`skalith/basalt_reader.py`](skalith/basalt_reader.py) · [`skalith/verify_pack.py`](skalith/verify_pack.py) | `.basalt` v2/v3 reader + `skalith-verify` (`--check-sha256`, `--check-release-meta`) |
| **Evaluation Adapter** | [`skalith/quantmark_adapter.py`](skalith/quantmark_adapter.py) | Optional PyTorch BF16 reference-dequant adapter (`BasaltPair1Adapter`) |
| **Interactive Explorer** | [`site/`](site/) · [`assets/`](assets/) · [`scripts/render_charts.py`](scripts/render_charts.py) | Zero-build HTML site (`file://` & Pages) + SVG generator from `benchmarks.json` |
| **Tests & Vectors** | [`vectors/`](vectors/) · [`tests/`](tests/) | Synthetic conformance vectors for all 36 types + 24 CPU `pytest` tests (~1.5 s) |

```bash
pip install -e ".[dev]"
pytest -v

# Fast structural, alignment, type-ID, layout & exhaustive suh/svh check:
skalith-verify /path/to/model.basalt

# Full pre-release check (SHA-256 + metadata hygiene):
skalith-verify /path/to/model.basalt --check-sha256 --check-release-meta --json
```

```python
from skalith import BasaltPackReader, dequant_matrix, pair1_type_info

info = pair1_type_info(204)  # W16, n=48 (3.000 bpw)
W = dequant_matrix(trellis, suh, svh, type_id=204, n_out=256, n_in=256)

reader = BasaltPackReader("model.basalt")
w_dense = reader.dequant_dense_tensor("blk.0.attn_output.weight")
expert = reader.dequant_expert(layer=0, expert=0)  # {'gate', 'up', 'down'}
```

---

## Credits & Licensing

- **Native Decoders:** [`jesdga95/basalt`](https://github.com/jesdga95/basalt) ([README](https://github.com/jesdga95/basalt#readme), MIT)
- **`PAIR1` Format Origin:** [`beamivalice/sushi`](https://github.com/beamivalice/sushi) (`beamster`, MIT) — `PAIR1_ROWS`, pair-major layout, `tensorCorePerm`
- **Trellis & Hadamard Foundation:** [`turboderp-org/exllamav3`](https://github.com/turboderp-org/exllamav3) (`turboderp`, MIT) — 16×16 trellis framing, `H_128`, `suh`/`svh`
- **`W18` Extension (`217..227`):** `itsmikeybee` in `jesdga95/basalt` PR `#4168` (MIT)
- **Model Packs:** [`huggingface.co/florian862-art`](https://huggingface.co/florian862-art)
- **Where to Reach Out:**
  - **Model pack questions, feedback, `FORMAT.md`, `skalith-verify`, or benchmarks:** Open an issue right here in [`florian862-art/skalith/issues`](https://github.com/florian862-art/skalith/issues).
  - **Basalt engine, CUDA/CPU kernel, or runtime bugs:** Report upstream in [`jesdga95/basalt/issues`](https://github.com/jesdga95/basalt/issues).
  - **Technical collaborations, hardware benchmarking & private inquiries:** [`florian862@gmail.com`](mailto:florian862@gmail.com).
- **Support This Work:** Voluntary compute & project support via [Ko-fi (`ko-fi.com/florian862art`)](https://ko-fi.com/florian862art).
- **License:** Code dual-licensed **[Apache-2.0](LICENSE-APACHE) OR [MIT](LICENSE-MIT)** · Spec & Vectors **[CC BY 4.0](LICENSE-CC-BY-4.0)** · See [`NOTICE`](NOTICE) & [`THIRD_PARTY_LICENSES`](THIRD_PARTY_LICENSES).
