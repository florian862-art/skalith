# Native Hardware Decoders in `jesdga95/basalt` & Engine Support

All 36 normative `PAIR1 v8` types are natively decoded in **[`jesdga95/basalt`](https://github.com/jesdga95/basalt)** (see the official [Basalt README](https://github.com/jesdga95/basalt#readme) and model documentation), running near hardware Speed-of-Light (SOL) on consumer NVIDIA GPUs and x86/Arm64 CPUs without Python wrappers.

---

## 1. Key Decoder Optimizations in Basalt

1. **`PAIR1 -> MXFP8` Blackwell (`sm_120`) Tensor Core Prefill (`PR #4461`, `PR #4468`):**
   - Dequantizes all 36 `W16 + Sub-24 + W18` types directly into OCP `MXFP8` microscaling blocks (`mxf8f6f4`, FP32 accumulation) without forcing lossy `A8` INT8 activation quantization.
   - Verified on `1× RTX 5070 Ti 16 GB`: **`+20.2% to +28.3%`** faster prompt prefill on `Qwen4-35B-A3B` (`2K-token prompt / pp2048: 4,369 -> 5,605 t/s`, `16K-token prompt / pp16384: 11,051 -> 13,564 t/s`, `2.500bpw-8GB` streaming `+21.9–25.6%`) with zero GPU register spills (`STACK:0 LOCAL:0`), `0` compute-sanitizer errors, and bit-exact decode.
2. **Overflow-Safe `FP16 -> FP16` Block-MMA Decode (`PR #3637`):**
   - Per-128-block power-of-two activation scaling caps `amax <= 64`, guaranteeing `128 * 64 * 4 = 32,768 < 65,504` (strictly overflow-proof for FP16-accumulate MMA) while keeping decode fidelity within **`+0.000019` KLD** of FP32 reference.
   - On dense `Muse-Glimmer-1.5-30B` (`3.00-v2`, `1× 16 GB`), reaches **`159.4` conv / `572.6` struct / `120.5` prose tok/s** (`--spec 16`), **`60.0 tok/s`** (`--spec 0`), and **`639.2 tok/s`** at Batch-64 (`+16–30%` faster than NVFP4, 100% batch-identical).
3. **Per-Expert VRAM Slot Sizing (`PR #4462`, Merged on `main`):**
   - Mixed-bitrate `experts.layout` v8 packs previously padded every VRAM cache slot to `max_blob_bytes`. Per-expert slot sizing cuts expert cache VRAM waste by **`−26.8%`** (`6.33 -> 4.63 GiB` on 1 GPU; `12.96 -> 9.52 GiB` in 2-GPU split).
4. **Bit-Exact Multi-ISA CPU Decoders (`AVX2`, `AVX2-VNNI`, `AVX-512 VNNI`, `Arm64 NEON`):**
   - All CPU ISAs compute identical 4-quarter `int32` dot reductions (`|w * 4096| <= 15,464`, `|qi| <= 16,384`, strictly overflow-free) before `fma(s, d[b] / 4096, acc)` — producing bit-exact outputs across scalar, x86, and Arm64 for hybrid RAM/VRAM offloading.
5. **Compressed Host Tables & Direct-I/O:**
   - **Qwen4 PLE:** `10.73 GiB IQ4_NL` (`26.88 GiB` total disk / `25.20 GiB` active for `v4 3.200bpw-16GB`) instead of `38.15 GB` uncompressed PLE (`50.94 GB` disk), fitting comfortably on 32 GB PCs.
   - **DeepSeek-V4.1 Engram:** `150.2 GiB Q6_K` streams via `--ple-io direct` at **`0 GiB RAM`**.
6. **Dense STQ Trunk, Opt-In Compact DFlash-2 Drafter & Native Runtime LoRA (`main`):**
   - **Dense STQ Trunk Projections (`PR #5023`):** Enables `meta.dense_stq` dense trunk projections for `Qwen4-35B-A3B v4` packs.
   - **Opt-In `STQ_PAIR1` DFlash-2 Drafter (`PR #5181`):** Reduces the Muse-Glimmer DFlash-2 drafter footprint from `1.74 GiB` down to `~0.87 GiB` (`*-STQDrafter.basalt`).
   - **Native Runtime LoRA (`--adapter`, `PR #5681` / `#5682` / `#5683`):** Supports runtime LoRA adapters directly on `Qwen4-35B-A3B`, `Hy4.1-flash`, `DeepSeek-V4.1`, and `Muse-Glimmer-1.5-30B` STQ packs while keeping base weights unmodified.

---

## 2. Available Model Packs & Hardware Targets

Published `PAIR1 v8` (`STQ` `.basalt`) packs built and tested for upstream **[`jesdga95/basalt`](https://github.com/jesdga95/basalt#readme)** (refer to Basalt's own repository for upstream engine releases and PR status):

| Model | Base License | Target Segment | Available Variants / Tiers | Primary Engine |
| :--- | :---: | :--- | :--- | :---: |
| **Qwen4-35B-A3B** *(MoE)* | `Apache-2.0` | Consumer PC *(6–16 GB GPU, consumer RAM)* → 24 GB Prosumer | `v4`: `2.000bpw-6GB-8GB` · `2.500bpw-8GB` · `3.000bpw-16GB` · `3.200bpw-16GB` · `4.000bpw-24GB` | `Basalt` *(`main`)* |
| **Muse-Glimmer-1.5-30B** *(Dense)* | `Apache-2.0` *(+ Usage Policy)* | Consumer PC *(12–16 GB GPU)* → 24 GB+ Dev / Workstation | `2.00bpw-Attn2.50` · `2.50bpw-Attn3.00` · `3.00bpw-Attn3.50` · `3.50bpw-Attn4.00` *(+ `*-STQDrafter.basalt`)* | `Basalt` |
| **Hy4.1-flash** *(MoE, Vision + DFly2.1)* | `Tencent Hy v1.0` | Workstation / Team Server *(64–96 GB RAM or 96 GB GPU)* | `3.000bpw` · `3.500bpw` · `4.000bpw` *(60.9–78.2 GiB active)* | `Basalt` *(`main`)* |
| **DeepSeek-V4.1-Flash-1214 · DGX Spark** | `MIT` | Compact AI Dev Appliance *(DGX Spark `128 GB` UMA & `96–128 GB` RAM PCs)* | `1.550bpw Core` *(109.4 GiB active, English & Coding specialty)* | `Basalt` *(`main`)* |
| **DeepSeek-V4.1-Flash-1214** *(763B MoE)* | `MIT` | SOHO & Small/Medium Team AI Servers *(e.g. RTX PRO / Multi-GPU)* | `1.750bpw-v2` · `2.250bpw` · `2.750bpw` · `3.250bpw` | `Basalt` |
| **Hy4-flash** *(MoE)* | `Tencent Hy v1.0` | Workstation / Team Server | `4.000bpw-v2` | `Basalt` *(`main`)* |
| **ERNIE-5.5-Flash-Preview** *(MoE)* | `Apache-2.0` | Workstation / Team Server *(128–192 GB RAM + ≥16 GB GPU)* | `2.750bpw-v2` *(108.5 GiB active, DSpark)* | `Basalt` *(`main`)* |

> **Note on downstream forks:** Independent forks such as [`KurrynDev13/Basalt-Ada`](https://github.com/KurrynDev13/Basalt-Ada) (RTX 40-series / Ada Lovelace) inherit upstream Basalt's `PAIR1 W16` MoE and dense decoders. Our primary focus and testing target upstream `jesdga95/basalt`.

---

## 3. OS-Aware VRAM & Context Matrix

Real available VRAM depends strongly on OS and display load: **Linux Headless** (`~0.4 GiB` OS/CUDA overhead), **Linux Desktop** (`~0.9 GiB`), vs. **Windows Display WDDM** (`~1.5–2.0 GiB`). Conservative reference for `Muse-Glimmer-1.5-30B` (`--kv int8`, `--vram-reserve-mib 300`, `1` slot, `images=off`):

| Pack | Mode | Loaded Weights | GPU | Linux Headless | Linux Desktop | Windows WDDM |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `3.50bpw-Attn4.00` | `--spec 16` | `13.67 GiB` | **24 GB+** | up to `~1M` | up to `~960K` | up to `~768K` |
| `3.50bpw-Attn4.00` | `--spec 0` | `11.93 GiB` | **16 GB** | `~320K` | `~256K` | `~64K–128K` |
| `3.00bpw-Attn3.50` | `--spec 0` | `10.47 GiB` | **16 GB** | `~512K` | `~448K` | `~256K–320K` |
| `3.00bpw-Attn3.50` | `--spec 16` | `12.21 GiB` | **16 GB** | `~256K` | `~160K–192K` | `~16K–32K` *(no vision)* |
| `2.50bpw-Attn3.00` | `--spec 16` | `10.74 GiB` | **16 GB** | `~480K` | `~384K` | `~192K–256K` |
| `2.50bpw-Attn3.00` | `--spec 0` | `9.00 GiB` | **12 GB** | `~256K` | `~160K–192K` | `~64K` |
| `2.00bpw-Attn2.50` | `--spec 16` | `9.28 GiB` | **12 GB** | `~128K` | `~32K–64K` | Use `--spec 0` (`128K+`) |

> **Linux Host-RAM Tip for Large MoEs:** On Linux kernels `6.17+`, adding `kho=off cma=0` to `GRUB_CMDLINE_LINUX_DEFAULT` reclaims several GiB of reserved kernel memory so Basalt can pin more MoE experts in RAM without SSD spill.
