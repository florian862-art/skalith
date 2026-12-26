# PAIR1 v8 Tensor Format Specification

**Status:** Normative Reference Specification (`v1.0` — `PAIR1` W16, Sub-24 & W18, 36 Type IDs)  
**Scope:** Part I defines the **engine-agnostic `PAIR1` weight tensor encoding** (valid for both MoE routed experts and dense matrices across runtimes). Part II defines the **`.basalt` container mapping** used by [`jesdga95/basalt`](https://github.com/jesdga95/basalt).

**Upstream Format Origin:** The core `PAIR1` weight format (codebook constants, pair-major layout, and tensor-core tile permutation) was created by `beamster` ([`beamivalice/sushi`](https://github.com/beamivalice/sushi), MIT License), building on [`turboderp-org/exllamav3`](https://github.com/turboderp-org/exllamav3) (MIT License) 16×16 trellis framing and `H_128` incoherence processing. The `.basalt` v2/v3 container, Sub-24 (`n = 16..22`), and `W18` (`n = 44..64`, contributed by `itsmikeybee` in PR `#4168`) extensions originate from [`jesdga95/basalt`](https://github.com/jesdga95/basalt) (MIT License). See [`NOTICE`](NOTICE) and [`THIRD_PARTY_LICENSES`](THIRD_PARTY_LICENSES) for full upstream copyright and license texts.

**Documentation & Reference Code License:** This independent written specification (`FORMAT.md`) and the synthetic conformance vectors under `vectors/` are Copyright (c) 2026 `florian862-art` and `skalith` contributors, licensed under [Creative Commons Attribution 4.0 International (CC BY 4.0)](LICENSE-CC-BY-4.0). All clean-room reference code in this repository (including embedded code snippets, Python/NumPy/Torch readers, dequantizers, and `verify_pack`) is dual-licensed under your choice of [Apache License, Version 2.0](LICENSE-APACHE) or [MIT License](LICENSE-MIT) (`SPDX-License-Identifier: Apache-2.0 OR MIT`). This notice applies strictly to the prose documentation and reference implementation in this repository and makes no claim of ownership over the upstream `PAIR1` format or `.basalt` container.

---

## Part I — Core `PAIR1` Tensor Encoding (Engine-Agnostic)

`PAIR1` is a Hadamard-rotated 16×16 trellis weight encoding where each codeword decodes to an **adjacent pair** of IEEE-754 binary16 (FP16) weights. It originates from `beamivalice/sushi` (`PAIR1` codebook and pair-major layout, building on `turboderp-org/exllamav3`'s 16×16 trellis framing and Hadamard-128 incoherence processing) and is extended in `jesdga95/basalt` with Sub-24 rates (`n = 16..22`) and 18-bit codeword windows (`W18`, `n = 44..64`, contributed by `itsmikeybee` in Basalt PR `#4168`).

All multi-byte integers and IEEE-754 floating-point values are **little-endian**.

### 1. Matrix Geometry & Reconstruction Formula

A `PAIR1` matrix represents a real linear weight matrix $W \in \mathbb{R}^{n_{\text{out}} \times n_{\text{in}}}$ (computing $y = W x$ for column activation $x \in \mathbb{R}^{n_{\text{in}}}$ and output $y \in \mathbb{R}^{n_{\text{out}}}$):

- Both $n_{\text{in}}$ (columns / `K`) and $n_{\text{out}}$ (rows / `M`) **MUST** be positive multiples of $128$.
- Tile counts are $I_T = n_{\text{in}} / 16$ and $O_T = n_{\text{out}} / 16$. Since $128 / 16 = 8$, both $I_T$ and $O_T$ are multiples of $8$ (in particular, $O_T$ is always even).
- Every `PAIR1` tensor consists of three components:
  1. `trellis`: packed pair-major bitstream of `(n_out * n_in * n) / 128` bytes.
  2. `suh`: input channel scale vector of length $n_{\text{in}}$, stored as IEEE-754 binary16 (`2 * n_in` bytes).
  3. `svh`: output channel scale vector of length $n_{\text{out}}$, stored as IEEE-754 binary16 (`2 * n_out` bytes).

Let $H_{128} \in \mathbb{R}^{128 \times 128}$ be the normalized 128-point Sylvester-Hadamard matrix ($H_1 = [1]$, $H_{2k} = \frac{1}{\sqrt{2}}\begin{bmatrix} H_k & H_k \\ H_k & -H_k \end{bmatrix}$, so $H_{128} = H_{128}^\top = H_{128}^{-1}$ with scaling factor $1/\sqrt{128} = 2^{-7/2} \approx 0.08838834764831845$), and let $\mathcal{H}_d = I_{d/128} \otimes H_{128}$ denote block-wise application of $H_{128}$ to consecutive 128-element blocks.

Given the decoded inner matrix $\text{inner} \in \mathbb{R}^{n_{\text{out}} \times n_{\text{in}}}$ (§ 5), the reconstructed dense weight matrix is:

$$W = \mathrm{diag}(\mathrm{svh}) \cdot \mathcal{H}_{n_{\text{out}}} \cdot \mathrm{inner} \cdot \mathcal{H}_{n_{\text{in}}} \cdot \mathrm{diag}(\mathrm{suh})$$

Equivalently, for any activation vector $x \in \mathbb{R}^{n_{\text{in}}}$:

$$y = W x = \mathrm{svh} \odot \mathcal{H}_{n_{\text{out}}}\!\left(\mathrm{inner} \cdot \mathcal{H}_{n_{\text{in}}}\!\left(\mathrm{suh} \odot x\right)\right)$$

*(Note: when storing $W$ in PyTorch `nn.Linear` layout `[n_out, n_in]`, $W$ matches the formula above directly: `y = x @ W.T`.)*

---

### 2. Rate & Type-ID Registry (36 Normative Types)

Each `PAIR1` tensor is parameterized by:
- **Rate $n$** (even integer in $[16, 64]$): the number of `uint16` halfwords per 16×16 tile (`2 * n` bytes per tile, i.e., `16 * n` bits for 256 weights).
- **Effective trellis bits per weight (bpw):** $\text{bpw} = \frac{16 n}{256} = \frac{n}{16}$ (excluding the tiny `suh`/`svh` overhead).
- **Codeword window width $w \in \{16, 18\}$:** number of bits extracted per pair codeword.

All 36 normative `PAIR1 v8` type IDs (as registered in `jesdga95/basalt`):

| Group | Type IDs | Rate $n$ (even) | Window $w$ | Trellis bpw ($n/16$) | Tile Bytes ($2n$) | Count |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **W16 Standard** | `192 .. 212` | `24, 26, ..., 64` | `16` | `1.500 .. 4.000` | `48 .. 128` | `21` |
| **W16 Sub-24** | `213 .. 216` | `16, 18, 20, 22` | `16` | `1.000 .. 1.375` | `32 .. 44` | `4` |
| **W18 Extended** | `217 .. 227` | `44, 46, ..., 64` | `18` | `2.750 .. 4.000` | `88 .. 128` | `11` |
| **Total** | **`192 .. 227`** | **`16 .. 64`** | **`16 / 18`** | **`1.000 .. 4.000`** | **`32 .. 128`** | **`36`** |

Closed-form mappings:
- `192 <= type_id <= 212`: `n = 24 + 2 * (type_id - 192)`, `window = 16`
- `213 <= type_id <= 216`: `n = 16 + 2 * (type_id - 213)`, `window = 16`
- `217 <= type_id <= 227`: `n = 44 + 2 * (type_id - 217)`, `window = 18`

Matrix trellis payload size in bytes:
$$\text{trellis\_bytes}(n_{\text{out}}, n_{\text{in}}, n) = \frac{n_{\text{out}} \cdot n_{\text{in}} \cdot n}{128} = O_T \cdot I_T \cdot 2n$$

---

### 3. Pair-Major Tile Layout (`[OT/2, IT, 2, n]`)

A matrix is tiled into $O_T \times I_T$ blocks of $16 \times 16$ weights, indexed by input tile $k_t \in [0, I_T)$ and output tile $n_t \in [0, O_T)$.

Tiles are stored **pair-major** with shape `[OT/2, IT, 2, n]` of `uint16` (`2 * n` bytes per tile), grouping consecutive output-tile pairs `(2*p, 2*p + 1)` across the full input dimension $k_t$:

$$\text{tile\_byte\_offset}(k_t, n_t) = \left(\left\lfloor \frac{n_t}{2} \right\rfloor \cdot I_T + k_t\right) \cdot 4n + (n_t \bmod 2) \cdot 2n$$

This guarantees that every 32-output-row band (`2` consecutive output tiles) traverses all $I_T$ input tiles contiguously in memory.

---

### 4. Tail-Biting Codeword Bit Extraction

Each 16×16 tile occupies `2 * n` bytes, viewed as `nw = n // 2` little-endian `uint32` words `word[0 .. nw - 1]` (total `16 * n` bits; note that `n` is always even, so `nw >= 8` is an exact integer).

Inside each tile, 128 pair codewords `cw[0 .. 127]` are extracted from a circular (tail-biting) bitstream. For pair index $j \in [0, 127]$:

```python
e = ((2 * j + 2) * n) >> 4           # 1-based end bit position in [1, 16 * n]
hi = (e - 1) // 32                   # upper uint32 word index
lo = (hi + nw - 1) % nw              # preceding uint32 word index (tail-biting wrap)
v = (word[lo] << 32) | word[hi]      # 64-bit window ending at bit (hi + 1) * 32
shift = (hi + 1) * 32 - e            # bit offset of bit e from LSB of v (in [0, 31])
cw[j] = (v >> shift) & ((1 << window) - 1)
```

- When `window == 16`, `cw[j]` is a 16-bit unsigned integer in `[0, 65535]`.
- When `window == 18`, `cw[j]` is an 18-bit unsigned integer in `[0, 262143]`.
- Because `n >= 16` (`nw >= 8`, at least 256 bits per tile) and `window <= 18`, the two-word concatenation `(word[lo] << 32) | word[hi]` always contains all `window` bits without ambiguity.

---

### 5. Pair Codebook (`PAIR1_ROWS`) & Bit-Exact FP16 Decode

Each even rate $n \in \{16, 18, \dots, 64\}$ selects one parameter row `(mult, rot, mask0, mask1)` from the 25-entry `PAIR1_ROWS` table (shared identically by W16 and W18; rates `n = 16..22` reuse the `n = 24` row):

| Rate $n$ | `mult` (hex) | `rot` | `mask0` (hex) | `mask1` (hex) |
| :---: | :---: | :---: | :---: | :---: |
| `16, 18, 20, 22, 24, 26` | `0x58F41BF3` | `3` | `0x8ED78C13` | `0x8EEE8C03` |
| `28` | `0x7AA2BE15` | `3` | `0x8ED78C13` | `0x8ECE8C03` |
| `30` | `0x7B229E11` | `3` | `0x8ED78C13` | `0x8ECE8C03` |
| `32` | `0x3B22BE15` | `3` | `0x8ED78C13` | `0x8ECE8C03` |
| `34, 36, 40` | `0x46C63E17` | `19` | `0x8F9A8E6E` | `0x8E258FFE` |
| `38` | `0x46C63E17` | `19` | `0x8E6E8F9A` | `0x8E258FFE` |
| `42, 44, 46, 48, 50, 52, 54` | `0xF75D60FF` | `19` | `0x8E6E8F9A` | `0x8E258FFE` |
| `56` | `0x82439F67` | `19` | `0x8E6E8F9A` | `0x8E258FAE` |
| `58` | `0xE2C7FC0D` | `19` | `0x8F408FB0` | `0x8F918F89` |
| `60, 62, 64` | `0xE2C7FC0D` | `19` | `0x8F408FA0` | `0x8F118FC9` |

Given codeword `cw` (16-bit or 18-bit unsigned integer) and row `(mult, rot, mask0, mask1)`:

```python
product = (cw * mult) & 0xFFFFFFFF
rot_prod = ((product << rot) | (product >> (32 - rot))) & 0xFFFFFFFF
w0 = half_sum_scaled(product & mask0)
w1 = half_sum_scaled(rot_prod & mask1)
```

where `half_sum_scaled(h)` decodes a 32-bit masked word `h` into one IEEE-754 binary16 value:
1. Interpret low 16 bits `h & 0xFFFF` as IEEE-754 binary16 `lo` (preserving subnormals; all masks keep exponent field $\le 3$, so neither half is ever NaN or Inf).
2. Interpret high 16 bits `(h >> 16) & 0xFFFF` as IEEE-754 binary16 `hi`.
3. Compute `s = f16_rne(f32(lo) + f32(hi))` (round-to-nearest-even to binary16).
4. Compute `w = f16_rne(f32(s) * 4096.0)` (exact power-of-two scaling by $2^{12} = 4096$, lifting all subnormals into normal binary16 range).

**Exactness property:** Every decoded weight `w0`, `w1` is an exact integer multiple of $1/4096$ with $|w \cdot 4096| \le 15464$ ($|w| \le 3.775390625$), guaranteeing bit-identical results across scalar CPU, AVX2, AVX-512, Arm64 NEON, CUDA (`__hadd2` + `__hmul2(..., 0x6c00)`), and Metal implementations.

*(Optimization note: since every row has `rot` in `{3, 19}` and `f16(lo) + f16(hi)` is commutative, pre-swapping the two 16-bit halves of `mask1` whenever `rot == 19` collapses all 25 rows to a constant `rot = 3`.)*

---

### 6. Tensor-Core Tile Permutation (`tensorCorePerm`)

Within each 16×16 tile $(k_t, n_t)$, pair index $j \in [0, 127]$ decodes to two consecutive inputs `(in_local, in_local + 1)` at output row `out_local`:

```python
in_local  = 2 * ((j // 4) % 4) + 8 * (j % 2)       # in {0, 2, 4, 6, 8, 10, 12, 14}
out_local = (j // 16) + 8 * ((j % 4) // 2)         # in {0, 1, ..., 15}
```

The corresponding entries of `inner` (shape `[n_out, n_in]`) are:

```python
inner[16 * nt + out_local, 16 * kt + in_local]     = w0
inner[16 * nt + out_local, 16 * kt + in_local + 1] = w1
```

Every $(r, c) \in [0, 16) \times [0, 16)$ is written **exactly once** as $j$ ranges over $0 \dots 127$.

---

### 7. Conformance Requirements

A conformant `PAIR1 v8` decoder **MUST**:
1. Support all 36 type IDs (`192..227`: W16 `n=24..64`, Sub-24 `n=16..22`, W18 `n=44..64`).
2. Reproduce the exact IEEE-754 binary16 bit patterns of `decode_pair(cw, n)` and `dequant_inner(...)` against the synthetic vectors in [`vectors/pair1_v8_conformance.json`](vectors/pair1_v8_conformance.json).
3. Reject matrices whose `n_in` or `n_out` is not a positive multiple of `128`, or whose trellis byte length does not equal `(n_out * n_in * n) // 128`.
4. Compute `W = diag(svh) @ H_128 @ inner @ H_128 @ diag(suh)` in FP32 or FP64 before final cast (e.g., to BF16 for QuantMark `dequant_ref_only`).

---

## Part II — `.basalt` Container Mapping (`jesdga95/basalt`)

> **Separation of concerns:** Part I above is 100% container-agnostic and applies equally to `.basalt` single-file/multi-part packs and safetensors-based `PAIR1` packs. Part II documents how `jesdga95/basalt` packages `PAIR1 v8` tensors inside `.basalt` files.

### 8. `.basalt` File Header & Section Table (v2 / v3)

A `.basalt` pack starts with a 64 KiB (`65536`-byte) little-endian header block followed by sections aligned to `2 MiB` (`2097152` bytes):

- **`FileHeader` (64 bytes, offset `0`):**
  - `magic[8]` = `b"BASALTMF"`
  - `version` (`uint32`): `2` (single-file) or `3` (single-file or multi-part `NAME-01.basalt`, `NAME-02.basalt`, …)
  - `n_sections` (`uint32`): number of `SectionEntry` records (`<= 511`)
  - `file_bytes` (`uint64`): exact total byte size of this file (truncation check)
  - `part` (`uint8`): 0-based part index (`0` for single-file or part 1)
  - `extra_parts` (`uint8`): number of additional part files (`0` for single-file)
  - `reserved[6]` (`uint8[6]`): zero
  - `pack_id[32]` (`uint8[32]`): SHA-256 pack identity across multi-part files (all zeros in single-file packs). For multi-part packs, `pack_id` is the SHA-256 over every `SectionEntry` in table order: `name_utf8 || 0x00 || u8(part) || u64_le(offset) || u64_le(bytes) || sha256[32]`.
- **`SectionEntry` (128 bytes × `n_sections`, immediately after `FileHeader`):**
  - `name[64]`: NUL-padded UTF-8 section name (e.g., `meta`, `stq`, `experts`, `experts.layout`, `gguf`, `engram`)
  - `offset` (`uint64`): byte offset inside the owning part file (multiple of `2 MiB`)
  - `bytes` (`uint64`): exact section byte length
  - `sha256[32]`: SHA-256 digest of the section bytes
  - `part` (`uint8`): 0-based part file index holding this section
  - `reserved[15]`: zero
- **`PartEntry` (40 bytes × `extra_parts`, immediately after the section table in part 1 only):**
  - `bytes` (`uint64`): expected byte size of part `i + 1`
  - `pack_id[32]`: matching `pack_id`

### 9. Dense `PAIR1` Tensors (`stq` Section + `meta.tensors`)

In dense `PAIR1` packs (such as `Muse-Glimmer-1.5-30B`), quantized linear projections live in section `stq` and are indexed in the JSON section `meta` under `meta["tensors"][name]`:

- `section`: `"stq"`
- `type_id`: `PAIR1` type ID (`192..227`; note: current `jesdga95/basalt` dense `museglimmer` packs restrict dense tensors to W16 `192..212`, while this reference reader supports all 36 `PAIR1` IDs uniformly)
- `shape`: `[K, rows]` (GGUF column-major order: `shape[0] = n_in = K`, `shape[1] = n_out = rows`, both multiples of `128`; reference dequantization returns PyTorch `nn.Linear` shape `[rows, K]`)
- `offset`: byte offset inside section `stq` (**256-byte aligned**)
- `bytes`: exact blob size `rows * K * n // 128 + 2 * (K + rows)`
- `rate_n` *(optional)*: must match `n` implied by `type_id`

Binary blob layout (zero inter-field padding):
```text
[ trellis : (rows * K * n) // 128 bytes ]
[ suh     : 2 * K bytes    (FP16, length K)    ]
[ svh     : 2 * rows bytes (FP16, length rows) ]
```

### 10. MoE Routed Experts (`experts` Section + `experts.layout` v8)

In MoE `PAIR1` packs (such as `Qwen4-35B-A3B` and `DeepSeek-V4.1-Flash`), routed expert blobs live in section `experts` and are indexed by UTF-8 text section `experts.layout`:

- Header comment line: `# experts v8: ... (n_expert N)` (v7 and v8 supported; versions `> 8` rejected)
- Layer summary line: `<layer> <gu_type> <d_type> <layer_offset> <max_blob_bytes> <up_type>`
- Per-expert v8 lines *(optional per layer; when absent, layer is uniform)*:
  `e <layer> <expert> <gu_type> <d_type> <up_type> <blob_bytes>`
  Expert blobs within a v8 layer are stored contiguously in expert order `0 .. n_expert - 1` starting at `<layer_offset>`, with each expert's offset equal to the running sum of preceding `<blob_bytes>`.

For a `PAIR1` expert with hidden size $E = n_{\text{embd}}$ and intermediate size $F = n_{\text{ff}}$ (both multiples of `128`), `gu_type == up_type`, rate $n_{\text{gu}}$ for `gate`/`up` and $n_d$ for `down`, the expert blob has **zero inter-field padding**:

```text
[ gate_trellis : (F * E * n_gu) // 128 bytes ]   # [n_out=F, n_in=E]
[ up_trellis   : (F * E * n_gu) // 128 bytes ]   # [n_out=F, n_in=E]
[ down_trellis : (E * F * n_d)  // 128 bytes ]   # [n_out=E, n_in=F]
[ suh_gate     : 2 * E bytes (FP16)          ]
[ svh_gate     : 2 * F bytes (FP16)          ]
[ suh_up       : 2 * E bytes (FP16)          ]
[ svh_up       : 2 * F bytes (FP16)          ]
[ suh_down     : 2 * F bytes (FP16)          ]
[ svh_down     : 2 * E bytes (FP16)          ]
```

Total blob size:
$$\text{expert\_blob\_bytes} = \frac{E \cdot F \cdot (2 n_{\text{gu}} + n_d)}{128} + 6(E + F)$$
