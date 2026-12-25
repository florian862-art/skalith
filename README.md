<p align="center">
  <img src="assets/skalith-banner.svg" alt="Skalith — PAIR1 v8 Trellis Codec, Specification & Verifier" width="460">
</p>

<p align="center">
  <a href="LICENSE-APACHE"><img src="https://img.shields.io/badge/code-Apache--2.0%20OR%20MIT-blue?style=flat-square" alt="Code License: Apache-2.0 OR MIT"></a>
  <a href="LICENSE-CC-BY-4.0"><img src="https://img.shields.io/badge/spec%20%26%20vectors-CC%20BY%204.0-lightgrey?style=flat-square" alt="Spec License: CC BY 4.0"></a>
  <a href="FORMAT.md"><img src="https://img.shields.io/badge/PAIR1%20v8-36%20Types%20(W16%20%2B%20W18)-ff7a2f?style=flat-square" alt="PAIR1 v8 36 Types"></a>
  <a href="pyproject.toml"><img src="https://img.shields.io/badge/python-3.10%2B%20(CPU--only)-3776ab?style=flat-square" alt="Python 3.10+"></a>
  <a href="tests/"><img src="https://img.shields.io/badge/tests-24%20CPU%20conformance-22c55e?style=flat-square" alt="24 CPU Conformance Tests"></a>
</p>

<p align="center">
  <strong>Sub-4-Bit Trellis Quantization &amp; Open <code>PAIR1 v8</code> Standard · Reference Decoder · Pack Verifier</strong>
</p>

<p align="center">
  <a href="#why-skalith">Why Skalith?</a> ·
  <a href="#available-model-packs">Model Packs</a> ·
  <a href="#supported-engines">Engines</a> ·
  <a href="#evaluation-methodology">Methodology</a> ·
  <a href="#core-benchmarks">Benchmarks</a> ·
  <a href="FORMAT.md"><code>FORMAT.md</code></a> ·
  <a href="docs/HOW_PAIR1_WORKS.md">How It Works</a> ·
  <a href="https://florian862-art.github.io/skalith/">Interactive Explorer</a>
</p>

---

## Why Skalith?

**The problem:** Modern AI models usually need expensive datacenter GPUs. Standard 2–3-bit compression shrinks them to consumer hardware, but accuracy drops fast.

**The solution:** **Skalith** (*scale* + *lithos*) is a sub-4-bit trellis quantization initiative built around the open **`PAIR1 v8`** format (`1.000–4.000 bpw`, 36 normative types). It brings near-lossless 30B–763B model quantization to consumer GPUs and workstations, while this repository publishes the normative format specification, bit-exact CPU reference dequantizer, and `.basalt` pack verifier.

### What You Get
- **Frontier models on ordinary PCs:** Run 30B–763B dense and MoE models on **6–16 GB GPUs, 32 GB workstations, or DGX Spark** instead of multi-GPU servers.
- **Higher accuracy than heavier 4-bit formats:** Beats official 4-bit (`NVFP4`) error by **−28.2%** on 30B dense at smaller size, and cuts sub-2-bit MoE error by **1.94×**.
- **Zero black-box trust:** Verify any `.basalt` `PAIR1 v8` pack bit-for-bit on a plain CPU (`skalith-verify`) — no GPU or CUDA build required.
- **Clean cross-engine standard:** [`FORMAT.md`](FORMAT.md) separates **Part I (engine-agnostic tensor math)** from **Part II (`.basalt` container layout)**, so CUDA/CPU and Metal engines share exact tensor compatibility while keeping containers and runtimes autonomous.

<p align="center">
  <img src="assets/pair1_pipeline.svg" alt="PAIR1 v8 Format and Native Hardware Decoder Pipeline" width="100%">
</p>

---

## Available Model Packs

Published `PAIR1 v8` (`.basalt`) model packs on **[`huggingface.co/florian862-art`](https://huggingface.co/florian862-art)** and the engines they run on:

| Model | Available Variants / Tiers | Supported Engines | HuggingFace |
| :--- | :--- | :--- | :--- |
| **Qwen4-35B-A3B** *(MoE, 256 experts)* | `2.000bpw-6GB-8GB` · `2.500bpw-8GB` · `2.750bpw-12GB` · `3.000bpw-16GB` · `4.000bpw-24GB` *(10.73 GiB IQ4_NL PLE)* | **`Basalt`** (all tiers) · **`Basalt-Ada`** *(W16 tiers)* | [Qwen4-35B-A3B-STQ-Basalt](https://huggingface.co/florian862-art/Qwen4-35B-A3B-STQ-Basalt) |
| **DeepSeek-V4.1-Flash-1214** *(763B MoE)* | `1.750bpw-v2` · `2.250bpw` · `2.750bpw` · `3.250bpw` *(0 GiB RAM Direct-I/O Engram)* | **`Basalt`** (all tiers) · **`Basalt-Ada`** *(W16 tiers)* | [DeepSeek-V4.1-Flash-1214-STQ-Basalt](https://huggingface.co/florian862-art/DeepSeek-V4.1-Flash-1214-STQ-Basalt) |
| **DeepSeek-V4.1-Flash-1214 · DGX Spark** | **DGX Spark (`sm_121` / Unified Memory)** experimental pack (`exp-test`) | **`Basalt`** *(DGX Spark / `sm_121`)* | [DGX-Spark-DeepSeek-V4.1-1214-STQ-Exp](https://huggingface.co/florian862-art/DGX-Spark-DeepSeek-V4.1-1214-STQ-Exp) |
| **Muse-Glimmer-1.5-30B** *(Dense)* | `2.00bpw-Attn2.50` · `2.50bpw-Attn3.00` · `3.00bpw-Attn3.50` · `3.50bpw-Attn4.00` | **`Basalt`** · **`Basalt-Ada`** *(Dense STQ)* | [Muse-Glimmer-1.5-30B-STQ-Basalt](https://huggingface.co/florian862-art/Muse-Glimmer-1.5-30B-STQ-Basalt) |
| **ERNIE-5.5-Flash-Preview** *(MoE, Preview)* | `2.750bpw-v2` | **`Basalt`** *(experimental branch / Draft `PR #2335`)* | [ERNIE-5.5-Flash-Preview-STQ-Basalt](https://huggingface.co/florian862-art/ERNIE-5.5-Flash-Preview-STQ-Basalt) |
| **Hy4-flash** *(MoE, Preview)* | `4.000bpw-v2` | **`Basalt`** *(experimental branch / Draft `PR #2593`)* | [Hy4-flash-STQ-Basalt](https://huggingface.co/florian862-art/Hy4-flash-STQ-Basalt) |

---

## Supported Engines

Native hardware decoders for `PAIR1 v8` are implemented in these independent inference engines (refer to each project's own README for engine setup, build flags, and release status):

| Engine | Platform | `PAIR1` Coverage | Link |
| :--- | :--- | :--- | :--- |
| **`jesdga95/basalt`** | NVIDIA Blackwell (`sm_120`, DGX Spark `sm_121`), Ampere+, x86 (`AVX2`/`AVX-512 VNNI`), Arm64 (`NEON`) | Full native decoders for all **36 `PAIR1 v8` types** (`W16` + `Sub-24` + `W18`), dense & MoE | [Basalt README](https://github.com/jesdga95/basalt#readme) |
| **`KurrynDev13/Basalt-Ada`** | NVIDIA Ada Lovelace (RTX 40-series, `sm_89`) | Downstream Basalt fork inheriting `PAIR1 W16` MoE (`DeepSeek-V4.1`, `Qwen4`) & Dense (`Muse-Glimmer`) decoders | [Basalt-Ada Repo](https://github.com/KurrynDev13/Basalt-Ada) |
| **`beamivalice/sushi`** | Apple Silicon (macOS Metal) | Origin of `PAIR1` (`W16`, `n = 24..64`); compatible on `FORMAT.md` Part I tensor math | [Sushi Repo](https://github.com/beamivalice/sushi) |

---

## Evaluation Methodology

KL-divergence (KLD) and speed numbers only mean something when the protocol is explicit. Every measurement below follows these fixed rules:

- **Reference Teacher:** Unmodified official **BF16** base-model logits (never fine-tuned or abliterated teachers).
- **Dense Quality (`Muse-Glimmer-1.5-30B`):** Official Basalt 417-conversation suite (**`jesdga/basalt-quality-v2`**, `205,459` assistant tokens, 6 domains: chat, code, math, reasoning, structured, tools). Lower KLD and higher Top-1 agreement are better.
- **MoE Quality (`DeepSeek-V4.1` / `Qwen4`):** Byte-matched comparisons against BF16 logits (`full96`, `domains10`, `wiki_kld100`), greedy `T = 0`, loop-breaker off.
- **Speed & Footprint (`ABBA`):** Interleaved **`A → B → B → A`** runs on identical hardware (**`1× RTX 5070 Ti 16 GB`**, warm cache, native `jesdga95/basalt` C++/CUDA binaries). Footprint always counts full disk size (weights + host tables such as PLE/Engram).
- **Third-Party Reports:** Public community measurements are always listed separately with user handle and hardware spec.

---

## Core Benchmarks

<p align="center">
  <img src="assets/kpi_overview.svg" alt="Skalith PAIR1 v8 Core Benchmark KPIs" width="100%">
</p>

> **Interactive Explorer & OS VRAM Guide:** Open [`site/index.html`](site/index.html) locally in any browser (works directly via `file://` or `python3 -m http.server -d site`) or via [GitHub Pages](https://florian862-art.github.io/skalith/) once public. For decoder architecture notes and Linux/Windows WDDM VRAM budgets, see [`docs/BASALT_DECODER_AND_SUPPORT.md`](docs/BASALT_DECODER_AND_SUPPORT.md).

### Next Open Steps
1. **Reproducible third-party verification:** Expand automated CPU reference verification across published dense & MoE packs.
2. **Pack coverage & watchlist:** Continue tracking preview architectures (`ERNIE-5.5`, `Hy4-flash`) and DGX Spark (`sm_121`) packs as upstream support matures.
3. **Cross-engine tensor alignment:** Keep `FORMAT.md` Part I cleanly separated and interoperable across CUDA/CPU and Metal decoders.

---

## Honest Trade-offs

| Trade-off | Reality & Why the Advantages Win |
| :--- | :--- |
| **Dedicated runtime vs. GGUF** | Needs native trellis decoders (`Basalt` / `Basalt-Ada` / `Sushi`) instead of `llama.cpp`. That enables **94–98% Blackwell SOL**, `10.73 GiB` PLE, and `0 GiB` Direct-I/O Engram. **Rule of thumb:** GGUF for ≥4-bit portability; `PAIR1 v8` for sub-4-bit quality & speed. |
| **NVFP4 speed with spare VRAM** | On 24–32 GB GPUs with free VRAM, native `NVFP4` is ~6–13% faster on Qwen4 `4.000bpw` before `PR #4468`. But `NVFP4` stops at `~4.5 bpw`, while `PAIR1 v8` scales to 6–16 GB, cuts dense KLD by **−28.2%**, and runs **16–30% faster at Batch-64**. |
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

- **Native Decoders:** [`jesdga95/basalt`](https://github.com/jesdga95/basalt) ([README](https://github.com/jesdga95/basalt#readme), MIT) · [`KurrynDev13/Basalt-Ada`](https://github.com/KurrynDev13/Basalt-Ada) (Ada fork)
- **`PAIR1` Format Origin:** [`beamivalice/sushi`](https://github.com/beamivalice/sushi) (`beamster`, MIT) — `PAIR1_ROWS`, pair-major layout, `tensorCorePerm`
- **Trellis & Hadamard Foundation:** [`turboderp-org/exllamav3`](https://github.com/turboderp-org/exllamav3) (`turboderp`, MIT) — 16×16 trellis framing, `H_128`, `suh`/`svh`
- **`W18` Extension (`217..227`):** `itsmikeybee` in `jesdga95/basalt` PR `#4168` (MIT)
- **Model Packs:** [`huggingface.co/florian862-art`](https://huggingface.co/florian862-art)
- **Collaborations & Inquiries:** Technical collaborations, hardware benchmarking, or format interop — open an issue or reach out via [`@florian862-art`](https://github.com/florian862-art).
- **License:** Code dual-licensed **[Apache-2.0](LICENSE-APACHE) OR [MIT](LICENSE-MIT)** · Spec & Vectors **[CC BY 4.0](LICENSE-CC-BY-4.0)** · See [`NOTICE`](NOTICE) & [`THIRD_PARTY_LICENSES`](THIRD_PARTY_LICENSES).
