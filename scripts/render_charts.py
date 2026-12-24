# SPDX-License-Identifier: Apache-2.0 OR MIT
# Copyright (c) 2026 florian862-art and skalith contributors
"""Render publication-grade static SVG charts for README.md from site/data/benchmarks.json."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "site" / "data" / "benchmarks.json"
ASSETS_DIR = ROOT / "assets"


def render_kpi_overview(data: dict) -> str:
    """4-panel publication SVG comparing Dense KLD, Blackwell Prefill, VRAM Waste, and 32 GB PC Footprint."""
    mg = data["dense_muse_glimmer"]
    q4 = data["moe_qwen4"]
    ds = data["moe_deepseek"]

    # Panel 1: Muse-Glimmer Dense KLD (lower is better)
    kld_pair1 = mg["quality_comparison"][0]["mean_kld"]
    kld_nvfp4 = mg["quality_comparison"][1]["mean_kld"]
    max_kld = 0.055

    # Panel 2: Qwen4 Blackwell Prefill (higher is better)
    pp2_base = q4["prefill_abba"][0]["main_toks"]
    pp2_new = q4["prefill_abba"][0]["mxfp8_toks"]
    pp16_base = q4["prefill_abba"][1]["main_toks"]
    pp16_new = q4["prefill_abba"][1]["mxfp8_toks"]

    # Panel 3: Qwen4 32 GB PC System Footprint (lower is better)
    ple_basalt = q4["footprint_32gb_pc"][0]["ple_gib"]
    disk_basalt = q4["footprint_32gb_pc"][0]["total_disk_gib"]
    ple_ref = q4["footprint_32gb_pc"][1]["ple_gib"]
    disk_ref = q4["footprint_32gb_pc"][1]["total_disk_gib"]

    # Panel 4: DeepSeek Sub-2 MoE vs EXL3 (lower is better)
    ds_pair1 = ds["sub2_vs_exl3"][0]["kld"]
    ds_exl3 = ds["sub2_vs_exl3"][1]["kld"]

    def bar_w(val: float, vmax: float, span: float = 250.0) -> float:
        return max(4.0, (val / vmax) * span)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 470" width="960" height="470" role="img" aria-label="Skalith PAIR1 v8 Core Benchmark KPIs">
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
    <style>
      .t-title {{ font: 700 18px Inter, -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; fill: #F3F6FA; }}
      .t-sub {{ font: 500 12px Inter, -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; fill: #8E9BB0; }}
      .t-card {{ font: 700 13.5px Inter, -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; fill: #E6EDF6; }}
      .t-kpi {{ font: 800 22px Inter, -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; fill: #FF8A47; }}
      .t-kpi-t {{ font: 800 22px Inter, -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; fill: #38BDF8; }}
      .t-lbl {{ font: 600 11.5px Inter, -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; fill: #C8D3E3; }}
      .t-val {{ font: 700 11.5px 'JetBrains Mono', ui-monospace, SFMono-Regular, monospace; fill: #F3F6FA; }}
      .t-muted {{ font: 500 10.5px Inter, -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; fill: #7B879B; }}
    </style>
  </defs>

  <rect width="960" height="470" rx="14" fill="url(#bg)" stroke="#242E3F" stroke-width="1.5"/>

  <!-- Header -->
  <text x="28" y="36" class="t-title">Skalith · PAIR1 v8 on Basalt — Verified Core KPIs</text>
  <text x="28" y="55" class="t-sub">Hardware-verified dense &amp; MoE benchmarks on Blackwell (1x RTX 5070 Ti 16 GB, ABBA) · 100% PAIR1 v8 compatible</text>
  <rect x="780" y="20" width="152" height="24" rx="12" fill="#1C2432" stroke="#2F3B4F"/>
  <text x="856" y="36" text-anchor="middle" class="t-val" fill="#FFB36B">36 Types · W16 + W18</text>

  <!-- Panel 1: Dense Muse-Glimmer KLD -->
  <g transform="translate(24, 74)">
    <rect width="444" height="170" rx="10" fill="#131923" stroke="#222C3D"/>
    <text x="18" y="26" class="t-card">1. Dense Quality — Muse-Glimmer-1.5-30B</text>
    <text x="18" y="43" class="t-muted">417-conv BF16 suite · Mean KLD (lower is better)</text>
    <text x="426" y="34" text-anchor="end" class="t-kpi">-28.2% KLD</text>

    <text x="18" y="76" class="t-lbl">PAIR1 3.50-v2 (11.93 GiB)</text>
    <rect x="18" y="83" width="{bar_w(kld_pair1, max_kld, 290):.1f}" height="20" rx="5" fill="url(#accent)"/>
    <text x="{24 + bar_w(kld_pair1, max_kld, 290):.1f}" y="97" class="t-val">{kld_pair1:.5f} · 94.27% Top-1</text>

    <text x="18" y="124" class="t-lbl">Meta QAD-NVFP4 (14.60 GiB)</text>
    <rect x="18" y="131" width="{bar_w(kld_nvfp4, max_kld, 290):.1f}" height="20" rx="5" fill="#3B475C"/>
    <text x="{24 + bar_w(kld_nvfp4, max_kld, 290):.1f}" y="145" class="t-val">{kld_nvfp4:.5f} · 93.10% Top-1</text>
  </g>

  <!-- Panel 2: Blackwell Prefill & Slot Sizing -->
  <g transform="translate(492, 74)">
    <rect width="444" height="170" rx="10" fill="#131923" stroke="#222C3D"/>
    <text x="18" y="26" class="t-card">2. Blackwell Prefill — Qwen4-35B-A3B (PR #4468)</text>
    <text x="18" y="43" class="t-muted">PAIR1 -&gt; MXFP8 vs. origin/main · 1x RTX 5070 Ti (higher is better)</text>
    <text x="426" y="34" text-anchor="end" class="t-kpi-t">+28.3%</text>

    <text x="18" y="74" class="t-lbl">pp16384 · PAIR1-&gt;MXFP8</text>
    <rect x="18" y="80" width="{bar_w(pp16_new, 15000, 290):.1f}" height="18" rx="4" fill="url(#teal)"/>
    <text x="{24 + bar_w(pp16_new, 15000, 290):.1f}" y="93" class="t-val">{pp16_new:,} t/s (+22.7%)</text>

    <text x="18" y="114" class="t-lbl">pp16384 · origin/main (FP16)</text>
    <rect x="18" y="120" width="{bar_w(pp16_base, 15000, 290):.1f}" height="18" rx="4" fill="#3B475C"/>
    <text x="{24 + bar_w(pp16_base, 15000, 290):.1f}" y="133" class="t-val">{pp16_base:,} t/s</text>

    <text x="18" y="156" class="t-muted">pp2048: {pp2_base:,} -&gt; {pp2_new:,} t/s (+28.3%) · Per-expert slot sizing (#4462): -26.8% VRAM waste</text>
  </g>

  <!-- Panel 3: Real 32 GB PC System Footprint -->
  <g transform="translate(24, 262)">
    <rect width="444" height="170" rx="10" fill="#131923" stroke="#222C3D"/>
    <text x="18" y="26" class="t-card">3. Total System Footprint — Qwen4 on 32 GB PCs</text>
    <text x="18" y="43" class="t-muted">Total Disk = Weights + PLE Table (lower is better)</text>
    <text x="426" y="34" text-anchor="end" class="t-kpi">10.73 GiB PLE</text>

    <text x="18" y="76" class="t-lbl">Basalt PAIR1 3.00bpw (IQ4_NL PLE)</text>
    <rect x="18" y="83" width="{bar_w(disk_basalt, 56, 290):.1f}" height="20" rx="5" fill="url(#accent)"/>
    <text x="{24 + bar_w(disk_basalt, 56, 290):.1f}" y="97" class="t-val">{disk_basalt:.2f} GiB ({ple_basalt:.2f} GiB PLE)</text>

    <text x="18" y="124" class="t-lbl">Uncompressed-PLE 2.75bpw Ref</text>
    <rect x="18" y="131" width="{bar_w(disk_ref, 56, 290):.1f}" height="20" rx="5" fill="#3B475C"/>
    <text x="{24 + bar_w(disk_ref, 56, 290):.1f}" y="145" class="t-val">{disk_ref:.2f} GB ({ple_ref:.2f} GB PLE)</text>
  </g>

  <!-- Panel 4: Sub-2 MoE Quality -->
  <g transform="translate(492, 262)">
    <rect width="444" height="170" rx="10" fill="#131923" stroke="#222C3D"/>
    <text x="18" y="26" class="t-card">4. Sub-2-Bit MoE — DeepSeek-V4.1-Flash (763B)</text>
    <text x="18" y="43" class="t-muted">Byte-matched 109.4 GiB packs · Multi-domain KLD (lower is better)</text>
    <text x="426" y="34" text-anchor="end" class="t-kpi-t">1.94x Better</text>

    <text x="18" y="76" class="t-lbl">PAIR1 1.550-Core (109.4 GiB)</text>
    <rect x="18" y="83" width="{bar_w(ds_pair1, 0.21, 290):.1f}" height="20" rx="5" fill="url(#teal)"/>
    <text x="{24 + bar_w(ds_pair1, 0.21, 290):.1f}" y="97" class="t-val">{ds_pair1:.4f} KLD (-48.4%)</text>

    <text x="18" y="124" class="t-lbl">EXL3 1.55bpw Hybrid (109.4 GiB)</text>
    <rect x="18" y="131" width="{bar_w(ds_exl3, 0.21, 290):.1f}" height="20" rx="5" fill="#3B475C"/>
    <text x="{24 + bar_w(ds_exl3, 0.21, 290):.1f}" y="145" class="t-val">{ds_exl3:.4f} KLD</text>
  </g>

  <!-- Footer -->
  <text x="28" y="454" class="t-muted">Source: site/data/benchmarks.json (2026-12-24) · Dense 3.00-v2 reaches 572.6 tok/s (--spec 16) &amp; 639.2 tok/s Batch-64 on 1x 16 GB · DeepSeek Engram uses 0 GiB RAM via Direct-I/O</text>
</svg>
"""


def render_pair1_pipeline() -> str:
    """Clean architecture diagram showing Offline Encoder -> PAIR1 v8 Tensor -> Basalt Hardware Decoders."""
    return """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 280" width="960" height="280" role="img" aria-label="PAIR1 v8 Format and Basalt Hardware Decoder Architecture">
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
    <style>
      .h1 {{ font: 700 16px Inter, -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; fill: #F3F6FA; }}
      .h2 {{ font: 700 12.5px Inter, -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; fill: #F3F6FA; }}
      .p  {{ font: 500 11px Inter, -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; fill: #9AA6B8; }}
      .m  {{ font: 600 11px 'JetBrains Mono', ui-monospace, SFMono-Regular, monospace; fill: #FFB36B; }}
      .mb {{ font: 600 10.5px 'JetBrains Mono', ui-monospace, SFMono-Regular, monospace; fill: #7DD3FC; }}
    </style>
  </defs>

  <rect width="960" height="280" rx="14" fill="url(#pbg)" stroke="#242E3F" stroke-width="1.5"/>
  <text x="26" y="34" class="h1">How PAIR1 v8 Connects Offline Trellis Encoding to Native Basalt Hardware Decoders</text>
  <text x="26" y="52" class="p">Engine-agnostic tensor encoding (Part I of FORMAT.md) · 100% bit-exact across CPU, CUDA, and Skalith Python reference</text>

  <!-- Box 1: Offline Encoder (Conceptual) -->
  <g transform="translate(24, 72)">
    <rect width="268" height="176" rx="10" fill="#131923" stroke="#2A3548"/>
    <rect width="268" height="28" rx="10" fill="#1D2635"/>
    <text x="14" y="19" class="h2">1. Offline Encoder (Conceptual)</text>
    <text x="14" y="48" class="p">• Channel scaling (suh / svh)</text>
    <text x="14" y="68" class="p">• Block-128 Hadamard rotation (H_128)</text>
    <text x="14" y="88" class="p">• Hessian-guided Block-16 LDLQ</text>
    <text x="14" y="108" class="p">• Viterbi trellis search on PAIR1_ROWS</text>
    <text x="14" y="128" class="p">• Sensitivity-based per-expert rate plan</text>
    <text x="14" y="156" class="m">Paid once offline · 0 runtime overhead</text>
  </g>

  <line x1="294" y1="160" x2="334" y2="160" stroke="#FF8A47" stroke-width="2.2" marker-end="url(#arr)"/>

  <!-- Box 2: Open PAIR1 v8 Tensor Standard -->
  <g transform="translate(340, 72)">
    <rect width="280" height="176" rx="10" fill="#171E2B" stroke="url(#pember)" stroke-width="1.8"/>
    <rect width="280" height="28" rx="10" fill="#271D1A"/>
    <text x="14" y="19" class="h2">2. Open PAIR1 v8 Tensor (Skalith Spec)</text>
    <text x="14" y="48" class="m">W = diag(svh)·H_128·inner·H_128·diag(suh)</text>
    <text x="14" y="72" class="p">• Pair-major tiles: [OT/2, IT, 2, n]</text>
    <text x="14" y="92" class="p">• 36 normative types (1.000–4.000 bpw):</text>
    <text x="24" y="110" class="mb">W16: 192..212 · Sub-24: 213..216 · W18: 217..227</text>
    <text x="14" y="132" class="p">• Exact FP16 pair codebook (scale 4096)</text>
    <text x="14" y="156" class="m">Verified by skalith-verify &amp; QuantMark ref</text>
  </g>

  <line x1="622" y1="160" x2="662" y2="160" stroke="#FF8A47" stroke-width="2.2" marker-end="url(#arr)"/>

  <!-- Box 3: Basalt Hardware Decoder -->
  <g transform="translate(668, 72)">
    <rect width="268" height="176" rx="10" fill="#131923" stroke="#2A3548"/>
    <rect width="268" height="28" rx="10" fill="#162833"/>
    <text x="14" y="19" class="h2">3. Basalt Native Decoders</text>
    <text x="14" y="48" class="p">• Blackwell sm_120 PAIR1 -&gt; MXFP8 prefill</text>
    <text x="14" y="68" class="p">• Overflow-safe FP16-&gt;FP16 Block-MMA</text>
    <text x="14" y="88" class="p">• No lossy A8 activation quantization</text>
    <text x="14" y="108" class="p">• Bit-exact AVX2 / AVX-512 VNNI / NEON</text>
    <text x="14" y="128" class="p">• 3-tier VRAM-&gt;RAM-&gt;NVMe + Direct-I/O</text>
    <text x="14" y="156" class="mb">STACK:0 LOCAL:0 · 94–98% Blackwell SOL</text>
  </g>
</svg>
"""


def main() -> None:
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    (ASSETS_DIR / "kpi_overview.svg").write_text(render_kpi_overview(data), encoding="utf-8")
    (ASSETS_DIR / "pair1_pipeline.svg").write_text(render_pair1_pipeline(), encoding="utf-8")
    print("Rendered assets/kpi_overview.svg and assets/pair1_pipeline.svg")


if __name__ == "__main__":
    main()
