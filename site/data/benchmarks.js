// Auto-generated from site/data/benchmarks.json by scripts/render_charts.py (enables file:// offline preview)
window.__SKALITH_BENCHMARKS__ = {
  "schema_version": "1.0",
  "updated": "2026-12-28",
  "hardware_note": "Primary ABBA benchmarks measured on 1x RTX 5070 Ti 16 GB (Blackwell sm_120) unless noted otherwise.",
  "hero_kpis": [
    {
      "id": "dense_kld",
      "value": "\u221228% KLD",
      "label": "Lower Error vs. Official 4-Bit",
      "detail": "Muse-Glimmer-1.5-30B (3.5bpw, 11.9 GiB) achieves lower BF16 KLD than Meta's official QAD-NVFP4 (14.6 GiB) across 6/6 domains in 2.7 GiB less VRAM."
    },
    {
      "id": "dense_12_16gb",
      "value": "12\u201316 GB VRAM",
      "label": "30B Dense on Consumer GPUs",
      "detail": "Muse-Glimmer 30B runs cleanly on 12 GB GPUs (2.5bpw) and delivers flagship quality on 16 GB (3.0\u20133.5bpw, up to 572 t/s with DFlash-2)."
    },
    {
      "id": "qwen4_consumer",
      "value": "6\u201316 GB VRAM",
      "label": "Qwen4-35B on Consumer PCs",
      "detail": "Scales from 6\u20138 GB entry GPUs to full-VRAM 16 GB builds (26.6 GiB total disk vs. 50.9 GB uncompressed) \u2014 built to fit 32 GB RAM PCs."
    },
    {
      "id": "deepseek_scale",
      "value": "1.9\u00d7 Lower KLD",
      "label": "Sub-2-Bit 763B \u00b7 DGX Spark & SOHO",
      "detail": "Byte-matched at 109.4 GiB on DeepSeek-V4.1-Flash-1214 (1.55bpw PAIR1 vs. 1.55bpw EXL3 baseline) \u2014 scaling from DGX Spark up to 3.25bpw team servers."
    }
  ],
  "dense_muse_glimmer": {
    "model": "Muse-Glimmer-1.5-30B (Dense)",
    "suite": "417-conversation BF16 Quality-Suite v2 (jesdga/basalt-quality-v2, 205,459 assistant tokens)",
    "quality_comparison": [
      {
        "arm": "PAIR1 3.50-v2 (Basalt)",
        "text_gib": 11.93,
        "mean_kld": 0.03529,
        "top1_pct": 94.27,
        "highlight": true,
        "note": "Wins 6/6 domains vs. QAD-NVFP4 (-28.2% KLD, 31.8 sigma); 2.67 GiB smaller"
      },
      {
        "arm": "Meta QAD-NVFP4 (Official)",
        "text_gib": 14.6,
        "mean_kld": 0.04911,
        "top1_pct": 93.1,
        "highlight": false,
        "note": "Quantization-aware trained FP4 official checkpoint (requires 2x 16 GB or 24 GB+ for all-in)"
      },
      {
        "arm": "PAIR1 3.00-v2 (Basalt)",
        "text_gib": 10.47,
        "mean_kld": 0.0598,
        "top1_pct": 92.4,
        "highlight": true,
        "note": "All-in on 1x 16 GB (13.86 GiB w/ DFlash-2 + Vision + 128K KV); beats NVFP4 PPL ratio (1.0689 vs. 1.0707)"
      },
      {
        "arm": "PAIR1 2.50-v2 (Basalt)",
        "text_gib": 9.0,
        "mean_kld": 0.1201,
        "top1_pct": 89.61,
        "highlight": true,
        "note": "256K + DFlash-2 all-in on 16 GB; 96.91% Reasoning / 96.69% Tools Top-1"
      }
    ],
    "throughput_comparison": [
      {
        "workload": "Conv (--spec 16)",
        "pair1_1x16gb": 159.4,
        "nvfp4_2x16gb": 139.0
      },
      {
        "workload": "Struct (--spec 16)",
        "pair1_1x16gb": 572.6,
        "nvfp4_2x16gb": 558.0
      },
      {
        "workload": "Prose (--spec 16)",
        "pair1_1x16gb": 120.5,
        "nvfp4_2x16gb": 84.5
      },
      {
        "workload": "Greedy (--spec 0)",
        "pair1_1x16gb": 60.0,
        "nvfp4_2x16gb": 51.0
      }
    ],
    "batch64_toks": 639.2,
    "batch64_vs_nvfp4": "+16% to +30% faster at Batch-64 (100% batch-identical)"
  },
  "moe_qwen4": {
    "model": "Qwen4-35B-A3B (MoE, 256 routed experts)",
    "prefill_abba": [
      {
        "label": "2K-Token Prompt (All-VRAM)",
        "main_toks": 4369,
        "mxfp8_toks": 5605,
        "gain_pct": 28.3
      },
      {
        "label": "16K-Token Prompt (All-VRAM)",
        "main_toks": 11051,
        "mxfp8_toks": 13564,
        "gain_pct": 22.7
      }
    ],
    "streaming_gain_pct": "+21.9% to +25.6% faster prompt prefill on 2.500bpw-8GB streaming",
    "slot_sizing": [
      {
        "mode": "1\u00d7 GPU (5,000 cached experts)",
        "before_gib": 6.33,
        "after_gib": 4.63,
        "saved_pct": 26.8
      },
      {
        "mode": "2\u00d7 GPU Split (expert cache)",
        "before_gib": 12.96,
        "after_gib": 9.52,
        "saved_pct": 26.5
      }
    ],
    "footprint_32gb_pc": [
      {
        "label": "Basalt PAIR1 3.000bpw-16GB",
        "ple_gib": 10.73,
        "non_ple_gib": 15.82,
        "total_disk_gib": 26.55,
        "ple_format": "IQ4_NL",
        "fits_32gb_pc": true
      },
      {
        "label": "Reference exact-PLE 2.75bpw",
        "ple_gib": 38.15,
        "non_ple_gib": 12.79,
        "total_disk_gib": 50.94,
        "ple_format": "Uncompressed BF16/exact",
        "fits_32gb_pc": false
      }
    ],
    "nvfp4_vs_4bpw": {
      "pair1_4bpw_kld": 0.0628,
      "nvfp4_kld": 0.0721,
      "pair1_4bpw_top1": 94.03,
      "nvfp4_top1": 93.71,
      "pair1_experts_gib": 15.15,
      "nvfp4_experts_gib": 16.88
    }
  },
  "moe_deepseek": {
    "model": "DeepSeek-V4.1-Flash (763B MoE, 384 routed experts)",
    "sub2_vs_exl3": [
      {
        "arm": "PAIR1 1.550-Core (109.4 GiB)",
        "kld": 0.0923,
        "highlight": true
      },
      {
        "arm": "EXL3 1.55bpw Hybrid (109.4 GiB)",
        "kld": 0.1789,
        "highlight": false
      }
    ],
    "sub2_improvement": "1.94x lower KLD (-48.4% overall; 2.96x better on chat) at identical byte size",
    "active_ram_vs_gguf_1017": [
      {
        "pack": "PAIR1 2.14 bpw (0% spill)",
        "active_gib": 145.6,
        "kld100": 0.1511,
        "struct_toks": 111.2,
        "highlight": true
      },
      {
        "pack": "UD-Q2_K_XL (~3.00 bpw, 18 GiB spill)",
        "active_gib": 193.0,
        "kld100": 0.1496,
        "struct_toks": 83.2,
        "highlight": false
      },
      {
        "pack": "UD-IQ3_S (3.40 bpw, heavy spill)",
        "active_gib": 215.0,
        "kld100": 0.0939,
        "struct_toks": null,
        "highlight": false
      }
    ],
    "tiers_1214": [
      {
        "tier": "1.750 bpw",
        "active_gib": 122.1,
        "wiki_kld": 0.1875,
        "multi_domain_kld": 0.0765,
        "multi_domain_top1": 93.1
      },
      {
        "tier": "2.250 bpw",
        "active_gib": 154.0,
        "wiki_kld": 0.0912,
        "multi_domain_kld": 0.0356,
        "multi_domain_top1": 95.35
      }
    ],
    "engram_ram_gib": 0.0,
    "engram_disk_gib": 150.2
  },
  "community_reports": [
    {
      "user": "@anttip",
      "hardware": "1x RTX 4090 24 GB",
      "model": "DeepSeek-V4.1-Flash-1214 1.75bpw",
      "result": "105.5 tok/s generation on a single 24 GB GPU"
    },
    {
      "user": "@xiangui",
      "hardware": "16 GB VRAM + 64 GB RAM (kv int8 + vision)",
      "model": "Muse-Glimmer-1.5-30B 3.00bpw",
      "result": "150-200 tok/s @ 64K and 95-100 tok/s @ 128K (--spec 16)"
    },
    {
      "user": "@timemasterx",
      "hardware": "RTX PRO 6000 96 GB + RTX PRO 4000 16 GB (peer)",
      "model": "DeepSeek-V4.1-Flash-1214 1.75bpw",
      "result": "44.5 tok/s (1 stream) / 58.1 tok/s (4 concurrent streams), 99.2% VRAM hit, 26.4 GiB host RAM"
    },
    {
      "user": "@elmarzocco",
      "hardware": "RTX 5090 + RTX 3090 + 128 GB RAM",
      "model": "ERNIE-5.5 Experimental STQ 2.5bpw",
      "result": "90 tok/s vs. 70 tok/s MXFP4 (+28.6% faster, 30% smaller experts)"
    },
    {
      "user": "@losm92",
      "hardware": "RTX 4080 16 GB + 32 GB RAM (headless)",
      "model": "Muse-Glimmer-1.5-30B 3.00bpw",
      "result": "Daily driver @ 400K nvfp4 KV + vision + DFlash-2 all-in on 16 GB"
    }
  ],
  "available_packs": [
    {
      "model": "Qwen4-35B-A3B (MoE, 256 experts)",
      "license": "Apache-2.0",
      "segment": "Consumer PC (6\u201316 GB GPU, consumer RAM) \u2192 24 GB Prosumer",
      "variants": "2.000bpw-6GB-8GB \u00b7 2.500bpw-8GB \u00b7 2.750bpw-12GB \u00b7 3.000bpw-16GB \u00b7 4.000bpw-24GB (10.73 GiB IQ4_NL PLE)",
      "engines": "Basalt",
      "status": "Available",
      "url": "https://huggingface.co/florian862-art/Qwen4-35B-A3B-STQ-Basalt"
    },
    {
      "model": "Muse-Glimmer-1.5-30B (Dense)",
      "license": "Apache-2.0 (+ Usage Policy)",
      "segment": "Consumer PC (12\u201316 GB GPU) \u2192 24 GB+ Dev / Workstation",
      "variants": "2.00bpw-Attn2.50 \u00b7 2.50bpw-Attn3.00 \u00b7 3.00bpw-Attn3.50 \u00b7 3.50bpw-Attn4.00",
      "engines": "Basalt",
      "status": "Available",
      "url": "https://huggingface.co/florian862-art/Muse-Glimmer-1.5-30B-STQ-Basalt"
    },
    {
      "model": "Hy4.1-flash (MoE, Vision + DFly2.1)",
      "license": "Tencent Hy v1.0",
      "segment": "Workstation / Team Server (64\u201396 GB RAM or 96 GB GPU)",
      "variants": "3.000bpw \u00b7 3.500bpw \u00b7 4.000bpw (60.9\u201378.2 GiB active + 0 GiB RAM NVMe Engram)",
      "engines": "Basalt (main)",
      "status": "Available",
      "url": "https://huggingface.co/florian862-art/Hy4.1-flash-STQ-Basalt"
    },
    {
      "model": "DeepSeek-V4.1-Flash-1214 \u00b7 DGX Spark",
      "license": "MIT",
      "segment": "Compact AI Dev Appliance (DGX Spark 128 GB UMA & 96\u2013128 GB RAM PCs)",
      "variants": "1.550bpw Core (109.4 GiB active, English & Coding specialty)",
      "engines": "Basalt (main)",
      "status": "Available",
      "url": "https://huggingface.co/florian862-art/DGX-Spark-DeepSeek-V4.1-1214-STQ-Exp"
    },
    {
      "model": "DeepSeek-V4.1-Flash-1214 (763B MoE)",
      "license": "MIT",
      "segment": "SOHO & Small/Medium Team AI Servers (e.g. RTX PRO / Multi-GPU)",
      "variants": "1.750bpw-v2 \u00b7 2.250bpw \u00b7 2.750bpw \u00b7 3.250bpw (0 GiB RAM Direct-I/O Engram)",
      "engines": "Basalt",
      "status": "Available",
      "url": "https://huggingface.co/florian862-art/DeepSeek-V4.1-Flash-1214-STQ-Basalt"
    },
    {
      "model": "Hy4-flash (MoE)",
      "license": "Tencent Hy v1.0",
      "segment": "Workstation / Team Server",
      "variants": "4.000bpw-v2",
      "engines": "Basalt (main)",
      "status": "Available",
      "url": "https://huggingface.co/florian862-art/Hy4-flash-STQ-Basalt"
    },
    {
      "model": "ERNIE-5.5-Flash-Preview (MoE)",
      "license": "Apache-2.0",
      "segment": "Workstation / Team Server (128\u2013192 GB RAM + \u226516 GB GPU)",
      "variants": "2.750bpw-v2 (108.5 GiB active, DSpark)",
      "engines": "Basalt (main)",
      "status": "Available",
      "url": "https://huggingface.co/florian862-art/ERNIE-5.5-Flash-Preview-STQ-Basalt"
    }
  ],
  "os_context_matrix": [
    {
      "pack": "3.50bpw-Attn4.00",
      "spec": "--spec 16",
      "weights_gib": 13.67,
      "gpu": "24 GB+",
      "linux_headless": "up to ~1M",
      "linux_desktop": "up to ~960K",
      "windows_wddm": "up to ~768K"
    },
    {
      "pack": "3.50bpw-Attn4.00",
      "spec": "--spec 0",
      "weights_gib": 11.93,
      "gpu": "16 GB",
      "linux_headless": "~320K",
      "linux_desktop": "~256K",
      "windows_wddm": "~64K-128K"
    },
    {
      "pack": "3.00bpw-Attn3.50",
      "spec": "--spec 0",
      "weights_gib": 10.47,
      "gpu": "16 GB",
      "linux_headless": "~512K",
      "linux_desktop": "~448K",
      "windows_wddm": "~256K-320K"
    },
    {
      "pack": "3.00bpw-Attn3.50",
      "spec": "--spec 16",
      "weights_gib": 12.21,
      "gpu": "16 GB",
      "linux_headless": "~256K",
      "linux_desktop": "~160K-192K",
      "windows_wddm": "~16K-32K (no vision)"
    },
    {
      "pack": "2.50bpw-Attn3.00",
      "spec": "--spec 16",
      "weights_gib": 10.74,
      "gpu": "16 GB",
      "linux_headless": "~480K",
      "linux_desktop": "~384K",
      "windows_wddm": "~192K-256K"
    },
    {
      "pack": "2.50bpw-Attn3.00",
      "spec": "--spec 0",
      "weights_gib": 9.0,
      "gpu": "12 GB",
      "linux_headless": "~256K",
      "linux_desktop": "~160K-192K",
      "windows_wddm": "~64K"
    },
    {
      "pack": "2.00bpw-Attn2.50",
      "spec": "--spec 16",
      "weights_gib": 9.28,
      "gpu": "12 GB",
      "linux_headless": "~128K",
      "linux_desktop": "~32K-64K",
      "windows_wddm": "Use --spec 0 (128K+)"
    }
  ],
  "quantmark_submissions": {
    "leaderboard_url": "https://kindlingai.github.io/quantmark/",
    "pr_url": "https://github.com/kindlingai/quantmark/pull/46",
    "pr_label": "Merged PR #46",
    "snapshot_date": "2026-12-28",
    "total_board_arms": 467,
    "status": "Live on Official QuantMark Leaderboard (467 arms)",
    "note": "All 7 live HuggingFace STQ packs are merged and published on the official QuantMark leaderboard (format: stq, FP16 KV cache, pinned live HF commits). Muse-Glimmer-1.5-30B uses exact full-vocabulary FP64 KL (full_standard, 210 prompts / 228,112 tokens); DeepSeek-V4.1 and Qwen4 use QuantMark's fast_core (topk_api_k20, 98.2\u201398.8% top-20 mass coverage) protocol.",
    "methodology_note": "Transparency note: Peer rankings reflect the live QuantMark board snapshot on 2026-12-28 (467 arms total). On Muse-Glimmer-1.5-30B, STQ and all peers use identical exact_full_vocab scoring; on DeepSeek-V4.1 and Qwen4, STQ uses QuantMark's fast_core (topk_lower_bound, K=20 API) protocol while most listed peers use exact_full_vocab. On Muse-Glimmer, bundled DFlash-2 (+1.74 GiB) is included in STQ's GPU VRAM per QuantMark convention (Vision 1.61 GiB excluded).",
    "segment_ranks": [
      {
        "model": "DeepSeek-V4.1-Flash-1214",
        "subtitle": "763B MoE \u00b7 52 Live Board Arms",
        "accent": "ember",
        "badges": [
          "#1 / 27 (\u2264 175 GiB)",
          "#1 / 11 (\u2264 125 GiB)"
        ],
        "headline": "0.04844 KL \u00b7 95.3% Fid",
        "pack_line": "STQ 2.250bpw (152.6 GiB VRAM) & 1.750bpw-v2 (120.9 GiB VRAM)",
        "summary": "Leads both \u2264 175 GiB and \u2264 125 GiB segments \u2014 beating EXLR8 2.55bpw, FITQ2 2.60bpw, and EXL3 2.53bpw, with >2\u00d7 lower KL than published \u2264 125 GiB peers.",
        "advantage": "Practical edge: 16\u201319 GiB less VRAM & 23\u201349 GiB smaller disk than #2\u2013#5 peers, plus 0 GiB host-RAM Direct-I/O Engram \u2014 leaving real KV headroom on 192 GB / 2\u00d796 GB servers."
      },
      {
        "model": "Qwen4-35B-A3B",
        "subtitle": "MoE \u00b7 163 Live Board Arms",
        "accent": "cyan",
        "badges": [
          "#1 / 52 (\u2264 14.5 GiB)",
          "26.6 GiB Disk (32 GB PC)"
        ],
        "headline": "0.05961 KL \u00b7 94.2% Fid",
        "pack_line": "STQ 3.000bpw-16GB (14.15 GiB VRAM \u00b7 26.55 GiB Disk)",
        "summary": "Ranks #1 among all 52 published \u2264 14.5 GiB arms \u2014 22\u201330% lower KL than #2 EXLR8 v2 (0.07683), #3 FITQ2 (0.08095), #4 UTQ (0.08292), and #5 EXL3-KFC (0.08516).",
        "advantage": "Practical edge: 7\u20138 GiB smaller total disk than EXLR8/FITQ2/EXL3 peers via 10.73 GiB IQ4_NL PLE \u2014 fits standard 32 GB RAM PCs cleanly with zero SSD thrashing + native Blackwell MXFP8 prefill."
      },
      {
        "model": "Muse-Glimmer-1.5-30B",
        "subtitle": "30B Dense \u00b7 55 Live Arms (Exact Full-Vocab)",
        "accent": "green",
        "badges": [
          "#2 / 26 (\u2264 14 GiB +DF2)",
          "#1 (\u2264 12 GiB text)"
        ],
        "headline": "0.01780 KL \u00b7 98.2% Fid",
        "pack_line": "STQ 3.50bpw (11.93 GiB text + 1.74 GiB DFlash-2 = 13.67 GiB)",
        "summary": "Just 0.003 KL behind #1 FITQ 1.0 3.80bpw (0.01483 @ 13.33 GiB text-only, no drafter) \u2014 while beating Unsloth UD-Q3_K_XL (0.02013), EXLR8 k3 (0.03642), and Meta Official QAT INT4 (0.04087).",
        "advantage": "Practical edge: 1.40 GiB smaller text weights than #1 FITQ (2.25\u00d7 lower KL vs. FITQ at matched ~11.8 GiB text: 0.01780 vs. 0.04013), bundled DFlash-2 speed (up to 572 t/s), and +1.40 GiB extra KV room at --spec 0."
      }
    ],
    "peer_charts": [
      {
        "id": "ds41_175",
        "title": "DeepSeek-V4.1-Flash \u00b7 \u2264 175 GiB VRAM",
        "subtitle": "Live QuantMark top peers across formats (27 arms \u00b7 lower KL is better)",
        "max_kl": 0.105,
        "arms": [
          {
            "rank": "#1",
            "name": "STQ 2.250bpw (Skalith)",
            "format": "stq",
            "vram_gib": 152.57,
            "kl": 0.04844,
            "fid": 95.27,
            "style": "ember",
            "note": "fast_core K=20 \u00b7 16\u201319 GiB less VRAM & 0 GiB RAM Direct-I/O Engram (311.1 GiB disk)"
          },
          {
            "rank": "#2",
            "name": "EXLR8 2.55bpw",
            "format": "exlr8",
            "vram_gib": 169.84,
            "kl": 0.05017,
            "fid": 95.11,
            "style": "muted",
            "note": "358.8 GiB total disk (+17.3 GiB VRAM vs. STQ)"
          },
          {
            "rank": "#4",
            "name": "FITQ2 2.60bpw (Morrowmake)",
            "format": "fitq2",
            "vram_gib": 168.56,
            "kl": 0.05213,
            "fid": 94.92,
            "style": "muted",
            "note": "334.2 GiB total disk (+16.0 GiB VRAM vs. STQ)"
          },
          {
            "rank": "#5",
            "name": "EXL3 2.53bpw (Mia-AiLab)",
            "format": "exl3",
            "vram_gib": 171.28,
            "kl": 0.06545,
            "fid": 93.66,
            "style": "muted",
            "note": "360.1 GiB total disk (+18.7 GiB VRAM vs. STQ)"
          },
          {
            "rank": "#8",
            "name": "GGUF Project Maya-M",
            "format": "gguf",
            "vram_gib": 160.15,
            "kl": 0.09171,
            "fid": 91.24,
            "style": "muted",
            "note": "310.4 GiB total disk"
          },
          {
            "rank": "#9",
            "name": "GGUF Unsloth UD-IQ2_XXS",
            "format": "gguf",
            "vram_gib": 153.71,
            "kl": 0.09659,
            "fid": 90.79,
            "style": "muted",
            "note": "279.8 GiB total disk"
          }
        ]
      },
      {
        "id": "ds41_125",
        "title": "DeepSeek-V4.1-Flash \u00b7 \u2264 125 GiB VRAM",
        "subtitle": "Sub-2-bit segment across formats (11 arms \u00b7 lower KL is better)",
        "max_kl": 0.25,
        "arms": [
          {
            "rank": "#1",
            "name": "STQ 1.750bpw-v2 (Skalith)",
            "format": "stq",
            "vram_gib": 120.93,
            "kl": 0.08592,
            "fid": 91.77,
            "style": "ember",
            "note": "fast_core K=20 \u00b7 >2\u00d7 lower KL than #2\u2013#4; even edges out EXLR8 k2 (0.08617 @ 135.3 GiB)"
          },
          {
            "rank": "#2",
            "name": "HTR-W1.1 1.65bpw",
            "format": "htr",
            "vram_gib": 110.91,
            "kl": 0.18558,
            "fid": 83.06,
            "style": "muted",
            "note": ""
          },
          {
            "rank": "#3",
            "name": "GGUF Unsloth UD-IQ1_S",
            "format": "gguf",
            "vram_gib": 113.73,
            "kl": 0.20152,
            "fid": 81.75,
            "style": "muted",
            "note": ""
          },
          {
            "rank": "#4",
            "name": "EXL3 SAGE REXL3 1.55bpw",
            "format": "exl3",
            "vram_gib": 109.42,
            "kl": 0.20235,
            "fid": 81.68,
            "style": "muted",
            "note": ""
          },
          {
            "rank": "#6",
            "name": "GGUF GSQ-RCO IQ1_M",
            "format": "gguf",
            "vram_gib": 112.52,
            "kl": 0.23429,
            "fid": 79.11,
            "style": "muted",
            "note": ""
          }
        ]
      },
      {
        "id": "qwen4_145",
        "title": "Qwen4-35B-A3B \u00b7 \u2264 14.5 GiB VRAM",
        "subtitle": "16 GB consumer segment across formats (52 arms \u00b7 lower KL is better)",
        "max_kl": 0.11,
        "arms": [
          {
            "rank": "#1",
            "name": "STQ 3.000bpw-16GB (Skalith)",
            "format": "stq",
            "vram_gib": 14.15,
            "kl": 0.05961,
            "fid": 94.21,
            "style": "ember",
            "note": "fast_core K=20 \u00b7 26.6 GiB total disk (10.73 GiB IQ4_NL PLE \u2014 fits 32 GB RAM PCs)"
          },
          {
            "rank": "#2",
            "name": "EXLR8 v2 3.00bpw K4D",
            "format": "exlr8-v2",
            "vram_gib": 14.39,
            "kl": 0.07683,
            "fid": 92.6,
            "style": "muted",
            "note": "33.8 GiB total disk (+7.2 GiB heavier on 32 GB PCs)"
          },
          {
            "rank": "#3",
            "name": "FITQ2 K3-cal-v5",
            "format": "fitq2",
            "vram_gib": 14.39,
            "kl": 0.08095,
            "fid": 92.22,
            "style": "muted",
            "note": "34.7 GiB total disk (+8.1 GiB heavier on 32 GB PCs)"
          },
          {
            "rank": "#4",
            "name": "UTQ 3.0bpw-16G",
            "format": "utq",
            "vram_gib": 14.03,
            "kl": 0.08292,
            "fid": 92.04,
            "style": "muted",
            "note": "25.4 GiB total disk"
          },
          {
            "rank": "#5",
            "name": "EXL3-KFC 3.00bpw",
            "format": "exl3",
            "vram_gib": 13.66,
            "kl": 0.08516,
            "fid": 91.84,
            "style": "muted",
            "note": "34.1 GiB total disk (+7.6 GiB heavier on 32 GB PCs)"
          },
          {
            "rank": "#12",
            "name": "GGUF DMix-IQ2_M",
            "format": "gguf",
            "vram_gib": 14.25,
            "kl": 0.10032,
            "fid": 90.46,
            "style": "muted",
            "note": "25.0 GiB total disk"
          }
        ]
      },
      {
        "id": "mg_140",
        "title": "Muse-Glimmer-1.5-30B \u00b7 \u2264 14 GiB VRAM",
        "subtitle": "Exact full-vocab FP64 across all formats (26 arms \u00b7 lower KL is better)",
        "max_kl": 0.045,
        "arms": [
          {
            "rank": "#1",
            "name": "FITQ 1.0 3.80bpw (bobmaster)",
            "format": "fitq",
            "vram_gib": 13.33,
            "kl": 0.01483,
            "fid": 98.53,
            "style": "muted",
            "note": "13.33 GiB text-only (no speculative drafter)"
          },
          {
            "rank": "#2",
            "name": "STQ 3.50bpw + DF2 (Skalith)",
            "format": "stq",
            "vram_gib": 13.67,
            "kl": 0.0178,
            "fid": 98.24,
            "style": "ember",
            "note": "Only 11.93 GiB text (\u22121.40 GiB vs. #1) + 1.74 GiB bundled DFlash-2 (up to 572 t/s)"
          },
          {
            "rank": "#3",
            "name": "GGUF Unsloth UD-Q3_K_XL",
            "format": "gguf",
            "vram_gib": 13.13,
            "kl": 0.02013,
            "fid": 98.01,
            "style": "muted",
            "note": "13.13 GiB text-only (no drafter)"
          },
          {
            "rank": "#7",
            "name": "STQ 3.00bpw + DF2 (Skalith)",
            "format": "stq",
            "vram_gib": 12.21,
            "kl": 0.03138,
            "fid": 96.91,
            "style": "cyan",
            "note": "Only 10.47 GiB text + 1.74 GiB bundled DFlash-2 (all-in 16 GB Windows tier)"
          },
          {
            "rank": "#8",
            "name": "EXLR8 k3",
            "format": "exlr8",
            "vram_gib": 13.81,
            "kl": 0.03642,
            "fid": 96.42,
            "style": "muted",
            "note": "13.81 GiB text-only"
          },
          {
            "rank": "#11",
            "name": "FITQ 1.0 t3 (matched text)",
            "format": "fitq",
            "vram_gib": 11.8,
            "kl": 0.04013,
            "fid": 96.07,
            "style": "muted",
            "note": "Apples-to-apples text VRAM vs. STQ 3.50 (11.93 GiB): STQ achieves 2.25\u00d7 lower KL"
          },
          {
            "rank": "#12",
            "name": "Meta Official (QAT INT4)",
            "format": "int4",
            "vram_gib": 13.38,
            "kl": 0.04087,
            "fid": 96.0,
            "style": "muted",
            "note": "Official QAT 4-bit reference (STQ 3.50 achieves 2.30\u00d7 lower KL)"
          }
        ]
      }
    ],
    "dense_full_standard": [
      {
        "pack": "Muse-Glimmer 3.50bpw (Attn 4.00, DF2)",
        "rank_badge": "#2 / 26 (\u2264 14 GiB +DF2)",
        "macro_kl": 0.0178,
        "fidelity_pct": 98.24,
        "top1_pct": 94.57,
        "text_gib": 11.93,
        "vram_df2_gib": 13.67,
        "disk_gib": 15.32,
        "digest": "f88800f4aa55"
      },
      {
        "pack": "Muse-Glimmer 3.00bpw (Attn 3.50, DF2)",
        "rank_badge": "#7 / 26 (\u2264 14 GiB +DF2)",
        "macro_kl": 0.03138,
        "fidelity_pct": 96.91,
        "top1_pct": 92.9,
        "text_gib": 10.47,
        "vram_df2_gib": 12.21,
        "disk_gib": 13.86,
        "digest": "ebb65b1c8ca6"
      },
      {
        "pack": "Muse-Glimmer 2.50bpw (Attn 3.00, DF2)",
        "rank_badge": "12 GB Consumer Tier",
        "macro_kl": 0.0612,
        "fidelity_pct": 94.06,
        "top1_pct": 90.24,
        "text_gib": 9.0,
        "vram_df2_gib": 10.75,
        "disk_gib": 12.39,
        "digest": "9746cf125e60"
      },
      {
        "pack": "Muse-Glimmer 2.00bpw (Attn 2.50, DF2)",
        "rank_badge": "12 GB +DF2 Entry Tier",
        "macro_kl": 0.12673,
        "fidelity_pct": 88.1,
        "top1_pct": 86.12,
        "text_gib": 7.54,
        "vram_df2_gib": 9.28,
        "disk_gib": 10.93,
        "digest": "f636b9eb115b"
      }
    ],
    "moe_fast_core": [
      {
        "family": "DeepSeek-V4.1-Flash-1214",
        "pack": "STQ 2.250bpw (Q6_K Engram)",
        "rank_badge": "#1 / 27 (\u2264 175 GiB)",
        "macro_kl": 0.04844,
        "fidelity_pct": 95.27,
        "top1_pct": 89.48,
        "vram_gib": 152.57,
        "offload_gib": 150.21,
        "disk_gib": 311.12,
        "highlight": "Beats EXLR8 2.55bpw (0.05017 @ 169.8 GiB) & FITQ2 2.60bpw (0.05213 @ 168.6 GiB)",
        "digest": "7bf25eb75c5c"
      },
      {
        "family": "DeepSeek-V4.1-Flash-1214",
        "pack": "STQ 1.750bpw-v2 (Q6_K Engram)",
        "rank_badge": "#1 / 11 (\u2264 125 GiB)",
        "macro_kl": 0.08592,
        "fidelity_pct": 91.77,
        "top1_pct": 85.99,
        "vram_gib": 120.93,
        "offload_gib": 150.21,
        "disk_gib": 279.48,
        "highlight": ">2\u00d7 lower KL vs. #2 HTR 1.65bpw (0.18558) & #3 Unsloth UD-IQ1_S (0.20152)",
        "digest": "6631f44fea5c"
      },
      {
        "family": "Qwen4-35B-A3B",
        "pack": "STQ 3.000bpw (16GB)",
        "rank_badge": "#1 / 52 (\u2264 14.5 GiB)",
        "macro_kl": 0.05961,
        "fidelity_pct": 94.21,
        "top1_pct": 88.96,
        "vram_gib": 14.15,
        "offload_gib": 10.73,
        "disk_gib": 26.55,
        "highlight": "Leads EXLR8 v2 (0.07683), FITQ2 (0.08095), UTQ (0.08292) & EXL3-KFC (0.08516)",
        "digest": "e293c1bd88c0"
      }
    ]
  }
};
