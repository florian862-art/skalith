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
  <strong>Open <code>PAIR1 v8</code> Trellis Specification · Bit-Exact CPU Reference Dequantizer · <code>.basalt</code> Reader &amp; Verifier</strong><br>
  <em>Natively decoded in <a href="https://github.com/jesdga95/basalt">jesdga95/basalt</a> (<a href="https://github.com/jesdga95/basalt#readme">README</a>) · Tensor standard compatible with <a href="https://github.com/beamivalice/sushi">beamivalice/sushi</a> (<code>W16</code>)</em>
</p>

<p align="center">
  <a href="#what-is-skalith">What Is Skalith?</a> ·
  <a href="#evaluation-methodology">Methodology</a> ·
  <a href="#core-benchmarks--verified-kpis">Benchmarks</a> ·
  <a href="FORMAT.md">Normative <code>FORMAT.md</code></a> ·
  <a href="docs/HOW_PAIR1_WORKS.md">How <code>PAIR1 v8</code> Works</a> ·
  <a href="docs/BASALT_DECODER_AND_SUPPORT.md">Basalt Decoders &amp; Support</a> ·
  <a href="https://florian862-art.github.io/skalith/">Interactive Explorer</a>
</p>

---

## What Is Skalith?

**Skalith** (*scale* + *lithos*) is an **independent, open specification and standalone CPU verification toolkit** for **`PAIR1 v8`** sub-4-bit trellis weight tensors (`1.000–4.000 bpw`, all **36 normative types**: `W16` standard `n = 24..64`, `Sub-24` `n = 16..22`, and `W18` `n = 44..64`) covering both **MoE routed experts** and **dense matrices**.

Why this repository exists:
1. **One clean, normative format reference ([`FORMAT.md`](FORMAT.md)):** Separates the **engine-agnostic `PAIR1 v8` tensor encoding** (Part I: `H_128`, `suh`/`svh`, pair-major tiles `[OT/2, IT, 2, n]`, tail-biting W16/W18 windows, exact FP16 `PAIR1_ROWS` codebook, `tensorCorePerm`) from the **`.basalt` v2/v3 container mapping** (Part II), enabling independent auditing and cross-engine interoperability (`Basalt` CUDA/CPU and `Sushi` Metal) while keeping each runtime autonomous.
2. **Bit-exact CPU reference decoding & integrity verification (`skalith-verify`):** Pure Python 3.10+ and NumPy — zero GPU or CUDA build required — so anyone can inspect, decode, hash-verify, and audit `.basalt` `PAIR1 v8` model packs independently.
3. **Transparent hardware-verified benchmarks:** Reproducible KPIs and OS-aware VRAM tables sourced from a single structured data file ([`site/data/benchmarks.json`](site/data/benchmarks.json)) for packs executed on the native decoders implemented in [`jesdga95/basalt`](https://github.com/jesdga95/basalt).

<p align="center">
  <img src="assets/pair1_pipeline.svg" alt="PAIR1 v8 Format and Native Hardware Decoder Pipeline" width="100%">
</p>

### Clear Boundary — Open Standard vs. Curated Release Pipeline
- **Open in Skalith (this repository):** Normative `FORMAT.md`, bit-exact pure-Python/NumPy CPU reference decoder, `.basalt` v2/v3 & `experts.layout` v8 reader, `skalith-verify` integrity & metadata hygiene CLI, optional PyTorch evaluation adapter, and deterministic synthetic conformance vectors (all 36 types).
- **Independent Curated Releases (Out of Scope / Private):** The offline encoder implementation, calibration corpus curation, automated pack orchestration, and end-to-end release QA suites remain outside this specification repository.

---

## Evaluation Methodology

Because KL-divergence (KLD) and throughput numbers are only meaningful when the exact evaluation protocol is disclosed, every measurement reported in this repository follows these fixed rules:

| Dimension | Protocol Used Here |
| :--- | :--- |
| **Teacher / Reference** | Unmodified official **BF16** base model logits (no fine-tuned or abliterated teachers). |
| **Dense Quality (`Muse-Glimmer-1.5-30B`)** | Official Basalt 417-conversation multi-domain BF16 suite (**`jesdga/basalt-quality-v2`**, `205,459` assistant tokens across 6 domains: chat, code, math, reasoning, structured/JSON, tools). Reports mean per-token KL divergence (`KLD`, lower is better) and Top-1 token agreement (`%`, higher is better) against BF16. |
| **MoE Quality (`DeepSeek-V4.1` / `Qwen4`)** | Byte-matched / iso-hardware comparisons against BF16 teacher logits (`full96`, `domains10`, `wiki_kld100`) evaluated with greedy decoding (`T = 0`, loop-breaker off). |
| **Throughput & Memory (`ABBA`)** | Controlled interleaved **`A → B → B → A`** runs on identical hardware (**`1× RTX 5070 Ti 16 GB`**, Blackwell `sm_120`, warm cache) using native `jesdga95/basalt` C++/CUDA binaries — reporting median `tok/s`, exact on-disk GiB (weights + host tables such as PLE/Engram), and resident VRAM (`STACK:0 LOCAL:0`). |
| **Community Reports** | Third-party measurements shared publicly by HuggingFace users on their own hardware are **always listed separately** from our controlled ABBA runs and attributed by handle + GPU/RAM spec. |

---

## Core Benchmarks & Verified KPIs

<p align="center">
  <img src="assets/kpi_overview.svg" alt="Skalith PAIR1 v8 Core Benchmark KPIs" width="100%">
</p>

> **Interactive Explorer:** Open [`site/index.html`](site/index.html) locally in any browser (works directly via `file://` or `python3 -m http.server -d site`) or visit [GitHub Pages](https://florian862-art.github.io/skalith/) once public for interactive charts, an interactive 16×16 `PAIR1` tile inspector, OS-aware VRAM matrices, and independent community reports. All charts are generated from [`site/data/benchmarks.json`](site/data/benchmarks.json).

---

## Native Decoders in `jesdga95/basalt` & Engine Support Status

Full native hardware decoders for all 36 `PAIR1 v8` types are implemented directly in **[`jesdga95/basalt`](https://github.com/jesdga95/basalt)** (see the official [Basalt README](https://github.com/jesdga95/basalt#readme) and model documentation) without Python wrappers or lossy runtime `A8` activation quantization. Technical kernel details and the OS-aware Linux/Windows WDDM VRAM matrix are documented in [`docs/BASALT_DECODER_AND_SUPPORT.md`](docs/BASALT_DECODER_AND_SUPPORT.md):

| Model / Capability | Status | Details | Upstream Reference |
| :--- | :---: | :--- | :--- |
| **DeepSeek-V4.1-Flash (763B MoE)** | 🟢 **Production** | All 36 `PAIR1` types (`W16` + `Sub-24` + `W18`), CUDA + bit-exact `AVX2`/`AVX-512 VNNI`/`NEON`, `0 GiB RAM` Direct-I/O `Q6_K` Engram, `DSpark` | [`jesdga95/basalt`](https://github.com/jesdga95/basalt#readme) (`main`) |
| **Qwen4-35B-A3B (MoE)** | 🟢 **Production** | All 36 `PAIR1` types, `10.73 GiB IQ4_NL` PLE (32 GB PC friendly), 3-tier VRAM/RAM/NVMe cache, `DFlash-2` / `MTP` | [`jesdga95/basalt`](https://github.com/jesdga95/basalt#readme) (`main`) |
| **Muse-Glimmer-1.5-30B (Dense)** | 🟢 **Production** | Dense `PAIR1` (`PR #3637`) + `PAIR1 -> MXFP8` prefill (`PR #4461`), overflow-safe `FP16->FP16` Block-MMA (`STACK:0 LOCAL:0`), `DFlash-2` `--spec 16` | [`jesdga95/basalt`](https://github.com/jesdga95/basalt#readme) (`main`) |
| **Qwen4 `PAIR1 -> MXFP8` Prefill & Slot Sizing** | 🟡 **Beta / In Review** | `+20.2–28.3%` Blackwell prefill (`13,564 t/s` @ `pp16384`, all 36 types) + `−26.8%` per-expert VRAM cache waste | `PR #4468`, `PR #4462` |
| **ERNIE-5.5-Flash-Preview (MoE)** | 🔵 **Watchlist** | Experimental STQ preview branch; requires rebase onto current upstream `main` | Draft `PR #2335` |
| **Hy4-flash (MoE)** | 🔵 **Watchlist** | Experimental STQ preview branch; requires rebase onto current upstream `main` | Draft `PR #2593` |

---

## Honest Trade-offs (and Why the Advantages Win)

| Trade-off | Reality & Why Advantages Outweigh It |
| :--- | :--- |
| **Dedicated trellis runtime vs. universal GGUF** | `PAIR1 v8` requires a native trellis decoder (implemented in `jesdga95/basalt` / Basalt Desktop on PC/NVIDIA/CPU, and `beamivalice/sushi` on Apple Silicon Metal). That hardware-aware layout unlocks **94–98% Blackwell SOL**, `10.73 GiB` PLE, `0 GiB` Direct-I/O Engram, and `572 t/s` `DFlash-2`. Use GGUF for ≥4-bit universal portability; use `PAIR1 v8` for sub-4-bit quality & speed. |
| **Hardware `NVFP4` speed when VRAM is abundant** | On 24–32 GB Blackwell GPUs with spare VRAM, native hardware `NVFP4` keeps a modest raw speed edge (~6–13% on Qwen4 `4.000bpw` before `PR #4468`). `NVFP4` cannot scale below `~4.5 bpw`, whereas `PAIR1 v8` scales down to 16 / 12 / 8 / 6 GB, beats Meta QAD-NVFP4 in **6/6 domains (−28.2% KLD)** on dense Muse-Glimmer, and runs **16–30% faster at `T=64` batching**. |
| **Higher one-time offline encode time & `128`-alignment** | Curvature-aware trellis search takes longer offline than scalar rounding, and matrices must be divisible by `128`. Cost is paid **once** offline for up to **1.94× lower sub-2-bit KLD** with zero runtime tax; non-128 tensors (norms, routers, embeddings) stay lossless in BF16/MXFP8 inside the same `.basalt` pack. |
| **Windows WDDM overhead & low-core heavy spill** | Windows 11 WDDM reserves `~1.5–2.0 GiB` extra VRAM (vs. `~0.4 GiB` Linux headless), and 8-core CPUs under heavy 30+ GiB SSD spill see I/O + CPU-decode contention. Right-sizing the tier with our [OS VRAM matrix](docs/BASALT_DECODER_AND_SUPPORT.md#3-os-aware-vram--context-matrix) keeps residency at 95–100%, where `PAIR1` beats GGUF by **15–34%** using far less RAM. |

---

## Repository Contents & Quickstart

| Component | Path | Purpose |
| :--- | :--- | :--- |
| **Normative Spec** | [`FORMAT.md`](FORMAT.md) | Core `PAIR1 v8` tensor encoding (Part I) + `.basalt` v2/v3 & `experts.layout` v8 mapping (Part II) |
| **Codebook & Dequantizer** | [`skalith/constants.py`](skalith/constants.py) · [`skalith/dequant.py`](skalith/dequant.py) | All 36 type IDs (`192..227`), 25-row `PAIR1_ROWS`, bit-exact FP16 pair decode, `H_128`, dense & MoE blob dequant |
| **`.basalt` Reader & Verifier** | [`skalith/basalt_reader.py`](skalith/basalt_reader.py) · [`skalith/verify_pack.py`](skalith/verify_pack.py) | Read-only `.basalt` v2/v3 + multi-part `pack_id`/SHA-256 + `skalith-verify` CLI (`--check-sha256`, `--check-release-meta`) |
| **Evaluation Adapter** | [`skalith/quantmark_adapter.py`](skalith/quantmark_adapter.py) | Optional PyTorch BF16 reference-dequant adapter (`BasaltPair1Adapter`) for external evaluation harnesses |
| **Interactive Docs & Charts** | [`site/`](site/) · [`assets/`](assets/) · [`scripts/render_charts.py`](scripts/render_charts.py) | Zero-build HTML explorer (`file://` & GitHub Pages) & single-source-of-truth SVG generator |
| **Conformance Vectors & Tests** | [`vectors/`](vectors/) · [`tests/`](tests/) | Deterministic synthetic vectors for all 36 types + 24 CPU `pytest` tests (~1.5 s) |

```bash
pip install -e ".[dev]"
pytest -v

# Fast structural, alignment, type-ID, layout & exhaustive suh/svh finiteness check:
skalith-verify /path/to/model.basalt

# Full pre-release verification (SHA-256 + release metadata hygiene):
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

## Ecosystem, Credits & Licensing

- **Native Inference Decoders:** [`jesdga95/basalt`](https://github.com/jesdga95/basalt) ([README](https://github.com/jesdga95/basalt#readme), MIT)
- **Format Origin (`PAIR1`):** [`beamivalice/sushi`](https://github.com/beamivalice/sushi) (`beamster`, MIT) — `PAIR1_ROWS` codebook, pair-major layout, `tensorCorePerm`
- **Trellis & Hadamard Foundation:** [`turboderp-org/exllamav3`](https://github.com/turboderp-org/exllamav3) (`turboderp`, MIT) — 16×16 trellis framing, `H_128`, `suh`/`svh`
- **`W18` Extension (`type_id 217..227`):** `itsmikeybee` in `jesdga95/basalt` PR `#4168` (MIT)
- **Model Packs:** [`huggingface.co/florian862-art`](https://huggingface.co/florian862-art)
- **Collaborations & Inquiries:** Technical collaborations, hardware benchmarking, or format interop — open a discussion/issue or reach out via [`@florian862-art`](https://github.com/florian862-art).
- **Code License:** Dual-licensed **[Apache-2.0](LICENSE-APACHE) OR [MIT](LICENSE-MIT)** (`SPDX-License-Identifier: Apache-2.0 OR MIT`) · **Spec & Vectors:** **[CC BY 4.0](LICENSE-CC-BY-4.0)** · See [`NOTICE`](NOTICE) & [`THIRD_PARTY_LICENSES`](THIRD_PARTY_LICENSES).
