// Auto-generated from site/data/benchmarks.json by scripts/render_charts.py (enables file:// offline preview)
window.__SKALITH_BENCHMARKS__ = {
  "schema_version": "1.0",
  "updated": "2027-01-01",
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
      "detail": "Muse-Glimmer 30B runs cleanly on 12 GB GPUs (2.5bpw) and delivers flagship quality on 16 GB (3.0\u20133.5bpw, up to 572 t/s with DFlash-2 & opt-in STQDrafter)."
    },
    {
      "id": "qwen4_consumer",
      "value": "0.0774 KL \u00b7 16 GB",
      "label": "Qwen4-35B v4 on 32 GB PCs",
      "detail": "STQ v4 scales from 6\u20138 GB GPUs to 16 GB (0.0774 KL / 92.6% Fid @ 25.2 GiB active via 10.73 GiB IQ4_NL PLE) and 24 GB (0.0501 KL / 95.1% Fid)."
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
        "label": "Basalt PAIR1 v4 3.200bpw-16GB",
        "ple_gib": 10.73,
        "non_ple_gib": 16.15,
        "total_disk_gib": 26.88,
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
      "variants": "v4: 2.000bpw-6GB-8GB \u00b7 2.500bpw-8GB \u00b7 3.000bpw-16GB \u00b7 3.200bpw-16GB \u00b7 4.000bpw-24GB (10.73 GiB IQ4_NL PLE + native LoRA)",
      "engines": "Basalt (main)",
      "status": "Available",
      "url": "https://huggingface.co/florian862-art/Qwen4-35B-A3B-STQ-Basalt"
    },
    {
      "model": "Muse-Glimmer-1.5-30B (Dense)",
      "license": "Apache-2.0 (+ Usage Policy)",
      "segment": "Consumer PC (12\u201316 GB GPU) \u2192 24 GB+ Dev / Workstation",
      "variants": "2.00bpw-Attn2.50 \u00b7 2.50bpw-Attn3.00 \u00b7 3.00bpw-Attn3.50 \u00b7 3.50bpw-Attn4.00 (+ opt-in *-STQDrafter.basalt compact drafter)",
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
    "leaderboard_url": "https://kindlingai.github.io/quantmark/#model=ds41&scope=all&layout=flat&rank=kl&comm_frontier=1&makers=florian862-art,EXLR8,vcruz305",
    "pr_url": "https://github.com/kindlingai/quantmark/pull/154",
    "pr_label": "Merged PR #46, #54, #60, #154 + STQAdapter #153/#157",
    "snapshot_date": "2027-01-01",
    "total_board_arms": 784,
    "status": "Live on QuantMark (100% Exact Full-Vocab \u00b7 784 arms)",
    "note": "All 14 live HuggingFace STQ packs (6\u00d7 Qwen4 incl. 5\u00d7 v4, 4\u00d7 DeepSeek-V4.1, 4\u00d7 Muse-Glimmer) are merged and published on QuantMark (format: stq, FP16 KV cache, pinned live HF commits) using 100% exact full-vocabulary FP64 KL (full_standard v1.1, 210 prompts / 208k\u2013228k scored tokens per pack). All 14 arms currently sit in QuantMark's Community tier (sorted below Verified rows regardless of KL \u2014 compare Macro KL / Fidelity directly or view the Pareto frontier with Community enabled); our clean-room Apache-2.0 STQAdapter (#153 & #157) was merged upstream on 2027-01-01 to enable Verified (444-row vault) promotion.",
    "philosophy_note": "Built for real hardware, not leaderboard gaming: We size our packs around practical GPU/RAM tiers, real OS headroom, and daily-driver usability \u2014 we do not build \"benchmark quants\" tuned to chase specific QuantMark buckets. When a real hardware tier lines up cleanly (such as 1\u00d7 and 2\u00d7 DGX Spark), our production packs still achieve the top exact scores in those brackets.",
    "methodology_note": "Apples-to-apples transparency & visibility note: Every STQ value and every peer value below comes from QuantMark's identical exact_full_vocab FP64 protocol (live board snapshot 2027-01-01, 784 total arms). All 14 STQ runs are measured through the live native jesdga95/basalt engine on the 210-prompt public split and currently appear in QuantMark's Community tier (is_primary_ranked: false \u2014 sorted below Verified rows in tables/By Hardware views; enable \"Include Community in frontier\" on QuantMark's Pareto chart to display them on the frontier). Our Apache-2.0 STQAdapter (#153 & #157) is now merged upstream to enable independent Verified (444-row vault) scoring. Hardware-bracket QM Scores (256 GB 2\u00d7 Spark: 220.90 GiB usable; 128 GB 1\u00d7 Spark: 110.45 GiB usable, \u2265128K BF16 KV context) match QuantMark's live formula 1:1. On Muse-Glimmer-1.5-30B, bundled DFlash-2 (+1.74 GiB) is included in STQ's GPU VRAM per QuantMark convention (Vision 1.61 GiB excluded).",
    "segment_ranks": [
      {
        "model": "DeepSeek-V4.1-Flash-1214",
        "subtitle": "763B MoE \u00b7 Exact Full-Vocab (210 Prompts \u00b7 Community Tier)",
        "accent": "ember",
        "board_url": "https://kindlingai.github.io/quantmark/#model=ds41&scope=all&layout=flat&rank=kl&comm_frontier=1&makers=florian862-art,EXLR8,vcruz305",
        "filter_hint": "(Pre-filtered flat KL view + Community frontier enabled; Community rows sort below Verified \u2014 compare Macro KL directly)",
        "badges": [
          "Top Exact Score \u00b7 256 GB (2\u00d7 Spark)",
          "Top Exact Score \u00b7 128 GB (1\u00d7 Spark)"
        ],
        "headline": "0.03011 KL \u00b7 97.0% Fid",
        "pack_line": "STQ 3.250bpw (215.9 GiB \u00b7 QM 85.2) \u00b7 1.550bpw Spark (108.3 GiB \u00b7 QM 13.4) \u00b7 2.250bpw \u00b7 1.750bpw-v2",
        "summary": "Posts the highest exact QM Score in QuantMark's 256 GB (2\u00d7 Spark) bracket (3.250bpw: QM 85.2 vs. Verified #1 EXLR8 k3 QM 82.8, 99.2% agentic / 99.1% reasoning / 97.3% code, 1.0M ctx) and in 128 GB (1\u00d7 Spark) (1.550bpw: QM 13.4 vs. Verified #1 SAGE REXL3 QM 8.4, 730K ctx, 94.9% reasoning) \u2014 plus lowest published exact KL \u2264 165 GiB (2.250bpw) & \u2264 135 GiB (1.750bpw-v2). Currently listed in QuantMark's Community tier pending vault verification via merged STQAdapter (#157).",
        "advantage": "Practical edge: All 4 tiers stream Q6_K Engram at 0 GiB host RAM via Direct-I/O, deliver 1.0M ctx on 2\u00d7 Spark and 730K ctx on 1\u00d7 Spark (>2\u00d7 Verified #1's 336K), and beat heavier GGUFs with 16\u201328 GiB less VRAM."
      },
      {
        "model": "Muse-Glimmer-1.5-30B",
        "subtitle": "30B Dense \u00b7 Exact Full-Vocab (210 Prompts \u00b7 Community Tier)",
        "accent": "green",
        "board_url": "https://kindlingai.github.io/quantmark/#model=muse-glimmer-30b&scope=all&layout=flat&rank=kl&comm_frontier=1&makers=florian862-art,bobmaster,netprojects,Unsloth,EXLR8,Meta",
        "filter_hint": "(Pre-filtered flat KL view + Community frontier enabled; Community rows sort below Verified \u2014 compare Macro KL directly)",
        "badges": [
          "Lowest Exact KL \u2264 12 GiB Text",
          "98.2% Fid + Bundled DF2"
        ],
        "headline": "0.01780 KL \u00b7 98.2% Fid",
        "pack_line": "STQ 3.50bpw (11.93 GiB text + 1.74 GiB DFlash-2 = 13.67 GiB \u00b7 opt-in STQDrafter available)",
        "summary": "Lowest published exact KL among all \u2264 12 GiB text-weight builds \u2014 beating netprojects LayerFit-TCQ-MLX-3.5bit (0.02440 @ 11.69 GiB), Unsloth UD-Q3_K_XL (0.02013 @ 13.13 GiB), EXLR8 k3 (0.03642), and Meta Official QAT INT4 (0.04087). In \u2264 14 GiB total VRAM, only text-only LayerFit-TCQ-MLX-4bit (0.01272, Apple Silicon MLX) and FITQ 1.0 3.80bpw (0.01483 @ 13.33 GiB, no drafter) score lower.",
        "advantage": "Practical edge: 1.40\u20131.53 GiB smaller text weights than 13.3\u201313.5 GiB text-only peers (2.25\u00d7 lower KL vs. FITQ at matched ~11.9 GiB text: 0.01780 vs. 0.04013), bundled DFlash-2 speed (up to 572 t/s) + new opt-in *-STQDrafter.basalt compact drafter on Basalt main."
      },
      {
        "model": "Qwen4-35B-A3B",
        "subtitle": "MoE \u00b7 5\u00d7 v4 Live \u00b7 Exact Full-Vocab (210 Prompts \u00b7 Community Tier)",
        "accent": "cyan",
        "board_url": "https://kindlingai.github.io/quantmark/#model=qwen4&scope=all&layout=flat&rank=kl&comm_frontier=1&makers=florian862-art,wrldsuksgo2mars,BobClawblaw,EXLR8,swbiggart,spiritbuun",
        "filter_hint": "(Pre-filtered flat KL view + Community frontier enabled; Community rows sort below Verified \u2014 compare Macro KL directly)",
        "badges": [
          "Lowest 32 GB PC KL \u2264 14.5 GiB",
          "0.07743 KL \u00b7 92.6% Fid"
        ],
        "headline": "0.07743 KL \u00b7 92.6% Fid",
        "pack_line": "STQ v4 3.200bpw (14.47 GiB VRAM \u00b7 25.20 GiB active) \u00b7 v4 4.000bpw (0.05011 KL \u00b7 95.1% Fid)",
        "summary": "STQ v4 3.200bpw-16GB outperforms FITQ 2.0 K3-cal-v5 (0.08095), UTQ 3.0bpw-16G (0.08292), EXL3-KFC 3.00bpw (0.08516), and every published \u2264 15.5 GiB GGUF \u2014 trailing only FP8-PLE EXLR8 v2 (0.07683) by 0.00060 KL while using 8.6 GiB less host RAM. At 24 GB, STQ v4 4.000bpw reaches 0.05011 KL (95.11% Fid), beating ggml-org Q4_K_M (0.05089 @ 19.88 GiB). Currently listed in QuantMark's Community tier pending vault verification via merged STQAdapter (#153).",
        "advantage": "Practical edge: All 5 Qwen4 v4 tiers (6\u20138 GB to 24 GB) keep total active memory \u2264 28.6 GiB via 10.73 GiB IQ4_NL PLE (true 32 GB RAM PC fit, Vision + MTP included) \u2014 measured live in native basalt with Blackwell MXFP8 prefill and native runtime LoRA support."
      }
    ],
    "peer_charts": [
      {
        "id": "ds41_256",
        "title": "DeepSeek-V4.1-Flash \u00b7 256 GB (2\u00d7 Spark) Bracket",
        "subtitle": "Top exact score in 256 GB (2\u00d7 Spark) (\u2264 220.9 GiB usable \u00b7 STQ currently Community tier pending vault verification \u00b7 lower KL is better)",
        "max_kl": 0.055,
        "arms": [
          {
            "rank": "STQ (Comm.)",
            "name": "STQ 3.250bpw (Skalith)",
            "format": "stq",
            "vram_gib": 215.85,
            "kl": 0.03011,
            "fid": 97.03,
            "style": "ember",
            "note": "Top exact score (QM 85.2 \u00b7 Community tier, pending vault verification) \u00b7 1.0M ctx \u00b7 99.2% agentic / 99.1% reasoning"
          },
          {
            "rank": "Verified #1",
            "name": "EXLR8 (k3)",
            "format": "exlr8",
            "vram_gib": 198.57,
            "kl": 0.03488,
            "fid": 96.57,
            "style": "muted",
            "note": "QuantMark Verified #1 (QM 82.8) \u00b7 1.0M ctx \u00b7 387.4 GiB total footprint (+21.3 GiB vs. STQ 3.25)"
          },
          {
            "rank": "HTR (Comm.)",
            "name": "HTR-W1.1 3.125bpw",
            "format": "htr",
            "vram_gib": 204.56,
            "kl": 0.03598,
            "fid": 96.47,
            "style": "muted",
            "note": "QM 82.4 \u00b7 1.0M ctx (Community 70-row fast_core exact)"
          },
          {
            "rank": "Verified",
            "name": "EXLR8 2.93bpw",
            "format": "exlr8",
            "vram_gib": 193.84,
            "kl": 0.03757,
            "fid": 96.31,
            "style": "muted",
            "note": "382.7 GiB total footprint"
          },
          {
            "rank": "Verified",
            "name": "SAGE REXL3 2.84bpw (2\u00d7 Spark)",
            "format": "exl3",
            "vram_gib": 194.23,
            "kl": 0.04361,
            "fid": 95.73,
            "style": "muted",
            "note": "383.1 GiB total footprint"
          },
          {
            "rank": "Verified",
            "name": "Mia-AiLab EXL3 v3 (2.92bpw)",
            "format": "exl3",
            "vram_gib": 198.25,
            "kl": 0.0471,
            "fid": 95.4,
            "style": "muted",
            "note": "387.1 GiB total footprint"
          }
        ],
        "edge_title": "What STQ 3.250bpw Enables in 256 GB (2\u00d7 Spark)",
        "edge_bullets": [
          {
            "label": "Top exact score (QM 85.2 vs. Verified #1 82.8) + 1.0M context",
            "text": "Outscores Verified #1 EXLR8 k3 (QM 82.8) and HTR 3.125bpw (QM 82.4) with 99.2% agentic, 99.1% reasoning, and 97.3% coding fidelity (currently in Community tier pending STQAdapter vault verification)."
          },
          {
            "label": "21.3 GiB smaller total footprint & 0 GiB RAM Engram",
            "text": "366.1 GiB total active footprint vs. 387.4 GiB for EXLR8 k3 \u2014 streaming Q6_K Engram directly from NVMe via Direct-I/O."
          }
        ]
      },
      {
        "id": "ds41_128",
        "title": "DeepSeek-V4.1-Flash \u00b7 128 GB (1\u00d7 Spark) Bracket",
        "subtitle": "Top exact score in 128 GB (1\u00d7 Spark) (\u2264 110.45 GiB usable \u00b7 STQ currently Community tier pending vault verification \u00b7 lower KL is better)",
        "max_kl": 0.28,
        "arms": [
          {
            "rank": "STQ (Comm.)",
            "name": "STQ 1.550bpw (1\u00d7 Spark)",
            "format": "stq",
            "vram_gib": 108.27,
            "kl": 0.19021,
            "fid": 82.68,
            "style": "ember",
            "note": "Top exact score (QM 13.4 \u00b7 Community tier, pending vault verification) \u00b7 730K ctx (>2\u00d7 Verified #1) \u00b7 94.9% reasoning"
          },
          {
            "rank": "Verified #1",
            "name": "SAGE REXL3 1.55bpw (1\u00d7 Spark)",
            "format": "exl3",
            "vram_gib": 109.42,
            "kl": 0.20235,
            "fid": 81.68,
            "style": "muted",
            "note": "QuantMark Verified #1 (QM 8.4) \u00b7 336K ctx \u00b7 +1.15 GiB VRAM & +39.8 GiB total footprint vs. STQ"
          },
          {
            "rank": "HTR (Comm.)",
            "name": "HTR-W1.1 1.55bpw",
            "format": "htr",
            "vram_gib": 105.01,
            "kl": 0.20439,
            "fid": 81.51,
            "style": "muted",
            "note": "QM 7.6 (Community 70-row fast_core exact)"
          },
          {
            "rank": "Verified",
            "name": "Project Maya-XS",
            "format": "gguf",
            "vram_gib": 108.81,
            "kl": 0.2424,
            "fid": 78.47,
            "style": "muted",
            "note": "Below QuantMark 80% fidelity floor (QM 0.0)"
          },
          {
            "rank": "Verified",
            "name": "Mia-AiLab EXL3 One-DGX-Spark",
            "format": "exl3",
            "vram_gib": 108.49,
            "kl": 0.26068,
            "fid": 77.05,
            "style": "muted",
            "note": "Below QuantMark 80% fidelity floor (QM 0.0)"
          }
        ],
        "edge_title": "What STQ 1.550bpw Enables on 1\u00d7 DGX Spark (128 GB)",
        "edge_bullets": [
          {
            "label": ">2\u00d7 context headroom vs. Verified #1 (QM 13.4 vs. 8.4)",
            "text": "730K BF16 KV context on a single 128 GB Spark vs. 336K for Verified #1 SAGE REXL3 (using 1.15 GiB less VRAM and 39.8 GiB less total footprint; currently in Community tier pending vault verification)."
          },
          {
            "label": "Stays above the 80% fidelity floor",
            "text": "94.9% reasoning, 94.7% agentic, and 90.2% coding fidelity while multiple Verified GGUF/EXL3 Spark builds drop below 80% (QM 0.0)."
          }
        ]
      },
      {
        "id": "ds41_175",
        "title": "DeepSeek-V4.1-Flash \u00b7 150\u2013175 GiB VRAM (Exact)",
        "subtitle": "Best published exact KL \u2264 165 GiB VRAM (210 prompts \u00b7 lower KL is better)",
        "max_kl": 0.105,
        "arms": [
          {
            "rank": "EXLR8",
            "name": "EXLR8 2.55bpw",
            "format": "exlr8",
            "vram_gib": 169.84,
            "kl": 0.05017,
            "fid": 95.11,
            "style": "muted",
            "note": "358.8 GiB disk (+17.3 GiB VRAM vs. STQ 2.25)"
          },
          {
            "rank": "FITQ2",
            "name": "FITQ2 2.60bpw (Morrowmake)",
            "format": "fitq2",
            "vram_gib": 168.56,
            "kl": 0.05213,
            "fid": 94.92,
            "style": "muted",
            "note": "334.2 GiB disk (+16.0 GiB VRAM vs. STQ 2.25)"
          },
          {
            "rank": "EXL3",
            "name": "EXL3 2.53bpw (Mia-AiLab)",
            "format": "exl3",
            "vram_gib": 171.28,
            "kl": 0.06545,
            "fid": 93.66,
            "style": "muted",
            "note": "360.1 GiB disk (+18.7 GiB VRAM vs. STQ 2.25)"
          },
          {
            "rank": "STQ",
            "name": "STQ 2.250bpw (Skalith)",
            "format": "stq",
            "vram_gib": 152.57,
            "kl": 0.06688,
            "fid": 93.53,
            "style": "ember",
            "note": "Best published exact KL \u2264 165 GiB \u00b7 97.9% agentic & reasoning \u00b7 0 GiB RAM Engram"
          },
          {
            "rank": "EXL3",
            "name": "EXL3 2.25bpw v5 (joaosump)",
            "format": "exl3",
            "vram_gib": 151.42,
            "kl": 0.07082,
            "fid": 93.16,
            "style": "muted",
            "note": "340.6 GiB disk (+37.8 GiB total footprint vs. STQ 2.25)"
          },
          {
            "rank": "GGUF",
            "name": "Project Maya-M",
            "format": "gguf",
            "vram_gib": 160.15,
            "kl": 0.09171,
            "fid": 91.24,
            "style": "muted",
            "note": "310.4 GiB disk (+7.6 GiB VRAM vs. STQ 2.25)"
          },
          {
            "rank": "GGUF",
            "name": "Unsloth UD-IQ2_XXS",
            "format": "gguf",
            "vram_gib": 153.71,
            "kl": 0.09659,
            "fid": 90.79,
            "style": "muted",
            "note": "Matched VRAM (153.7 GiB): STQ 2.25 achieves \u221231% lower KL"
          }
        ],
        "edge_title": "What STQ 2.250bpw Enables vs. Heavier ~170 GiB Peers",
        "edge_bullets": [
          {
            "label": "16\u201319 GiB less VRAM & >2\u00d7 free KV headroom",
            "text": "Leaves 32.1 GiB free KV VRAM in a 192 GB tier (vs. 13.4\u201316.1 GiB on EXLR8/FITQ2/EXL3) \u2014 comfortably fits 192 GB RAM workstations with zero SSD spill."
          },
          {
            "label": "Beats matched-VRAM EXL3 & GGUF with smaller total footprint",
            "text": "Streams Q6_K Engram at 0 GiB host RAM via Direct-I/O, beats matched-VRAM EXL3 2.25bpw v5 (0.06688 vs. 0.07082) and Unsloth UD-IQ2_XXS (\u221231% KL) with 97.9% agentic & reasoning."
          }
        ]
      },
      {
        "id": "ds41_125",
        "title": "DeepSeek-V4.1-Flash \u00b7 \u2264 135 GiB VRAM (Exact)",
        "subtitle": "Best published exact KL \u2264 135 GiB VRAM (210 prompts \u00b7 lower KL is better)",
        "max_kl": 0.25,
        "arms": [
          {
            "rank": "STQ",
            "name": "STQ 1.750bpw-v2 (Skalith)",
            "format": "stq",
            "vram_gib": 120.93,
            "kl": 0.11941,
            "fid": 88.74,
            "style": "ember",
            "note": "Best published exact KL \u2264 135 GiB \u00b7 95.9% reasoning & agentic"
          },
          {
            "rank": "GGUF",
            "name": "Project Maya-S (139.1 GiB)",
            "format": "gguf",
            "vram_gib": 139.06,
            "kl": 0.12859,
            "fid": 87.93,
            "style": "muted",
            "note": "+18.1 GiB more VRAM than STQ 1.750bpw-v2"
          },
          {
            "rank": "GGUF",
            "name": "Unsloth UD-IQ1_M",
            "format": "gguf",
            "vram_gib": 129.96,
            "kl": 0.14217,
            "fid": 86.75,
            "style": "muted",
            "note": "+9.0 GiB more VRAM than STQ 1.750bpw-v2"
          },
          {
            "rank": "GGUF",
            "name": "magnitudedev IQ2_XXS",
            "format": "gguf",
            "vram_gib": 128.49,
            "kl": 0.15378,
            "fid": 85.75,
            "style": "muted",
            "note": ""
          },
          {
            "rank": "STQ",
            "name": "STQ 1.550bpw (1\u00d7 Spark)",
            "format": "stq",
            "vram_gib": 108.27,
            "kl": 0.19021,
            "fid": 82.68,
            "style": "cyan",
            "note": "Top exact score in 128 GB (1\u00d7 Spark, Community tier) \u00b7 beats 113.7 GiB Unsloth UD-IQ1_S & 109.4 GiB SAGE REXL3"
          },
          {
            "rank": "GGUF",
            "name": "Unsloth UD-IQ1_S",
            "format": "gguf",
            "vram_gib": 113.73,
            "kl": 0.20152,
            "fid": 81.75,
            "style": "muted",
            "note": "+5.5 GiB more VRAM than STQ 1.550bpw Spark"
          }
        ],
        "edge_title": "What STQ 1.750bpw-v2 Enables on 128 GB RAM + Single GPU Rigs",
        "edge_bullets": [
          {
            "label": "Fits 128 GB host-RAM setups without heavy spill",
            "text": "At 120.9 GiB active weights (+ 0 GiB RAM Direct-I/O Engram), it stays inside 128 GB RAM + 24 GB GPU rigs (community report: 105.5 tok/s on 1\u00d7 RTX 4090)."
          },
          {
            "label": "Beats 130\u2013139 GiB GGUFs in smaller memory",
            "text": "Lower KL than 139.1 GiB Project Maya-S (\u221218.1 GiB VRAM) and 130.0 GiB Unsloth UD-IQ1_M (\u221216% KL, \u22129.0 GiB VRAM)."
          }
        ]
      },
      {
        "id": "mg_140",
        "title": "Muse-Glimmer-1.5-30B \u00b7 \u2264 14 GiB VRAM (Exact)",
        "subtitle": "Exact full-vocab FP64 across formats (210 prompts \u00b7 lower KL is better)",
        "max_kl": 0.045,
        "arms": [
          {
            "rank": "MLX",
            "name": "LayerFit-TCQ-MLX-4bit (netprojects)",
            "format": "mlx",
            "vram_gib": 13.46,
            "kl": 0.01272,
            "fid": 98.74,
            "style": "muted",
            "note": "13.46 GiB text-only (Apple Silicon MLX, no speculative drafter)"
          },
          {
            "rank": "FITQ",
            "name": "FITQ 1.0 3.80bpw (bobmaster)",
            "format": "fitq",
            "vram_gib": 13.33,
            "kl": 0.01483,
            "fid": 98.53,
            "style": "muted",
            "note": "13.33 GiB text-only (no speculative drafter)"
          },
          {
            "rank": "STQ",
            "name": "STQ 3.50bpw + DF2 (Skalith)",
            "format": "stq",
            "vram_gib": 13.67,
            "kl": 0.0178,
            "fid": 98.24,
            "style": "ember",
            "note": "Best KL \u2264 12 GiB text (11.93 GiB text + 1.74 GiB bundled DFlash-2, up to 572 t/s)"
          },
          {
            "rank": "GGUF",
            "name": "Unsloth UD-Q3_K_XL",
            "format": "gguf",
            "vram_gib": 13.13,
            "kl": 0.02013,
            "fid": 98.01,
            "style": "muted",
            "note": "13.13 GiB text-only (no drafter)"
          },
          {
            "rank": "MLX",
            "name": "LayerFit-TCQ-MLX-3.5bit (netprojects)",
            "format": "mlx",
            "vram_gib": 11.69,
            "kl": 0.0244,
            "fid": 97.59,
            "style": "muted",
            "note": "Matched \u2264 12 GiB text: STQ 3.50 achieves \u221227% lower KL (0.01780 vs. 0.02440)"
          },
          {
            "rank": "STQ",
            "name": "STQ 3.00bpw + DF2 (Skalith)",
            "format": "stq",
            "vram_gib": 12.21,
            "kl": 0.03138,
            "fid": 96.91,
            "style": "cyan",
            "note": "Only 10.47 GiB text + 1.74 GiB bundled DFlash-2 (all-in 16 GB Windows tier)"
          },
          {
            "rank": "EXLR8",
            "name": "EXLR8 k3",
            "format": "exlr8",
            "vram_gib": 13.81,
            "kl": 0.03642,
            "fid": 96.42,
            "style": "muted",
            "note": "13.81 GiB text-only"
          },
          {
            "rank": "INT4",
            "name": "Meta Official (QAT INT4)",
            "format": "int4",
            "vram_gib": 13.38,
            "kl": 0.04087,
            "fid": 96.0,
            "style": "muted",
            "note": "Official QAT 4-bit reference (STQ 3.50 achieves 2.30\u00d7 lower KL)"
          }
        ],
        "edge_title": "What Skalith Enables vs. Text-Only Peers on 12\u201316 GB NVIDIA GPUs",
        "edge_bullets": [
          {
            "label": "Lowest KL \u2264 12 GiB text + bundled DFlash-2 (up to 572 t/s)",
            "text": "STQ 3.50bpw uses only 11.93 GiB text weights (1.40\u20131.53 GiB smaller than text-only MLX-4bit / FITQ 3.80) while bundling the 1.74 GiB DFlash-2 drafter \u2014 and beats matched \u2264 12 GiB MLX-3.5bit (\u221227% KL) and FITQ t3 (2.25\u00d7 lower KL)."
          },
          {
            "label": "Native CUDA + opt-in compact *-STQDrafter.basalt on 16 GB Windows",
            "text": "With --spec 0, 3.50bpw frees +1.40 GiB extra KV room on 16 GB; new Basalt main support for opt-in STQ_PAIR1 DFlash-2 drafters (~0.87 GiB vs. 1.74 GiB) unlocks even more headroom on 16 GB Windows GPUs."
          }
        ]
      },
      {
        "id": "qwen4_145",
        "title": "Qwen4-35B-A3B \u00b7 \u2264 14.5 GiB VRAM (Exact \u00b7 v4 Live)",
        "subtitle": "Exact full-vocab FP64 across formats (210 prompts \u00b7 lower KL is better)",
        "max_kl": 0.11,
        "arms": [
          {
            "rank": "EXLR8",
            "name": "EXLR8 v2 3.00bpw K4D",
            "format": "exlr8-v2",
            "vram_gib": 14.39,
            "kl": 0.07683,
            "fid": 92.6,
            "style": "muted",
            "note": "33.76 GiB active/disk (+8.6 GiB host RAM via FP8 PLE \u00b7 dequant_ref_only \u00b7 Verified 444-row vault)"
          },
          {
            "rank": "STQ v4",
            "name": "STQ v4 3.200bpw-16GB (Skalith)",
            "format": "stq",
            "vram_gib": 14.47,
            "kl": 0.07743,
            "fid": 92.55,
            "style": "ember",
            "note": "Best \u2264 32 GB PC KL (25.20 GiB active / 26.88 GiB disk \u00b7 10.73 GiB IQ4_NL PLE \u00b7 native basalt \u00b7 210-row public)"
          },
          {
            "rank": "FITQ2",
            "name": "FITQ2 K3-cal-v5",
            "format": "fitq2",
            "vram_gib": 14.39,
            "kl": 0.08095,
            "fid": 92.22,
            "style": "muted",
            "note": "33.47 GiB active / 34.66 GiB disk (FP8 PLE \u00b7 dequant_ref_only)"
          },
          {
            "rank": "UTQ",
            "name": "UTQ 3.0bpw-16G",
            "format": "utq",
            "vram_gib": 14.03,
            "kl": 0.08292,
            "fid": 92.04,
            "style": "muted",
            "note": "24.16 GiB active / 25.42 GiB disk (4-bit PLE \u00b7 dequant_ref_only)"
          },
          {
            "rank": "EXL3",
            "name": "EXL3-KFC 3.00bpw",
            "format": "exl3",
            "vram_gib": 13.66,
            "kl": 0.08516,
            "fid": 91.84,
            "style": "muted",
            "note": "33.04 GiB active / 34.13 GiB disk (FP8 PLE \u00b7 dequant_ref_only)"
          },
          {
            "rank": "STQ v4",
            "name": "STQ v4 3.000bpw-16GB (Skalith)",
            "format": "stq",
            "vram_gib": 13.72,
            "kl": 0.088,
            "fid": 91.58,
            "style": "cyan",
            "note": "24.45 GiB active / 26.13 GiB disk \u00b7 beats 51.9 GiB EXLR8 v2 2.66bpw & all 16 GB GGUFs"
          },
          {
            "rank": "GGUF",
            "name": "DMix-IQ2_M",
            "format": "gguf",
            "vram_gib": 14.25,
            "kl": 0.10032,
            "fid": 90.46,
            "style": "muted",
            "note": "Best \u2264 14.5 GiB GGUF \u2014 beaten by STQ v4 3.200bpw (\u221222.8% KL)"
          },
          {
            "rank": "GGUF",
            "name": "Unsloth UD-IQ2_M",
            "format": "gguf",
            "vram_gib": 14.01,
            "kl": 0.10319,
            "fid": 90.2,
            "style": "muted",
            "note": "24.79 GiB disk (Unsloth UD-Q2_K_XL is 15.00 GiB VRAM @ 0.08912 KL)"
          }
        ],
        "edge_title": "What Skalith Qwen4 v4 Enables on Real Consumer PCs",
        "edge_bullets": [
          {
            "label": "8.6 GiB less host RAM than EXLR8 v2 (within 0.00060 KL)",
            "text": "STQ v4 3.200bpw (0.07743 KL) beats FITQ 2.0 K3-cal-v5, UTQ 3.0bpw-16G, EXL3-KFC 3.00bpw, and every published \u2264 15.5 GiB GGUF while keeping active footprint at 25.20 GiB (vs. 33.8 GiB FP8-PLE EXLR8 v2) \u2014 true 32 GB PC fit with Vision + MTP included."
          },
          {
            "label": "Live native C++/CUDA engine + full 6\u201324 GB scaling",
            "text": "Measured live in jesdga95/basalt (13,564 t/s Blackwell MXFP8 prefill, native runtime LoRA) rather than offline PyTorch dequant_ref_only \u2014 and scales cleanly from 6\u20138 GB (2.000bpw v4) up to 24 GB (4.000bpw v4 @ 0.05011 KL / 95.11% Fid)."
          }
        ]
      }
    ],
    "dense_full_standard": [
      {
        "pack": "Muse-Glimmer 3.50bpw (Attn 4.00, DF2)",
        "rank_badge": "Lowest Exact KL \u2264 12 GiB Text",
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
        "rank_badge": "16 GB All-In (+DF2)",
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
        "rank_badge": "12 GB Consumer",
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
        "rank_badge": "12 GB +DF2 Entry",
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
        "pack": "STQ 3.250bpw (Q6_K Engram)",
        "rank_badge": "Top Exact Score \u00b7 256 GB (Comm.)",
        "macro_kl": 0.03011,
        "fidelity_pct": 97.03,
        "top1_pct": 93.17,
        "vram_gib": 215.85,
        "offload_gib": 150.21,
        "disk_gib": 374.41,
        "highlight": "Top exact score in 256 GB (2\u00d7 Spark), QM 85.2 vs. Verified #1 82.8, 1.0M ctx, 99.2% agentic",
        "digest": "8f61da65c68f"
      },
      {
        "family": "DeepSeek-V4.1-Flash-1214",
        "pack": "STQ 2.250bpw (Q6_K Engram)",
        "rank_badge": "Lowest Exact KL \u2264 165 GiB",
        "macro_kl": 0.06688,
        "fidelity_pct": 93.53,
        "top1_pct": 89.41,
        "vram_gib": 152.57,
        "offload_gib": 150.21,
        "disk_gib": 311.12,
        "highlight": "97.9% agentic & reasoning; \u221231% KL vs. matched-VRAM Unsloth UD-IQ2_XXS",
        "digest": "exact-v1.1"
      },
      {
        "family": "DeepSeek-V4.1-Flash-1214",
        "pack": "STQ 1.750bpw-v2 (Q6_K Engram)",
        "rank_badge": "Lowest Exact KL \u2264 135 GiB",
        "macro_kl": 0.11941,
        "fidelity_pct": 88.74,
        "top1_pct": 85.59,
        "vram_gib": 120.93,
        "offload_gib": 150.21,
        "disk_gib": 279.48,
        "highlight": "Beats 130 GiB Unsloth UD-IQ1_M (\u221216% KL) & 139 GiB Project Maya-S",
        "digest": "exact-v1.1"
      },
      {
        "family": "DeepSeek-V4.1-Flash-1214",
        "pack": "STQ 1.550bpw (1\u00d7 Spark, Q6_K Engram)",
        "rank_badge": "Top Exact Score \u00b7 128 GB (Comm.)",
        "macro_kl": 0.19021,
        "fidelity_pct": 82.68,
        "top1_pct": 81.83,
        "vram_gib": 108.27,
        "offload_gib": 150.21,
        "disk_gib": 266.83,
        "highlight": "Top exact score in 128 GB (1\u00d7 Spark), QM 13.4 vs. Verified #1 8.4, 730K ctx, 94.9% reasoning",
        "digest": "9e732d0e921a"
      },
      {
        "family": "Qwen4-35B-A3B",
        "pack": "STQ v4 4.000bpw (24GB)",
        "rank_badge": "24 GB Flagship \u00b7 95.1% Fid",
        "macro_kl": 0.05011,
        "fidelity_pct": 95.11,
        "top1_pct": 91.32,
        "vram_gib": 17.9,
        "offload_gib": 10.73,
        "disk_gib": 30.29,
        "highlight": "Beats 19.9 GiB ggml-org Q4_K_M (0.05089) & DMix-IQ4_XS while fitting 32 GB PCs",
        "digest": "pr-154"
      },
      {
        "family": "Qwen4-35B-A3B",
        "pack": "STQ v4 3.200bpw (16GB)",
        "rank_badge": "Lowest 32 GB PC KL \u2264 14.5 GiB",
        "macro_kl": 0.07743,
        "fidelity_pct": 92.55,
        "top1_pct": 89.59,
        "vram_gib": 14.47,
        "offload_gib": 10.73,
        "disk_gib": 26.88,
        "highlight": "Beats FITQ 2.0 K3-cal-v5, UTQ 3.0bpw-16G, EXL3-KFC 3.00 & all \u2264 15.5 GiB GGUFs",
        "digest": "pr-154"
      },
      {
        "family": "Qwen4-35B-A3B",
        "pack": "STQ 3.000bpw (16GB, v3)",
        "rank_badge": "16 GB v3 Baseline",
        "macro_kl": 0.08648,
        "fidelity_pct": 91.72,
        "top1_pct": 88.8,
        "vram_gib": 14.15,
        "offload_gib": 10.73,
        "disk_gib": 26.55,
        "highlight": "Earlier v3 baseline on 16 GB GPUs (superseded by v4 3.200bpw & 3.000bpw)",
        "digest": "exact-v1.1"
      },
      {
        "family": "Qwen4-35B-A3B",
        "pack": "STQ v4 3.000bpw (16GB)",
        "rank_badge": "16 GB High-Headroom",
        "macro_kl": 0.088,
        "fidelity_pct": 91.58,
        "top1_pct": 88.91,
        "vram_gib": 13.72,
        "offload_gib": 10.73,
        "disk_gib": 26.13,
        "highlight": "Extra +0.75 GiB KV headroom on 16 GB Windows; beats 51.9 GiB EXLR8 v2 2.66bpw",
        "digest": "pr-154"
      },
      {
        "family": "Qwen4-35B-A3B",
        "pack": "STQ v4 2.500bpw (8GB)",
        "rank_badge": "8\u201312 GB Consumer",
        "macro_kl": 0.12766,
        "fidelity_pct": 88.01,
        "top1_pct": 86.73,
        "vram_gib": 11.84,
        "offload_gib": 10.73,
        "disk_gib": 24.25,
        "highlight": "22.6 GiB active footprint for 8\u201312 GB GPUs + 32 GB RAM PCs",
        "digest": "pr-154"
      },
      {
        "family": "Qwen4-35B-A3B",
        "pack": "STQ v4 2.000bpw (6GB-8GB)",
        "rank_badge": "6\u20138 GB Entry Consumer",
        "macro_kl": 0.19477,
        "fidelity_pct": 82.3,
        "top1_pct": 83.19,
        "vram_gib": 9.97,
        "offload_gib": 10.73,
        "disk_gib": 22.38,
        "highlight": "Sub-10 GiB VRAM entry tier (20.7 GiB active) beating heavier 2.0bpw peers",
        "digest": "pr-154"
      }
    ]
  }
};
