# Scoria

**Lightweight `PAIR1 v8` Trellis Specification, Standalone CPU Reference Dequantizer, `.basalt` Reader & Integrity Verifier**

[![License: Apache-2.0 OR MIT](https://img.shields.io/badge/code%20license-Apache--2.0%20OR%20MIT-blue.svg)](LICENSE-APACHE)
[![Spec License: CC BY 4.0](https://img.shields.io/badge/spec%20license-CC%20BY%204.0-lightgrey.svg)](LICENSE-CC-BY-4.0)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-3776ab.svg)](pyproject.toml)

*Scoria* is lightweight, dark basaltic volcanic rock — fitting for sub-4-bit trellis compression built for high-speed execution in [`jesdga95/basalt`](https://github.com/jesdga95/basalt) & **Basalt Desktop**.

**Scoria** provides the normative, clean-room specification and pure-Python CPU reference tooling for **`PAIR1 v8`** weight tensors — covering all **36 normative types** (`W16` standard `n=24..64`, `Sub-24` `n=16..22`, and `W18` `n=44..64`) for both **MoE routed experts** and **dense projections**.

### Design Principles
- **Tensor Spec First, Container Agnostic:** [FORMAT.md](FORMAT.md) strictly separates the core `PAIR1` tensor encoding (Part I) from the `.basalt` container mapping (Part II), enabling cross-engine tensor interoperability (e.g. PC/NVIDIA CUDA & CPU in [`jesdga95/basalt`](https://github.com/jesdga95/basalt) / **Basalt Desktop**, and Apple Silicon Metal in [`beamivalice/sushi`](https://github.com/beamivalice/sushi)) while keeping containers and runtimes autonomous.
- **Zero Build / Zero GPU Required:** Pure Python + NumPy CPU reference decoder (optional PyTorch for [`kindlingai/quantmark`](https://github.com/kindlingai/quantmark) `dequant_ref_only` evaluation).
- **Bit-Exact & Clean-Room:** Derived strictly against the open `PAIR1` specification and public `jesdga95/basalt` MIT decoders; zero GPL code, zero model weights, deterministic conformance test vectors included.

---

## What's Included

| Component | Path | Purpose |
| :--- | :--- | :--- |
| **Normative Specification** | [`FORMAT.md`](FORMAT.md) | Core `PAIR1 v8` tensor encoding (all 36 types, codebook, `H_128`, `suh`/`svh`, permutation) + `.basalt` v2/v3 & `experts.layout` v8 mapping |
| **Codebook & Type Registry** | [`scoria/constants.py`](scoria/constants.py) | All 36 type IDs (`192..227`), 25-row `PAIR1_ROWS` table, exact geometry helpers |
| **CPU Reference Dequantizer** | [`scoria/dequant.py`](scoria/dequant.py) | Bit-exact `decode_pair_u16`, `extract_tile_codewords`, `dequant_inner`, `hadamard128`, `dequant_matrix`, `dequant_dense_blob`, `dequant_expert_blob` |
| **`.basalt` Container Reader** | [`scoria/basalt_reader.py`](scoria/basalt_reader.py) | Read-only `.basalt` v2/v3 header, multi-part `pack_id` & SHA-256 checks, dense `stq` index & `experts.layout` v7/v8 parser |
| **Pack Integrity Verifier** | [`scoria/verify_pack.py`](scoria/verify_pack.py) | CLI (`scoria-verify`) checking container bounds, alignment, SHA-256 digests, all type IDs/blob sizes, exhaustive finite `suh`/`svh`, sampled dequant sanity, and optional `--check-release-meta` hygiene |
| **QuantMark Adapter Draft** | [`scoria/quantmark_adapter.py`](scoria/quantmark_adapter.py) | `BasaltPair1Adapter` matching `kindlingai/quantmark` `QuantAdapter` (`dequant_ref_only`) + [`docs/QUANTMARK_PR_CHECKLIST.md`](docs/QUANTMARK_PR_CHECKLIST.md) |
| **Conformance Vectors & Tests** | [`vectors/`](vectors/) · [`tests/`](tests/) | Deterministic synthetic vectors for all 36 types + full CPU `pytest` suite |

---

## Quickstart

```bash
pip install -e ".[dev]"
pytest -v
```

### Dequantize a `PAIR1` Matrix in Python (CPU-only)

```python
import numpy as np
from scoria import dequant_matrix, pair1_type_info

info = pair1_type_info(204)  # W16, n=48 (3.000 bpw)
# trellis: bytes of length (n_out * n_in * info.rate_n) // 128
# suh: float16 array of shape (n_in,)
# svh: float16 array of shape (n_out,)
W = dequant_matrix(trellis, suh, svh, type_id=204, n_out=256, n_in=256)
# W has shape (256, 256), dtype float32: W = diag(svh) @ H_128 @ inner @ H_128 @ diag(suh)
```

### Verify a `.basalt` Pack

```bash
# Fast structural, alignment, type-ID, layout, exhaustive scale finiteness & sampled dequant check:
scoria-verify /path/to/model.basalt

# Full pre-release verification (SHA-256 digests + release metadata hygiene):
scoria-verify /path/to/model.basalt --check-sha256 --check-release-meta --sample-tensors 8 --json
```

---

## Ecosystem & Credits

- **Inference Runtime (PC / NVIDIA CUDA & CPU):** [`jesdga95/basalt`](https://github.com/jesdga95/basalt) & **Basalt Desktop** — native Blackwell (`sm_120`) / Ada / Ampere CUDA, AVX2 / AVX-512 VNNI, and Arm64 NEON execution of `PAIR1 v8` dense & MoE packs.
- **Format Origin (`PAIR1`):** [`beamivalice/sushi`](https://github.com/beamivalice/sushi) (`beamster`, MIT) — origin of the `PAIR1` codebook (`PAIR1_ROWS`), pair-major tile layout, and tensor-core tile permutation.
- **Trellis & Hadamard Foundation:** [`turboderp-org/exllamav3`](https://github.com/turboderp-org/exllamav3) (`turboderp`, MIT) — 16×16 trellis framing, `H_128` incoherence processing, and `suh`/`svh` scaling conventions.
- **`W18` Extension (`type_id 217..227`):** Contributed by `itsmikeybee` in `jesdga95/basalt` PR `#4168` (MIT).
- **Independent Verification:** Designed to integrate cleanly with [`kindlingai/quantmark`](https://github.com/kindlingai/quantmark) (`dequant_ref_only` / `Verified` / `benchmax: OK`). See [`docs/QUANTMARK_PR_CHECKLIST.md`](docs/QUANTMARK_PR_CHECKLIST.md).

---

## Licensing

- **Code** (`scoria/`, `scripts/`, `tests/`): Dual-licensed under **[Apache-2.0](LICENSE-APACHE) OR [MIT](LICENSE-MIT)** (`SPDX-License-Identifier: Apache-2.0 OR MIT`) — enabling frictionless adoption in both Apache-2.0 projects (e.g., `kindlingai/quantmark`) and MIT projects (e.g., `jesdga95/basalt`, `beamivalice/sushi`).
- **Specification & Synthetic Vectors** (`FORMAT.md`, `vectors/`): Licensed under **[CC BY 4.0](LICENSE-CC-BY-4.0)**.
- See [`NOTICE`](NOTICE) and [`THIRD_PARTY_LICENSES`](THIRD_PARTY_LICENSES) for full clean-room declarations and upstream attributions.
