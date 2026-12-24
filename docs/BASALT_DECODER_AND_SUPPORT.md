# Basalt Hardware Decoder Optimizations & Engine Support

`PAIR1 v8` is co-designed with **[`jesdga95/basalt`](https://github.com/jesdga95/basalt)** and **Basalt Desktop** so sub-4-bit trellis weights run near hardware Speed-of-Light (SOL) on consumer NVIDIA GPUs and x86/Arm64 CPUs without Python wrappers.

---

## 1. Key Decoder Optimizations in Basalt

1. **`PAIR1 -> MXFP8` Blackwell (`sm_120`) Tensor Core Prefill (`PR #4461`, `PR #4468`):**
   - Dequantizes all 36 `W16 + Sub-24 + W18` types directly into OCP `MXFP8` microscaling blocks (`mxf8f6f4`, FP32 accumulation) without forcing lossy `A8` INT8 activation quantization.
   - Verified on `1× RTX 5070 Ti 16 GB`: **`+20.2% to +28.3%`** faster prefill on `Qwen4-35B-A3B` (`pp2048: 4,369 -> 5,605 t/s`, `pp16384: 11,051 -> 13,564 t/s`, `2.500bpw-8GB` streaming `+21.9–25.6%`) with `STACK:0 LOCAL:0`, `0` compute-sanitizer errors, and bit-exact decode.
2. **Overflow-Safe `FP16 -> FP16` Block-MMA Decode (`PR #3637`):**
   - Per-128-block power-of-two activation scaling caps `amax <= 64`, guaranteeing `128 * 64 * 4 = 32,768 < 65,504` (strictly overflow-proof for FP16-accumulate MMA) while keeping decode fidelity within **`+0.000019` KLD** of FP32 reference.
   - On dense `Muse-Glimmer-1.5-30B` (`3.00-v2`, `1× 16 GB`), reaches **`159.4` conv / `572.6` struct / `120.5` prose tok/s** (`--spec 16`), **`60.0 tok/s`** (`--spec 0`), and **`639.2 tok/s`** at Batch-64 (`+16–30%` faster than NVFP4, 100% batch-identical).
3. **Per-Expert VRAM Slot Sizing (`PR #4462`, Beta / In Review):**
   - Mixed-bitrate `experts.layout` v8 packs previously padded every VRAM cache slot to `max_blob_bytes`. Per-expert slot sizing cuts expert cache VRAM waste by **`−26.8%`** (`6.33 -> 4.63 GiB` on 1 GPU; `12.96 -> 9.52 GiB` in 2-GPU split).
4. **Bit-Exact Multi-ISA CPU Decoders (`AVX2`, `AVX2-VNNI`, `AVX-512 VNNI`, `Arm64 NEON`):**
   - All CPU ISAs compute identical 4-quarter `int32` dot reductions (`|w * 4096| <= 15,464`, `|qi| <= 16,384`, strictly overflow-free) before `fma(s, d[b] / 4096, acc)` — producing bit-exact outputs across scalar, x86, and Arm64 for hybrid RAM/VRAM offloading.
5. **Compressed Host Tables & Direct-I/O:**
   - **Qwen4 PLE:** `10.73 GiB IQ4_NL` (`26.55 GiB` total disk for `3.000bpw-16GB`) instead of `38.15 GB` uncompressed PLE (`50.94 GB` disk), fitting comfortably on 32 GB PCs.
   - **DeepSeek-V4.1 Engram:** `150.2 GiB Q6_K` streams via `--ple-io direct` at **`0 GiB RAM`**.

---

## 2. Engine Support Matrix (Production · Beta · Watchlist)

| Model / Feature | Status | Scope & Notes | Reference |
| :--- | :---: | :--- | :--- |
| **DeepSeek-V4.1-Flash (763B MoE)** | 🟢 **Production** | All 36 `PAIR1` types, CUDA + AVX2/AVX-512/NEON, Direct-I/O `Q6_K` Engram, `DSpark` | `jesdga95/basalt:main` |
| **Qwen4-35B-A3B (MoE)** | 🟢 **Production** | All 36 `PAIR1` types, `IQ4_NL` PLE, 3-tier VRAM/RAM/NVMe cache, `DFlash-2` / `MTP` | `jesdga95/basalt:main` |
| **Muse-Glimmer-1.5-30B (Dense)** | 🟢 **Production** | Dense `PAIR1` (`#3637`) + `PAIR1 -> MXFP8` prefill (`#4461`), `FP16->FP16` Block-MMA, `DFlash-2` | `jesdga95/basalt:main` |
| **Qwen4 `PAIR1 -> MXFP8` & Slot Sizing** | 🟡 **Beta / In Review** | `+20.2–28.3%` prefill across all 36 types + `−26.8%` expert cache VRAM waste | `PR #4468`, `PR #4462` |
| **DeepSeek-V4.1 `PAIR1 -> MXFP8` Prefill** | 🟡 **Beta / Upcoming PR** | Halves VRAM dequant ring (`1 B` vs `2 B`) & speeds up Blackwell prefill | Next upstream PR |
| **ERNIE-5.5-Flash-Preview (MoE)** | 🔵 **Watchlist** | Experimental STQ preview; requires rebase onto current upstream `main` | Draft `PR #2335` |
| **Hy4-flash (MoE)** | 🔵 **Watchlist** | Experimental STQ preview; requires rebase onto current upstream `main` | Draft `PR #2593` |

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
