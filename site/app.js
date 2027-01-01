// SPDX-License-Identifier: Apache-2.0 OR MIT
// Copyright (c) 2026 florian862-art and skalith contributors
(function () {
  "use strict";

  // 25-row PAIR1_ROWS codebook table (n = 16..64 even)
  const PAIR1_ROWS = [
    ["0x58F41BF3", 3, "0x8ED78C13", "0x8EEE8C03"], // 16
    ["0x58F41BF3", 3, "0x8ED78C13", "0x8EEE8C03"], // 18
    ["0x58F41BF3", 3, "0x8ED78C13", "0x8EEE8C03"], // 20
    ["0x58F41BF3", 3, "0x8ED78C13", "0x8EEE8C03"], // 22
    ["0x58F41BF3", 3, "0x8ED78C13", "0x8EEE8C03"], // 24
    ["0x58F41BF3", 3, "0x8ED78C13", "0x8EEE8C03"], // 26
    ["0x7AA2BE15", 3, "0x8ED78C13", "0x8ECE8C03"], // 28
    ["0x7B229E11", 3, "0x8ED78C13", "0x8ECE8C03"], // 30
    ["0x3B22BE15", 3, "0x8ED78C13", "0x8ECE8C03"], // 32
    ["0x46C63E17", 19, "0x8F9A8E6E", "0x8E258FFE"], // 34
    ["0x46C63E17", 19, "0x8F9A8E6E", "0x8E258FFE"], // 36
    ["0x46C63E17", 19, "0x8E6E8F9A", "0x8E258FFE"], // 38
    ["0x46C63E17", 19, "0x8F9A8E6E", "0x8E258FFE"], // 40
    ["0xF75D60FF", 19, "0x8E6E8F9A", "0x8E258FFE"], // 42
    ["0xF75D60FF", 19, "0x8E6E8F9A", "0x8E258FFE"], // 44
    ["0xF75D60FF", 19, "0x8E6E8F9A", "0x8E258FFE"], // 46
    ["0xF75D60FF", 19, "0x8E6E8F9A", "0x8E258FFE"], // 48
    ["0xF75D60FF", 19, "0x8E6E8F9A", "0x8E258FFE"], // 50
    ["0xF75D60FF", 19, "0x8E6E8F9A", "0x8E258FFE"], // 52
    ["0xF75D60FF", 19, "0x8E6E8F9A", "0x8E258FFE"], // 54
    ["0x82439F67", 19, "0x8E6E8F9A", "0x8E258FAE"], // 56
    ["0xE2C7FC0D", 19, "0x8F408FB0", "0x8F918F89"], // 58
    ["0xE2C7FC0D", 19, "0x8F408FA0", "0x8F118FC9"], // 60
    ["0xE2C7FC0D", 19, "0x8F408FA0", "0x8F118FC9"], // 62
    ["0xE2C7FC0D", 19, "0x8F408FA0", "0x8F118FC9"], // 64
  ];

  function pair1TypeInfo(tid) {
    if (tid >= 192 && tid <= 212) return { tid, n: 24 + 2 * (tid - 192), w: 16, group: "W16 Standard" };
    if (tid >= 213 && tid <= 216) return { tid, n: 16 + 2 * (tid - 213), w: 16, group: "W16 Sub-24" };
    return { tid, n: 44 + 2 * (tid - 217), w: 18, group: "W18 Extended" };
  }

  function esc(s) {
    return String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  }

  function barRow(name, numText, pct, cls, note) {
    return `
      <div class="bar-row">
        <div class="bar-meta"><span class="bar-name">${esc(name)}</span><span class="bar-num">${esc(numText)}</span></div>
        <div class="bar-track"><div class="bar-fill ${cls}" style="width:${Math.max(3, Math.min(100, pct)).toFixed(1)}%"></div></div>
        ${note ? `<div class="bar-note">${esc(note)}</div>` : ""}
      </div>`;
  }

  // Theme Toggle
  const toggleBtn = document.getElementById("theme-toggle");
  const root = document.documentElement;
  function setTheme(theme) {
    root.setAttribute("data-theme", theme);
    toggleBtn.textContent = theme === "dark" ? "Light Mode" : "Dark Mode";
    try { localStorage.setItem("skalith-theme", theme); } catch (_) {}
  }
  const saved = (() => { try { return localStorage.getItem("skalith-theme"); } catch (_) { return null; } })();
  if (saved === "light" || saved === "dark") setTheme(saved);
  toggleBtn.addEventListener("click", () => setTheme(root.getAttribute("data-theme") === "dark" ? "light" : "dark"));

  // Benchmark Tabs
  document.querySelectorAll(".tab-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".tab-btn").forEach((b) => b.classList.remove("active"));
      document.querySelectorAll(".tab-panel").forEach((p) => p.classList.remove("active"));
      btn.classList.add("active");
      document.getElementById("tab-" + btn.dataset.tab).classList.add("active");
    });
  });

  // Interactive 36-type selector & 16x16 tensorCorePerm grid
  const typeSelect = document.getElementById("type-select");
  const typeDetails = document.getElementById("type-details");
  const tileGrid = document.getElementById("tile-grid");
  const tileInfo = document.getElementById("tile-info");
  let activeRateN = 48;
  let activeWindow = 16;

  for (let tid = 192; tid <= 227; tid++) {
    const info = pair1TypeInfo(tid);
    const opt = document.createElement("option");
    opt.value = String(tid);
    opt.textContent = `${tid} · ${info.group} · n=${info.n} (${(info.n / 16).toFixed(3)} bpw, W${info.w})`;
    if (tid === 204) opt.selected = true;
    typeSelect.appendChild(opt);
  }

  function renderTypeDetails(tid) {
    const info = pair1TypeInfo(tid);
    activeRateN = info.n;
    activeWindow = info.w;
    const row = PAIR1_ROWS[(info.n - 16) / 2];
    const bytes4k = (4096 * 4096 * info.n) / 128;
    typeDetails.innerHTML = `
      <div class="table-wrap">
        <table>
          <tbody>
            <tr><th>Group / Window</th><td class="mono">${esc(info.group)} (W${info.w}, mask 0x${((1 << info.w) - 1).toString(16)})</td></tr>
            <tr><th>Rate / Trellis bpw</th><td class="mono">n = ${info.n} · ${(info.n / 16).toFixed(3)} bpw · ${2 * info.n} B / 16×16 tile</td></tr>
            <tr><th>PAIR1_ROWS[n]</th><td class="mono">mult=${row[0]}, rot=${row[1]}<br>mask0=${row[2]}, mask1=${row[3]}</td></tr>
            <tr><th>4096×4096 Trellis</th><td class="mono">${(bytes4k / (1024 * 1024)).toFixed(2)} MiB (+ 16 KiB suh/svh)</td></tr>
          </tbody>
        </table>
      </div>`;
  }
  typeSelect.addEventListener("change", () => renderTypeDetails(Number(typeSelect.value)));
  renderTypeDetails(204);

  // Build 16x16 grid mapping (out, in) -> pair index j
  const cellToPair = {};
  for (let j = 0; j < 128; j++) {
    const inLocal = 2 * (Math.floor(j / 4) % 4) + 8 * (j % 2);
    const outLocal = Math.floor(j / 16) + 8 * Math.floor((j % 4) / 2);
    cellToPair[`${outLocal},${inLocal}`] = { j, slot: 0, inLocal, outLocal };
    cellToPair[`${outLocal},${inLocal + 1}`] = { j, slot: 1, inLocal, outLocal };
  }

  const cells = [];
  for (let r = 0; r < 16; r++) {
    for (let c = 0; c < 16; c++) {
      const meta = cellToPair[`${r},${c}`];
      const div = document.createElement("div");
      div.className = "tile-cell";
      div.textContent = meta.j;
      div.dataset.j = String(meta.j);
      div.dataset.r = String(r);
      div.dataset.c = String(c);
      div.addEventListener("mouseenter", () => highlightPair(meta));
      div.addEventListener("click", () => highlightPair(meta));
      tileGrid.appendChild(div);
      cells.push(div);
    }
  }

  function highlightPair(meta) {
    cells.forEach((el) => {
      el.classList.remove("hi-pair", "hi-band");
      if (Number(el.dataset.j) === meta.j) el.classList.add("hi-pair");
      else if (Number(el.dataset.r) === meta.outLocal) el.classList.add("hi-band");
    });
    const endBit = ((2 * meta.j + 2) * activeRateN) >> 4;
    const nw = activeRateN / 2;
    const hi = Math.floor((endBit - 1) / 32);
    const lo = (hi + nw - 1) % nw;
    tileInfo.textContent =
      `Pair j=${meta.j}: w0=(out ${meta.outLocal}, in ${meta.inLocal}), w1=(out ${meta.outLocal}, in ${meta.inLocal + 1}) · ` +
      `bit end e=${endBit} (words [${lo}, ${hi}], W${activeWindow} @ n=${activeRateN})`;
  }
  highlightPair(cellToPair["0,0"]);

  // Render benchmarks from site/data/benchmarks.json
  function renderData(data) {
    document.getElementById("hw-note").textContent = `${data.hardware_note} (Updated ${data.updated})`;

    // Hero KPIs
    document.getElementById("hero-kpis").innerHTML = data.hero_kpis.map((k) => `
      <div class="kpi-card">
        <div class="kpi-val">${esc(k.value)}</div>
        <div class="kpi-lbl">${esc(k.label)}</div>
        <div class="kpi-detail">${esc(k.detail)}</div>
      </div>`).join("");

    // Tab 0: QuantMark Cross-Format Scoreboard (Official Live Leaderboard)
    const qm = data.quantmark_submissions;
    if (qm) {
      const rankCardsHtml = (qm.segment_ranks || []).map((c) => `
        <div class="qm-rank-card accent-${esc(c.accent || "ember")}">
          <div class="qm-rank-pills">
            ${c.badges.map((b) => `<span class="qm-rank-pill">${esc(b)}</span>`).join("")}
          </div>
          <div class="qm-rank-title">${esc(c.model)}</div>
          <div class="qm-rank-sub">${esc(c.subtitle)}</div>
          <div class="qm-rank-val">${esc(c.headline)}</div>
          <div class="qm-rank-pack">${esc(c.pack_line)}</div>
          <p class="qm-rank-desc">${esc(c.summary)}</p>
          ${c.advantage ? `<div class="qm-advantage">${esc(c.advantage)}</div>` : ""}
          ${c.board_url ? `<div style="display:flex; flex-direction:column; align-items:flex-start; gap:4px; margin-top:4px;"><a class="qm-btn-sm" href="${esc(c.board_url)}" target="_blank" rel="noopener">View on QuantMark ↗</a>${c.filter_hint ? `<span style="font-size:0.74rem; color:var(--text-dim);">${esc(c.filter_hint)}</span>` : ""}</div>` : ""}
        </div>`).join("");

      const peerChartsHtml = (qm.peer_charts || []).map((ch) => `
        <div class="card">
          <h3>${esc(ch.title)}</h3>
          <p>${esc(ch.subtitle)}</p>
          ${ch.arms.map((a) =>
            barRow(
              `${a.rank} · ${a.name}`,
              `${a.kl.toFixed(5)} KL · ${a.fid.toFixed(1)}% · ${a.vram_gib.toFixed(a.vram_gib >= 50 ? 1 : 2)} GiB`,
              (a.kl / ch.max_kl) * 100,
              a.style,
              a.note
            )
          ).join("")}
          ${ch.edge_bullets && ch.edge_bullets.length ? `
            <div class="qm-edge-box">
              <div class="qm-edge-title">${esc(ch.edge_title || "Real-World Capabilities vs. Peers")}</div>
              <ul class="qm-edge-list">
                ${ch.edge_bullets.map((b) => `<li><strong>${esc(b.label)}:</strong> ${esc(b.text)}</li>`).join("")}
              </ul>
            </div>` : ""}
        </div>`).join("");

      document.getElementById("tab-quantmark").innerHTML = `
        <div class="card qm-banner">
          <div class="qm-banner-head">
            <div style="display:flex; align-items:center; gap:10px; flex-wrap:wrap;">
              <h3 style="margin:0;">Official QuantMark Cross-Format Leaderboard</h3>
              <span class="badge badge-prod">Live · ${esc(qm.total_board_arms)} Arms</span>
            </div>
            <div class="qm-actions">
              <a class="qm-btn-sm qm-btn-live" href="${esc(qm.leaderboard_url)}" target="_blank" rel="noopener">Open Official QuantMark Board ↗</a>
              <a class="qm-btn-sm" href="${esc(qm.pr_url)}" target="_blank" rel="noopener">${esc(qm.pr_label)} ↗</a>
            </div>
          </div>
          <p style="margin:0;">${esc(qm.note)}</p>
          ${qm.philosophy_note ? `<div class="qm-advantage" style="margin-top:10px;">${esc(qm.philosophy_note)}</div>` : ""}
        </div>

        <div class="qm-rank-grid">${rankCardsHtml}</div>

        <div class="grid-2" style="margin-bottom:20px;">${peerChartsHtml}</div>

        <div class="card" style="margin-bottom:18px;">
          <h3>All ${(qm.moe_fast_core || []).length + (qm.dense_full_standard || []).length} Live STQ Submissions — 100% Exact Full-Vocab Metrics</h3>
          <p>Exact live values published on <a href="${esc(qm.leaderboard_url)}" target="_blank" rel="noopener"><strong>kindlingai.github.io/quantmark</strong></a> (snapshot ${esc(qm.snapshot_date)}, ${esc(qm.pr_label)}). All ${(qm.moe_fast_core || []).length + (qm.dense_full_standard || []).length} packs use QuantMark's <code>full_standard</code> (210 prompts, exact full-vocabulary FP64 KL) protocol.</p>
          <div class="table-wrap" style="margin-top:10px;">
            <table>
              <thead>
                <tr><th>Model &amp; Live Pack</th><th>VRAM / Segment Highlight</th><th>Protocol</th><th>Macro KL</th><th>Fidelity</th><th>Top-1</th><th>VRAM / Disk</th></tr>
              </thead>
              <tbody>
                ${qm.moe_fast_core.map((r) => `
                  <tr>
                    <td><strong>${esc(r.family)}</strong><br><span class="mono" style="color:var(--text-muted);">${esc(r.pack)}</span></td>
                    <td><span class="badge badge-prod">${esc(r.rank_badge)}</span></td>
                    <td class="mono">full_standard (exact)</td>
                    <td class="mono"><strong>${r.macro_kl.toFixed(5)}</strong></td>
                    <td class="mono">${r.fidelity_pct.toFixed(2)}%</td>
                    <td class="mono">${r.top1_pct.toFixed(2)}%</td>
                    <td class="mono">${r.vram_gib.toFixed(r.vram_gib >= 50 ? 1 : 2)} GiB / ${r.disk_gib.toFixed(1)} GiB</td>
                  </tr>`).join("")}
                ${qm.dense_full_standard.map((r) => `
                  <tr>
                    <td><strong>Muse-Glimmer-1.5-30B</strong><br><span class="mono" style="color:var(--text-muted);">${esc(r.pack)}</span></td>
                    <td><span class="badge ${r.rank_badge.startsWith("Best") || r.rank_badge.startsWith("Lowest") ? "badge-prod" : "badge-watch"}">${esc(r.rank_badge)}</span></td>
                    <td class="mono">full_standard (exact)</td>
                    <td class="mono"><strong>${r.macro_kl.toFixed(5)}</strong></td>
                    <td class="mono">${r.fidelity_pct.toFixed(2)}%</td>
                    <td class="mono">${r.top1_pct.toFixed(2)}%</td>
                    <td class="mono">${r.text_gib.toFixed(2)} text (${r.vram_df2_gib.toFixed(2)} +DF2) / ${r.disk_gib.toFixed(2)} GiB</td>
                  </tr>`).join("")}
              </tbody>
            </table>
          </div>
          <div class="qm-footnote">${esc(qm.methodology_note)}</div>
        </div>`;
    }

    // Tab 1: Dense Muse-Glimmer
    const mg = data.dense_muse_glimmer;
    const maxKld = Math.max(...mg.quality_comparison.map((x) => x.mean_kld)) * 1.08;
    const maxTp = Math.max(...mg.throughput_comparison.map((x) => Math.max(x.pair1_1x16gb, x.nvfp4_2x16gb))) * 1.08;
    document.getElementById("tab-dense").innerHTML = `
      <div class="grid-2">
        <div class="card">
          <h3>Quality — Mean BF16 KLD (Lower Is Better)</h3>
          <p>${esc(mg.suite)}</p>
          ${mg.quality_comparison.map((x) =>
            barRow(x.arm, `${x.mean_kld.toFixed(5)} KLD · ${x.top1_pct}% Top-1 · ${x.text_gib.toFixed(2)} GiB`,
              (x.mean_kld / maxKld) * 100, x.highlight ? "ember" : "muted", x.note)
          ).join("")}
        </div>
        <div class="card">
          <h3>Blackwell Decode Throughput (tok/s, Higher Is Better)</h3>
          <p>PAIR1 3.00-v2 all-in on <strong>1× 16 GB</strong> vs. Meta NVFP4 split across <strong>2× 16 GB</strong></p>
          ${mg.throughput_comparison.map((x) =>
            barRow(`${x.workload} — PAIR1 (1× 16 GB)`, `${x.pair1_1x16gb.toFixed(1)} tok/s`, (x.pair1_1x16gb / maxTp) * 100, "cyan", "") +
            barRow(`${x.workload} — NVFP4 (2× 16 GB)`, `${x.nvfp4_2x16gb.toFixed(1)} tok/s`, (x.nvfp4_2x16gb / maxTp) * 100, "muted", "")
          ).join("")}
          <p style="margin-top:12px;"><strong>Batch-64:</strong> <code>${mg.batch64_toks} tok/s</code> (${esc(mg.batch64_vs_nvfp4)}).</p>
        </div>
      </div>`;

    // Tab 2: Qwen4
    const q4 = data.moe_qwen4;
    const nv = q4.nvfp4_vs_4bpw;
    document.getElementById("tab-qwen4").innerHTML = `
      <div class="grid-2">
        <div class="card">
          <h3>Blackwell PAIR1 → MXFP8 Prompt Prefill</h3>
          <p>ABBA verified on 1× RTX 5070 Ti 16 GB · All 36 W16+W18 types · zero GPU register spills</p>
          ${q4.prefill_abba.map((p) =>
            barRow(`${p.label} — PAIR1→MXFP8`, `${p.mxfp8_toks.toLocaleString("en-US")} t/s (+${p.gain_pct}%)`, (p.mxfp8_toks / 15000) * 100, "cyan", "") +
            barRow(`${p.label} — Previous FP16 Baseline`, `${p.main_toks.toLocaleString("en-US")} t/s`, (p.main_toks / 15000) * 100, "muted", "")
          ).join("")}
          <p style="margin-top:10px;"><strong>Streaming:</strong> ${esc(q4.streaming_gain_pct)}.</p>
          <h3 style="margin-top:18px;">Per-Expert VRAM Slot Sizing</h3>
          <p>Sizes each cached MoE expert slot to its exact compressed bytes instead of worst-case uniform padding (lower is better):</p>
          ${q4.slot_sizing.map((s) =>
            barRow(`${s.mode}`, `${s.before_gib.toFixed(2)} → ${s.after_gib.toFixed(2)} GiB (−${s.saved_pct}%)`, (s.after_gib / 14) * 100, "ember", "")
          ).join("")}
        </div>
        <div class="card">
          <h3>Total System Footprint (Real 32 GB PC Fit)</h3>
          <p>Total disk = weights + PLE table (lower is better):</p>
          ${q4.footprint_32gb_pc.map((f) =>
            barRow(f.label, `${f.total_disk_gib.toFixed(2)} GiB total (${f.ple_gib.toFixed(2)} GiB ${f.ple_format} PLE)`,
              (f.total_disk_gib / 56) * 100, f.fits_32gb_pc ? "ember" : "muted",
              f.fits_32gb_pc ? "Fits comfortably on standard 32 GB PCs" : "Uncompressed PLE exceeds 32 GB system RAM")
          ).join("")}
          <h3 style="margin-top:18px;">4.000 bpw PAIR1 vs. Official NVFP4</h3>
          <div class="table-wrap" style="margin-top:8px;">
            <table>
              <thead><tr><th>Metric</th><th>PAIR1 4.000bpw</th><th>NVFP4</th></tr></thead>
              <tbody>
                <tr><td>BF16 Mean KLD (lower better)</td><td class="mono"><strong>${nv.pair1_4bpw_kld}</strong></td><td class="mono">${nv.nvfp4_kld}</td></tr>
                <tr><td>BF16 Top-1 Agreement</td><td class="mono"><strong>${nv.pair1_4bpw_top1}%</strong></td><td class="mono">${nv.nvfp4_top1}%</td></tr>
                <tr><td>Routed Expert VRAM</td><td class="mono"><strong>${nv.pair1_experts_gib} GiB</strong> (-1.73 GiB)</td><td class="mono">${nv.nvfp4_experts_gib} GiB</td></tr>
              </tbody>
            </table>
          </div>
        </div>
      </div>`;

    // Tab 3: DeepSeek
    const ds = data.moe_deepseek;
    document.getElementById("tab-deepseek").innerHTML = `
      <div class="grid-2">
        <div class="card">
          <h3>Sub-2-Bit MoE Quality — Byte-Matched 109.4 GiB</h3>
          <p>${esc(ds.sub2_improvement)}</p>
          ${ds.sub2_vs_exl3.map((x) =>
            barRow(x.arm, `${x.kld.toFixed(4)} KLD`, (x.kld / 0.20) * 100, x.highlight ? "cyan" : "muted", "")
          ).join("")}
          <h3 style="margin-top:18px;">DeepSeek-1214 Active Footprint &amp; Quality</h3>
          <p><code>Q6_K</code> Engram (${ds.engram_disk_gib} GiB) streams via Direct-I/O at <strong>${ds.engram_ram_gib.toFixed(1)} GiB RAM</strong>:</p>
          <div class="table-wrap" style="margin-top:8px;">
            <table>
              <thead><tr><th>Tier</th><th>Active RAM+VRAM</th><th>Wiki KLD</th><th>Multi-Domain KLD / Top-1</th></tr></thead>
              <tbody>
                ${ds.tiers_1214.map((t) => `<tr><td class="mono"><strong>${esc(t.tier)}</strong></td><td class="mono">${t.active_gib} GiB</td><td class="mono">${t.wiki_kld}</td><td class="mono">${t.multi_domain_kld} / ${t.multi_domain_top1}%</td></tr>`).join("")}
              </tbody>
            </table>
          </div>
        </div>
        <div class="card">
          <h3>Active RAM+VRAM &amp; Speed on 192 GiB Workstations (1017)</h3>
          <p>Avoiding SSD spill saves 47+ GiB active memory and boosts real-world speed by +34% vs. UD-Q2_K_XL:</p>
          ${ds.active_ram_vs_gguf_1017.map((r) =>
            barRow(r.pack, `${r.active_gib.toFixed(1)} GiB active · KLD ${r.kld100.toFixed(4)}${r.struct_toks ? ` · ${r.struct_toks} t/s` : ""}`,
              (r.active_gib / 225) * 100, r.highlight ? "ember" : "muted", "")
          ).join("")}
        </div>
      </div>`;

    // Community reports
    document.getElementById("community-reports").innerHTML = data.community_reports.map((c) => `
      <div class="card">
        <div class="mono" style="color:var(--ember); font-weight:700; margin-bottom:4px;">${esc(c.user)} · ${esc(c.model)}</div>
        <div style="font-size:0.82rem; color:var(--text-dim); margin-bottom:6px;">${esc(c.hardware)}</div>
        <div style="font-size:0.9rem; font-weight:600;">${esc(c.result)}</div>
      </div>`).join("");

    // Available Model Packs Table
    document.getElementById("available-packs-body").innerHTML = data.available_packs.map((p) => {
      const cls = p.status === "Available" ? "badge-prod" : p.status === "Experimental" ? "badge-beta" : "badge-watch";
      return `<tr>
        <td><strong>${esc(p.model)}</strong></td>
        <td class="mono" style="font-size:0.8rem;">${esc(p.license)}</td>
        <td><span class="badge ${cls}">${esc(p.status)}</span></td>
        <td>${esc(p.segment)}</td>
        <td class="mono" style="font-size:0.8rem;">${esc(p.variants)}</td>
        <td>${esc(p.engines)}</td>
        <td><a href="${esc(p.url)}" target="_blank" rel="noopener">HuggingFace ↗</a></td>
      </tr>`;
    }).join("");

    // OS Context Matrix
    document.getElementById("os-matrix-body").innerHTML = data.os_context_matrix.map((m) => `
      <tr>
        <td class="mono"><strong>${esc(m.pack)}</strong></td>
        <td class="mono">${esc(m.spec)}</td>
        <td class="mono">${m.weights_gib.toFixed(2)} GiB</td>
        <td class="mono">${esc(m.gpu)}</td>
        <td class="mono">${esc(m.linux_headless)}</td>
        <td class="mono">${esc(m.linux_desktop)}</td>
        <td class="mono">${esc(m.windows_wddm)}</td>
      </tr>`).join("");
  }

  if (window.location.protocol === "file:" && window.__SKALITH_BENCHMARKS__) {
    renderData(window.__SKALITH_BENCHMARKS__);
  } else {
    fetch("./data/benchmarks.json")
      .then((r) => { if (!r.ok) throw new Error(`HTTP ${r.status}`); return r.json(); })
      .then(renderData)
      .catch((err) => {
        if (window.__SKALITH_BENCHMARKS__) {
          renderData(window.__SKALITH_BENCHMARKS__);
        } else {
          document.getElementById("hw-note").textContent =
            "Open via GitHub Pages or a local HTTP server (python3 -m http.server -d site) to load site/data/benchmarks.json (" + err.message + ").";
        }
      });
  }

  // --- Floating Back-to-Top / Home button ---
  const backToTopBtn = document.getElementById("back-to-top");
  if (backToTopBtn) {
    const toggleBackToTop = () => {
      backToTopBtn.classList.toggle("visible", window.scrollY > 320);
    };
    window.addEventListener("scroll", toggleBackToTop, { passive: true });
    toggleBackToTop();
    backToTopBtn.addEventListener("click", () => {
      window.scrollTo({ top: 0, behavior: "smooth" });
    });
  }
})();
