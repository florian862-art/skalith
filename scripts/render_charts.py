# SPDX-License-Identifier: Apache-2.0 OR MIT
# Copyright (c) 2026 florian862-art and skalith contributors
"""Render publication-grade static SVG charts for README.md and file:// fallback data from site/data/benchmarks.json."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "site" / "data" / "benchmarks.json"
FALLBACK_JS_PATH = ROOT / "site" / "data" / "benchmarks.js"
ASSETS_DIR = ROOT / "assets"

FONT_SANS = "Inter, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'DejaVu Sans', sans-serif"
FONT_MONO = "'JetBrains Mono', ui-monospace, SFMono-Regular, 'DejaVu Sans Mono', monospace"


def render_kpi_overview(data: dict) -> str:
    """4-panel publication SVG comparing Dense KLD, Blackwell Prefill, 32 GB PC Footprint, and Sub-2 MoE KLD."""
    mg = data["dense_muse_glimmer"]
    q4 = data["moe_qwen4"]
    ds = data["moe_deepseek"]

    kld_pair1 = mg["quality_comparison"][0]["mean_kld"]
    kld_nvfp4 = mg["quality_comparison"][1]["mean_kld"]

    pp2_base = q4["prefill_abba"][0]["main_toks"]
    pp2_new = q4["prefill_abba"][0]["mxfp8_toks"]
    pp16_base = q4["prefill_abba"][1]["main_toks"]
    pp16_new = q4["prefill_abba"][1]["mxfp8_toks"]

    ple_basalt = q4["footprint_32gb_pc"][0]["ple_gib"]
    disk_basalt = q4["footprint_32gb_pc"][0]["total_disk_gib"]
    ple_ref = q4["footprint_32gb_pc"][1]["ple_gib"]
    disk_ref = q4["footprint_32gb_pc"][1]["total_disk_gib"]

    ds_pair1 = ds["sub2_vs_exl3"][0]["kld"]
    ds_exl3 = ds["sub2_vs_exl3"][1]["kld"]

    def bar_w(val: float, vmax: float, span: float = 215.0) -> float:
        return max(6.0, min(span, (val / vmax) * span))

    w_p1_a = bar_w(kld_pair1, 0.055)
    w_p1_b = bar_w(kld_nvfp4, 0.055)

    w_p2_a = bar_w(pp16_new, 15000.0)
    w_p2_b = bar_w(pp16_base, 15000.0)

    w_p3_a = bar_w(disk_basalt, 56.0)
    w_p3_b = bar_w(disk_ref, 56.0)

    w_p4_a = bar_w(ds_pair1, 0.20)
    w_p4_b = bar_w(ds_exl3, 0.20)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 500" width="960" height="500" role="img" aria-label="Skalith PAIR1 v8 Core Benchmark KPIs">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#0E1219"/>
      <stop offset="100%" stop-color="#141A24"/>
    </linearGradient>
    <linearGradient id="accent" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#FF7A2F"/>
      <stop offset="100%" stop-color="#E63E26"/>
    </linearGradient>
    <linearGradient id="teal" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#2DD4BF"/>
      <stop offset="100%" stop-color="#0EA5E9"/>
    </linearGradient>
  </defs>

  <rect width="960" height="500" rx="14" fill="url(#bg)" stroke="#242E3F" stroke-width="1.5"/>

  <!-- Header -->
  <text x="28" y="36" font-family="{FONT_SANS}" font-size="18" font-weight="700" fill="#F3F6FA">Skalith · PAIR1 v8 on Basalt — Verified Core KPIs</text>
  <text x="28" y="55" font-family="{FONT_SANS}" font-size="11.5" font-weight="500" fill="#8E9BB0">Official BF16 KLD (jesdga/basalt-quality-v2, 417 conv) &amp; ABBA runs (1x RTX 5070 Ti, native basalt C++/CUDA)</text>
  <rect x="768" y="19" width="164" height="26" rx="13" fill="#1C2432" stroke="#2F3B4F"/>
  <text x="850" y="36" text-anchor="middle" font-family="{FONT_MONO}" font-size="11" font-weight="700" fill="#FFB36B">36 Types · W16 + W18</text>

  <!-- Panel 1: Dense Muse-Glimmer KLD -->
  <g transform="translate(24, 76)">
    <rect width="444" height="184" rx="10" fill="#131923" stroke="#222C3D"/>
    <text x="18" y="28" font-family="{FONT_SANS}" font-size="13.5" font-weight="700" fill="#E6EDF6">1. Dense — Muse-Glimmer-1.5-30B</text>
    <rect x="314" y="12" width="114" height="24" rx="7" fill="#2A1C16" stroke="#FF7A2F" stroke-opacity="0.45"/>
    <text x="371" y="28" text-anchor="middle" font-family="{FONT_MONO}" font-size="12" font-weight="700" fill="#FF8A47">-28.2% KLD</text>
    <text x="18" y="47" font-family="{FONT_SANS}" font-size="10.5" font-weight="500" fill="#7B879B">417-conv BF16 suite · Mean KLD (lower is better)</text>

    <text x="18" y="80" font-family="{FONT_SANS}" font-size="11.5" font-weight="600" fill="#C8D3E3">PAIR1 3.50-v2 (11.93 GiB)</text>
    <rect x="18" y="88" width="{w_p1_a:.1f}" height="20" rx="5" fill="url(#accent)"/>
    <text x="{26 + w_p1_a:.1f}" y="102" font-family="{FONT_MONO}" font-size="11" font-weight="700" fill="#F3F6FA">{kld_pair1:.5f} · 94.27% Top-1</text>

    <text x="18" y="132" font-family="{FONT_SANS}" font-size="11.5" font-weight="600" fill="#C8D3E3">Meta QAD-NVFP4 (14.60 GiB)</text>
    <rect x="18" y="140" width="{w_p1_b:.1f}" height="20" rx="5" fill="#3B475C"/>
    <text x="{26 + w_p1_b:.1f}" y="154" font-family="{FONT_MONO}" font-size="11" font-weight="700" fill="#C8D3E3">{kld_nvfp4:.5f} · 93.10% Top-1</text>
  </g>

  <!-- Panel 2: Blackwell Prefill & Slot Sizing -->
  <g transform="translate(492, 76)">
    <rect width="444" height="184" rx="10" fill="#131923" stroke="#222C3D"/>
    <text x="18" y="28" font-family="{FONT_SANS}" font-size="13.5" font-weight="700" fill="#E6EDF6">2. Blackwell Prompt Prefill — Qwen4</text>
    <rect x="334" y="12" width="94" height="24" rx="7" fill="#122633" stroke="#38BDF8" stroke-opacity="0.45"/>
    <text x="381" y="28" text-anchor="middle" font-family="{FONT_MONO}" font-size="12" font-weight="700" fill="#38BDF8">+28.3%</text>
    <text x="18" y="47" font-family="{FONT_SANS}" font-size="10.5" font-weight="500" fill="#7B879B">PAIR1 -&gt; MXFP8 vs. FP16 Baseline · 1x RTX 5070 Ti (higher is better)</text>

    <text x="18" y="78" font-family="{FONT_SANS}" font-size="11.5" font-weight="600" fill="#C8D3E3">16K-Token Prompt · PAIR1 -&gt; MXFP8</text>
    <rect x="18" y="85" width="{w_p2_a:.1f}" height="19" rx="5" fill="url(#teal)"/>
    <text x="{26 + w_p2_a:.1f}" y="99" font-family="{FONT_MONO}" font-size="11" font-weight="700" fill="#F3F6FA">{pp16_new:,} t/s (+22.7%)</text>

    <text x="18" y="122" font-family="{FONT_SANS}" font-size="11.5" font-weight="600" fill="#C8D3E3">16K-Token Prompt · FP16 Baseline</text>
    <rect x="18" y="129" width="{w_p2_b:.1f}" height="19" rx="5" fill="#3B475C"/>
    <text x="{26 + w_p2_b:.1f}" y="143" font-family="{FONT_MONO}" font-size="11" font-weight="700" fill="#C8D3E3">{pp16_base:,} t/s</text>

    <text x="18" y="169" font-family="{FONT_SANS}" font-size="10.2" font-weight="500" fill="#8E9BB0">2K-Token Prompt: {pp2_base:,} -&gt; {pp2_new:,} t/s (+28.3%) · Per-expert slots: -26.8% VRAM waste</text>
  </g>

  <!-- Panel 3: Real 32 GB PC System Footprint -->
  <g transform="translate(24, 276)">
    <rect width="444" height="184" rx="10" fill="#131923" stroke="#222C3D"/>
    <text x="18" y="28" font-family="{FONT_SANS}" font-size="13.5" font-weight="700" fill="#E6EDF6">3. Consumer PC Footprint — Qwen4</text>
    <rect x="302" y="12" width="126" height="24" rx="7" fill="#2A1C16" stroke="#FF7A2F" stroke-opacity="0.45"/>
    <text x="365" y="28" text-anchor="middle" font-family="{FONT_MONO}" font-size="12" font-weight="700" fill="#FF8A47">10.73 GiB PLE</text>
    <text x="18" y="47" font-family="{FONT_SANS}" font-size="10.5" font-weight="500" fill="#7B879B">Total Disk = Weights + PLE Table (lower is better)</text>

    <text x="18" y="80" font-family="{FONT_SANS}" font-size="11.5" font-weight="600" fill="#C8D3E3">Basalt PAIR1 v4 3.20bpw (IQ4_NL PLE)</text>
    <rect x="18" y="88" width="{w_p3_a:.1f}" height="20" rx="5" fill="url(#accent)"/>
    <text x="{26 + w_p3_a:.1f}" y="102" font-family="{FONT_MONO}" font-size="11" font-weight="700" fill="#F3F6FA">{disk_basalt:.2f} GiB ({ple_basalt:.2f} PLE)</text>

    <text x="18" y="132" font-family="{FONT_SANS}" font-size="11.5" font-weight="600" fill="#C8D3E3">Uncompressed-PLE 2.75bpw Ref</text>
    <rect x="18" y="140" width="{w_p3_b:.1f}" height="20" rx="5" fill="#3B475C"/>
    <text x="{26 + w_p3_b:.1f}" y="154" font-family="{FONT_MONO}" font-size="11" font-weight="700" fill="#C8D3E3">{disk_ref:.2f} GB ({ple_ref:.2f} PLE)</text>
  </g>

  <!-- Panel 4: Sub-2 MoE Quality -->
  <g transform="translate(492, 276)">
    <rect width="444" height="184" rx="10" fill="#131923" stroke="#222C3D"/>
    <text x="18" y="28" font-family="{FONT_SANS}" font-size="13.5" font-weight="700" fill="#E6EDF6">4. Sub-2-Bit MoE — DeepSeek 763B</text>
    <rect x="310" y="12" width="118" height="24" rx="7" fill="#122633" stroke="#38BDF8" stroke-opacity="0.45"/>
    <text x="369" y="28" text-anchor="middle" font-family="{FONT_MONO}" font-size="12" font-weight="700" fill="#38BDF8">1.94x Better</text>
    <text x="18" y="47" font-family="{FONT_SANS}" font-size="10.5" font-weight="500" fill="#7B879B">Byte-matched 109.4 GiB packs · Multi-domain KLD (lower is better)</text>

    <text x="18" y="80" font-family="{FONT_SANS}" font-size="11.5" font-weight="600" fill="#C8D3E3">PAIR1 1.550-Core (109.4 GiB)</text>
    <rect x="18" y="88" width="{w_p4_a:.1f}" height="20" rx="5" fill="url(#teal)"/>
    <text x="{26 + w_p4_a:.1f}" y="102" font-family="{FONT_MONO}" font-size="11" font-weight="700" fill="#F3F6FA">{ds_pair1:.4f} KLD (-48.4%)</text>

    <text x="18" y="132" font-family="{FONT_SANS}" font-size="11.5" font-weight="600" fill="#C8D3E3">EXL3 1.55bpw Hybrid (109.4 GiB)</text>
    <rect x="18" y="140" width="{w_p4_b:.1f}" height="20" rx="5" fill="#3B475C"/>
    <text x="{26 + w_p4_b:.1f}" y="154" font-family="{FONT_MONO}" font-size="11" font-weight="700" fill="#C8D3E3">{ds_exl3:.4f} KLD</text>
  </g>

  <!-- Footer -->
  <text x="28" y="484" font-family="{FONT_SANS}" font-size="10.5" font-weight="500" fill="#7B879B">Source: site/data/benchmarks.json ({data["updated"]}) · Dense 3.00-v2: 572.6 tok/s (--spec 16) &amp; 639.2 tok/s Batch-64 · DeepSeek Engram: 0 GiB RAM Direct-I/O</text>
</svg>
"""


def render_pair1_pipeline() -> str:
    """Clean architecture diagram showing Offline Encoder -> PAIR1 v8 Tensor -> Basalt Hardware Decoders."""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 296" width="960" height="296" role="img" aria-label="PAIR1 v8 Format and Basalt Hardware Decoder Architecture">
  <defs>
    <linearGradient id="pbg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#0E1219"/>
      <stop offset="100%" stop-color="#141A24"/>
    </linearGradient>
    <linearGradient id="pember" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#FF7A2F"/>
      <stop offset="100%" stop-color="#E63E26"/>
    </linearGradient>
    <marker id="arr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#FF8A47"/>
    </marker>
  </defs>

  <rect width="960" height="296" rx="14" fill="url(#pbg)" stroke="#242E3F" stroke-width="1.5"/>
  <text x="24" y="34" font-family="{FONT_SANS}" font-size="16" font-weight="700" fill="#F3F6FA">How PAIR1 v8 Connects Offline Trellis Encoding to Native Hardware Decoders</text>
  <text x="24" y="53" font-family="{FONT_SANS}" font-size="11.5" font-weight="500" fill="#8E9BB0">Engine-agnostic tensor encoding (Part I of FORMAT.md) · Natively decoded in jesdga95/basalt &amp; Skalith CPU ref</text>

  <!-- Box 1: Offline Encoder (Conceptual) -->
  <g transform="translate(20, 74)">
    <rect width="282" height="198" rx="10" fill="#131923" stroke="#2A3548" stroke-width="1.2"/>
    <path d="M 10 0 H 272 A 10 10 0 0 1 282 10 V 32 H 0 V 10 A 10 10 0 0 1 10 0 Z" fill="#1D2635"/>
    <text x="14" y="21" font-family="{FONT_SANS}" font-size="12.5" font-weight="700" fill="#F3F6FA">1. Offline Encoding (Conceptual)</text>
    <text x="14" y="54" font-family="{FONT_SANS}" font-size="11" font-weight="500" fill="#CBD5E1">• Channel scaling (suh / svh)</text>
    <text x="14" y="76" font-family="{FONT_SANS}" font-size="11" font-weight="500" fill="#CBD5E1">• Block-128 Hadamard rotation (H_128)</text>
    <text x="14" y="98" font-family="{FONT_SANS}" font-size="11" font-weight="500" fill="#CBD5E1">• Curvature-aware trellis search</text>
    <text x="14" y="120" font-family="{FONT_SANS}" font-size="11" font-weight="500" fill="#CBD5E1">• Mixed bitrates across 36 PAIR1 types</text>
    <text x="14" y="142" font-family="{FONT_SANS}" font-size="11" font-weight="500" fill="#CBD5E1">• Multi-domain BF16 release QA</text>
    <line x1="14" y1="160" x2="268" y2="160" stroke="#242E3F" stroke-width="1"/>
    <text x="14" y="180" font-family="{FONT_MONO}" font-size="10.2" font-weight="600" fill="#FFB36B">Paid once offline · 0 runtime tax</text>
  </g>

  <line x1="305" y1="173" x2="325" y2="173" stroke="#FF8A47" stroke-width="2.4" marker-end="url(#arr)"/>

  <!-- Box 2: Open PAIR1 v8 Tensor Standard -->
  <g transform="translate(332, 74)">
    <rect width="296" height="198" rx="10" fill="#171E2B" stroke="url(#pember)" stroke-width="1.8"/>
    <path d="M 10 1 H 286 A 9 9 0 0 1 295 10 V 32 H 1 V 10 A 9 9 0 0 1 10 1 Z" fill="#2A1C16"/>
    <text x="14" y="21" font-family="{FONT_SANS}" font-size="12.5" font-weight="700" fill="#FFB36B">2. Open PAIR1 v8 Tensor (Skalith Spec)</text>
    <text x="14" y="54" font-family="{FONT_MONO}" font-size="9.8" font-weight="700" fill="#FFB36B">W = diag(svh)·H_128·inner·H_128·diag(suh)</text>
    <text x="14" y="78" font-family="{FONT_SANS}" font-size="11" font-weight="500" fill="#CBD5E1">• Pair-major tiles: [OT/2, IT, 2, n]</text>
    <text x="14" y="100" font-family="{FONT_SANS}" font-size="11" font-weight="500" fill="#CBD5E1">• 36 normative types (1.000–4.000 bpw):</text>
    <text x="14" y="119" font-family="{FONT_MONO}" font-size="9" font-weight="600" fill="#7DD3FC">W16 192..212 · Sub-24 213..216 · W18 217..227</text>
    <text x="14" y="142" font-family="{FONT_SANS}" font-size="11" font-weight="500" fill="#CBD5E1">• Exact FP16 pair codebook (scale 4096)</text>
    <line x1="14" y1="160" x2="282" y2="160" stroke="#362825" stroke-width="1"/>
    <text x="14" y="180" font-family="{FONT_MONO}" font-size="10.2" font-weight="600" fill="#FFB36B">skalith-verify &amp; bit-exact CPU ref</text>
  </g>

  <line x1="631" y1="173" x2="651" y2="173" stroke="#FF8A47" stroke-width="2.4" marker-end="url(#arr)"/>

  <!-- Box 3: Basalt Hardware Decoder -->
  <g transform="translate(658, 74)">
    <rect width="282" height="198" rx="10" fill="#131923" stroke="#2A3548" stroke-width="1.2"/>
    <path d="M 10 0 H 272 A 10 10 0 0 1 282 10 V 32 H 0 V 10 A 10 10 0 0 1 10 0 Z" fill="#142936"/>
    <text x="14" y="21" font-family="{FONT_SANS}" font-size="12.5" font-weight="700" fill="#7DD3FC">3. Basalt Native Decoders</text>
    <text x="14" y="54" font-family="{FONT_SANS}" font-size="11" font-weight="500" fill="#CBD5E1">• Blackwell sm_120 PAIR1 -&gt; MXFP8</text>
    <text x="14" y="76" font-family="{FONT_SANS}" font-size="11" font-weight="500" fill="#CBD5E1">• Overflow-safe FP16-&gt;FP16 Block-MMA</text>
    <text x="14" y="98" font-family="{FONT_SANS}" font-size="11" font-weight="500" fill="#CBD5E1">• Zero lossy A8 activation quant</text>
    <text x="14" y="120" font-family="{FONT_SANS}" font-size="11" font-weight="500" fill="#CBD5E1">• Bit-exact AVX2 / AVX-512 / NEON</text>
    <text x="14" y="142" font-family="{FONT_SANS}" font-size="11" font-weight="500" fill="#CBD5E1">• 3-tier VRAM-&gt;RAM-&gt;NVMe + Direct-I/O</text>
    <line x1="14" y1="160" x2="268" y2="160" stroke="#242E3F" stroke-width="1"/>
    <text x="14" y="180" font-family="{FONT_MONO}" font-size="10.2" font-weight="600" fill="#7DD3FC">0 Register Spills · 94–98% SOL</text>
  </g>
</svg>
"""


def main() -> None:
    raw = DATA_PATH.read_text(encoding="utf-8")
    data = json.loads(raw)
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    (ASSETS_DIR / "kpi_overview.svg").write_text(render_kpi_overview(data), encoding="utf-8")
    (ASSETS_DIR / "pair1_pipeline.svg").write_text(render_pair1_pipeline(), encoding="utf-8")
    FALLBACK_JS_PATH.write_text(
        "// Auto-generated from site/data/benchmarks.json by scripts/render_charts.py (enables file:// offline preview)\n"
        f"window.__SKALITH_BENCHMARKS__ = {json.dumps(data, indent=2)};\n",
        encoding="utf-8",
    )
    print("Rendered assets/kpi_overview.svg, assets/pair1_pipeline.svg, and site/data/benchmarks.js")


if __name__ == "__main__":
    main()
