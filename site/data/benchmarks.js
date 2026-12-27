// Auto-generated from site/data/benchmarks.json by scripts/render_charts.py (enables file:// offline preview)
window.__SKALITH_BENCHMARKS__ = {
  "schema_version": "1.0",
  "updated": "2026-12-27",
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
    "batch64_vs_nvfp4": "+16% to +30% faster at T=64 (100% batch-identical)"
  },
  "moe_qwen4": {
    "model": "Qwen4-35B-A3B (MoE, 256 routed experts)",
    "prefill_abba": [
      {
        "label": "pp2048 (All-VRAM)",
        "main_toks": 4369,
        "mxfp8_toks": 5605,
        "gain_pct": 28.3
      },
      {
        "label": "pp16384 (All-VRAM)",
        "main_toks": 11051,
        "mxfp8_toks": 13564,
        "gain_pct": 22.7
      }
    ],
    "streaming_gain_pct": "+21.9% to +25.6% on 2.500bpw-8GB streaming",
    "slot_sizing": [
      {
        "mode": "1x GPU (--expert-cache 5000)",
        "before_gib": 6.33,
        "after_gib": 4.63,
        "saved_pct": 26.8
      },
      {
        "mode": "2x GPU Split",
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
      "result": "44.5 tok/s C1 / 58.1 tok/s C4, 99.2% VRAM hit, 26.4 GiB host RAM"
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
  ]
};
