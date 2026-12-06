(function (root, factory) {
  const api = factory();
  if (typeof window !== "undefined") {
    window.StudioExportEngine = api;
  }
  if (typeof module !== "undefined" && module.exports) {
    module.exports = api;
  }
})(typeof globalThis !== "undefined" ? globalThis : this, function () {
  "use strict";

  const DEFAULT_EPISTEMIC_LINE =
    "Provisional (0/18 communication jobs promoted) — local descriptive self-practice output only until independent human reviewer, learner pilot, and blinded listener outcome gates close.";

  function escHtml(str) {
    return String(str ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function isoNow() {
    return new Date().toISOString();
  }

  function fmtSigned(n) {
    if (typeof n !== "number" || !Number.isFinite(n)) return "0";
    return n > 0 ? `+${n}` : `${n}`;
  }

  // =========================================================================
  // 1. SPEECH DIAGNOSTIC EXPORTS
  // =========================================================================
  function formatSpeechDiagnosticMarkdown(diagResult) {
    const res = diagResult || {};
    const arena = res.arena || { label: "All 6 Arenas (585-Transcript Median)", transcript_count: 585 };
    const metrics = res.metrics || {};
    const benchmarks = Array.isArray(res.benchmarks) ? res.benchmarks : [];
    const topArch = res.topArchetype || null;
    const runnerArch = res.runnerUpArchetype || null;
    const topPbs = Array.isArray(res.topPlaybooks) ? res.topPlaybooks : [];
    const weakest = res.weakestSection || null;
    const boundary = res.claim_boundary || DEFAULT_EPISTEMIC_LINE;

    const lines = [
      `# Personal Speech Diagnostic Report — ${arena.label}`,
      "",
      `- **Generated:** ${isoNow()}`,
      `- **Target Arena Benchmark:** ${arena.label} (${arena.transcript_count || 585} transcripts)`,
      `- **Analyzed Length:** ${metrics.word_count ?? 0} words · ${metrics.sentence_count ?? 0} sentences · BLUF Opening Score: ${metrics.bluf_opening_score ?? 0}/100`,
      "",
      `> **Epistemic Status:** Provisional (0/18 communication jobs promoted) — ${boundary}`,
      "",
      "## 1. Arena Benchmark Comparison (6 Metrics)",
      "",
      "| Metric | Your Score | 585-Transcript Median | Delta | Status |",
      "|---|---:|---:|---:|---|",
      ...benchmarks.map(
        (b) =>
          `| ${b.label} | ${b.userValue} ${b.unit || ""} | ${b.benchmarkValue} ${b.unit || ""} | ${b.deltaText || "—"} | ${String(b.status || "").toUpperCase()} |`
      ),
      "",
      "## 2. Closest Master Speaker Archetype (Provisional)",
      "",
    ];

    if (topArch) {
      lines.push(
        `- **Primary Match:** ${topArch.name || topArch.label || topArch.id} (${topArch.similarity_pct ?? topArch.similarityPct ?? "—"}% similarity) — ${topArch.tagline || topArch.summary || ""}`
      );
    } else {
      lines.push("- **Primary Match:** Not available.");
    }
    if (runnerArch) {
      lines.push(
        `- **Runner-Up:** ${runnerArch.name || runnerArch.label || runnerArch.id} (${runnerArch.similarity_pct ?? runnerArch.similarityPct ?? "—"}% similarity)`
      );
    }

    lines.push("", "## 3. Top 3 Playbook Rewrites", "");
    topPbs.forEach((rec, idx) => {
      const pb = rec.playbook || rec;
      lines.push(`### ${idx + 1}. ${pb.name || pb.id}`);
      if (rec.reason) lines.push(`- **Why recommended:** ${rec.reason}`);
      const beats = Array.isArray(pb.beats) ? pb.beats : [];
      if (beats.length) {
        lines.push("- **Beat Sequence:**");
        beats.forEach((b, bi) => {
          lines.push(`  ${bi + 1}. **${b.beat_label || b.label}:** ${b.action || ""} ${b.prosody_cue ? `_(Cue: ${b.prosody_cue})_` : ""}`);
        });
      }
      lines.push("");
    });

    if (weakest) {
      lines.push("## 4. Highest-Friction Weakest Section for Live Drill", "");
      lines.push(`- **Section:** ${weakest.index} of ${weakest.totalSections} (${weakest.wordCount} words)`);
      if (Array.isArray(weakest.issues) && weakest.issues.length) {
        lines.push(`- **Detected Friction:** ${weakest.issues.join("; ")}`);
      }
      lines.push(`- **Drill Target:** ${weakest.drillPrompt || ""}`);
      lines.push("", `> “${weakest.excerpt || ""}”`, "");
    }

    lines.push("---", "_Exported from Speaking Practice Studio (Provisional · 0/18 communication jobs promoted)._");
    return lines.join("\n") + "\n";
  }

  function formatSpeechDiagnosticPrintHtml(diagResult) {
    const res = diagResult || {};
    const arena = res.arena || { label: "All 6 Arenas (585-Transcript Median)", transcript_count: 585 };
    const metrics = res.metrics || {};
    const benchmarks = Array.isArray(res.benchmarks) ? res.benchmarks : [];
    const topArch = res.topArchetype || null;
    const runnerArch = res.runnerUpArchetype || null;
    const topPbs = Array.isArray(res.topPlaybooks) ? res.topPlaybooks : [];
    const weakest = res.weakestSection || null;
    const boundary = res.claim_boundary || DEFAULT_EPISTEMIC_LINE;

    return `
      <div class="print-doc">
        <header class="print-header">
          <div class="print-badge">Provisional · 0/18 Communication Jobs Promoted</div>
          <h1>Personal Speech Diagnostic Report</h1>
          <p class="print-meta"><strong>Target Arena:</strong> ${escHtml(arena.label)} (${escHtml(arena.transcript_count || 585)} transcripts) · <strong>Words:</strong> ${escHtml(metrics.word_count ?? 0)} · <strong>BLUF Opening:</strong> ${escHtml(metrics.bluf_opening_score ?? 0)}/100 · <strong>Generated:</strong> ${escHtml(isoNow())}</p>
          <p class="print-boundary">${escHtml(boundary)}</p>
        </header>

        <section class="print-section print-card">
          <h2>1. Arena Benchmark Comparison</h2>
          <table class="print-table">
            <thead>
              <tr><th>Metric</th><th>Your Score</th><th>585-Transcript Median</th><th>Delta</th><th>Status</th></tr>
            </thead>
            <tbody>
              ${benchmarks
                .map(
                  (b) => `
                  <tr>
                    <td>${escHtml(b.label)}</td>
                    <td>${escHtml(b.userValue)} ${escHtml(b.unit || "")}</td>
                    <td>${escHtml(b.benchmarkValue)} ${escHtml(b.unit || "")}</td>
                    <td>${escHtml(b.deltaText || "—")}</td>
                    <td><strong>${escHtml(String(b.status || "").toUpperCase())}</strong></td>
                  </tr>`
                )
                .join("")}
            </tbody>
          </table>
        </section>

        <section class="print-section print-card">
          <h2>2. Closest Master Speaker Archetype</h2>
          <p><strong>Primary Match:</strong> ${escHtml(topArch ? topArch.name || topArch.label || topArch.id : "N/A")} ${topArch ? `(${escHtml(topArch.similarity_pct ?? topArch.similarityPct ?? "—")}%)` : ""}</p>
          ${topArch && (topArch.tagline || topArch.summary) ? `<p>${escHtml(topArch.tagline || topArch.summary)}</p>` : ""}
          ${runnerArch ? `<p><strong>Runner-Up:</strong> ${escHtml(runnerArch.name || runnerArch.label || runnerArch.id)} (${escHtml(runnerArch.similarity_pct ?? runnerArch.similarityPct ?? "—")}%)</p>` : ""}
        </section>

        <section class="print-section print-card">
          <h2>3. Top 3 Playbook Rewrites</h2>
          <div class="print-grid">
            ${topPbs
              .map((rec, idx) => {
                const pb = rec.playbook || rec;
                const beats = Array.isArray(pb.beats) ? pb.beats : [];
                return `
                  <div class="print-subcard">
                    <h3>${idx + 1}. ${escHtml(pb.name || pb.id)}</h3>
                    ${rec.reason ? `<p>${escHtml(rec.reason)}</p>` : ""}
                    <ol>
                      ${beats.map((b) => `<li><strong>${escHtml(b.beat_label || b.label)}:</strong> ${escHtml(b.action || "")}</li>`).join("")}
                    </ol>
                  </div>`;
              })
              .join("")}
          </div>
        </section>

        ${
          weakest
            ? `
          <section class="print-section print-card">
            <h2>4. Highest-Friction Weakest Section (Section ${escHtml(weakest.index)} of ${escHtml(weakest.totalSections)})</h2>
            <blockquote class="print-quote">“${escHtml(weakest.excerpt || "")}”</blockquote>
            <p><strong>Drill Target:</strong> ${escHtml(weakest.drillPrompt || "")}</p>
          </section>`
            : ""
        }

        <footer class="print-footer">
          Speaking Practice Studio · Provisional (0/18 communication jobs promoted) · Local self-practice report.
        </footer>
      </div>`;
  }

  // =========================================================================
  // 2. SPARRING REPLAY EXPORTS
  // =========================================================================
  function formatSparringReplayMarkdown(replayPayload) {
    const p = replayPayload || {};
    const persona = p.persona || { label: "Sparring Persona", engine: "" };
    const r1 = p.r1 || {};
    const rLast = p.rLast || {};
    const lastRoundNum = p.lastRoundNum || 3;
    const gateDelta = p.gateDelta ?? (rLast.passed || 0) - (r1.passed || 0);
    const wcDelta = p.wcDelta ?? (rLast.wc || 0) - (r1.wc || 0);
    const fillerDelta = p.fillerDelta ?? (rLast.fillers || 0) - (r1.fillers || 0);

    const r1Map = new Map((r1.checks || []).map((c) => [c.id, c]));
    const gateRows = (rLast.checks || []).map((c) => {
      const prev = r1Map.get(c.id);
      return `| ${c.label} | ${prev && prev.pass ? "PASS" : "FAIL"} | ${c.pass ? "PASS" : "FAIL"} |`;
    });

    const lines = [
      `# Sparring Gauntlet Delta Replay — ${persona.label}`,
      "",
      `- **Generated:** ${isoNow()}`,
      `- **Persona:** ${persona.label}`,
      persona.engine ? `- **Master Engine:** ${persona.engine}` : "",
      `- **Rounds Compared:** Round 1 vs. Round ${lastRoundNum}`,
      "",
      `> **Epistemic Status:** Provisional (0/18 communication jobs promoted) — Local deterministic self-practice delta only; not effectiveness proof.`,
      "",
      "## 1. Round 1 vs. Final Round Metrics",
      "",
      "| Metric | Round 1 | Round " + lastRoundNum + " | Delta |",
      "|---|---:|---:|---:|",
      `| Gate Score | ${r1.passed ?? 0}/${r1.total ?? 0} | ${rLast.passed ?? 0}/${rLast.total ?? 0} | ${fmtSigned(gateDelta)} |`,
      `| Word Count | ${r1.wc ?? 0}w | ${rLast.wc ?? 0}w | ${fmtSigned(wcDelta)}w |`,
      `| Hedges & Fillers | ${r1.fillers ?? 0} | ${rLast.fillers ?? 0} | ${fmtSigned(fillerDelta)} |`,
    ].filter((x) => x !== "");

    if (r1.acoustic || rLast.acoustic) {
      const wpm1 = r1.cadence && r1.cadence.estimatedWpm != null ? `${r1.cadence.estimatedWpm} WPM` : "—";
      const wpmL = rLast.cadence && rLast.cadence.estimatedWpm != null ? `${rLast.cadence.estimatedWpm} WPM` : "—";
      const p1 = r1.acoustic && r1.acoustic.openingPauseSec != null ? `${r1.acoustic.openingPauseSec.toFixed(2)}s` : "—";
      const pL = rLast.acoustic && rLast.acoustic.openingPauseSec != null ? `${rLast.acoustic.openingPauseSec.toFixed(2)}s` : "—";
      lines.push(`| Estimated Cadence | ${wpm1} | ${wpmL} | — |`);
      lines.push(`| Opening Pause | ${p1} | ${pL} | — |`);
    }

    lines.push(
      "",
      "## 2. Gate-by-Gate Transitions",
      "",
      "| Gate | Round 1 | Round " + lastRoundNum + " |",
      "|---|---|---|",
      ...gateRows,
      "",
      `## 3. Round 1 Verbatim (${r1.passed ?? 0}/${r1.total ?? 0} · ${r1.wc ?? 0}w · ${r1.fillers ?? 0} hedges)`,
      "",
      `> “${r1.responseText || ""}”`,
      "",
      `## 4. Round ${lastRoundNum} Verbatim (${rLast.passed ?? 0}/${rLast.total ?? 0} · ${rLast.wc ?? 0}w · ${rLast.fillers ?? 0} hedges)`,
      "",
      `> “${rLast.responseText || ""}”`,
      "",
      "---",
      "_Exported from Speaking Practice Studio (Provisional · 0/18 communication jobs promoted)._"
    );

    return lines.join("\n") + "\n";
  }

  function formatSparringReplayPrintHtml(replayPayload) {
    const p = replayPayload || {};
    const persona = p.persona || { label: "Sparring Persona", engine: "" };
    const r1 = p.r1 || {};
    const rLast = p.rLast || {};
    const lastRoundNum = p.lastRoundNum || 3;
    const gateDelta = p.gateDelta ?? (rLast.passed || 0) - (r1.passed || 0);
    const wcDelta = p.wcDelta ?? (rLast.wc || 0) - (r1.wc || 0);
    const fillerDelta = p.fillerDelta ?? (rLast.fillers || 0) - (r1.fillers || 0);

    const r1Map = new Map((r1.checks || []).map((c) => [c.id, c]));
    const gateRows = (rLast.checks || [])
      .map((c) => {
        const prev = r1Map.get(c.id);
        return `<tr><td>${escHtml(c.label)}</td><td>${prev && prev.pass ? "PASS" : "FAIL"}</td><td><strong>${c.pass ? "PASS" : "FAIL"}</strong></td></tr>`;
      })
      .join("");

    return `
      <div class="print-doc">
        <header class="print-header">
          <div class="print-badge">Provisional · 0/18 Communication Jobs Promoted</div>
          <h1>Sparring Gauntlet Delta Replay — ${escHtml(persona.label)}</h1>
          <p class="print-meta">${persona.engine ? `<strong>Engine:</strong> ${escHtml(persona.engine)} · ` : ""}<strong>Comparison:</strong> Round 1 vs. Round ${escHtml(lastRoundNum)} · <strong>Generated:</strong> ${escHtml(isoNow())}</p>
          <p class="print-boundary">Provisional (0/18 communication jobs promoted) — Local deterministic self-practice delta only; not effectiveness proof.</p>
        </header>

        <section class="print-section print-card">
          <h2>1. Round 1 vs. Round ${escHtml(lastRoundNum)} Summary</h2>
          <table class="print-table">
            <thead><tr><th>Metric</th><th>Round 1</th><th>Round ${escHtml(lastRoundNum)}</th><th>Delta</th></tr></thead>
            <tbody>
              <tr><td>Gate Score</td><td>${escHtml(r1.passed ?? 0)}/${escHtml(r1.total ?? 0)}</td><td>${escHtml(rLast.passed ?? 0)}/${escHtml(rLast.total ?? 0)}</td><td>${escHtml(fmtSigned(gateDelta))}</td></tr>
              <tr><td>Word Count</td><td>${escHtml(r1.wc ?? 0)}w</td><td>${escHtml(rLast.wc ?? 0)}w</td><td>${escHtml(fmtSigned(wcDelta))}w</td></tr>
              <tr><td>Hedges &amp; Fillers</td><td>${escHtml(r1.fillers ?? 0)}</td><td>${escHtml(rLast.fillers ?? 0)}</td><td>${escHtml(fmtSigned(fillerDelta))}</td></tr>
            </tbody>
          </table>
        </section>

        <section class="print-section print-card">
          <h2>2. Gate-by-Gate Transitions</h2>
          <table class="print-table">
            <thead><tr><th>Gate</th><th>Round 1</th><th>Round ${escHtml(lastRoundNum)}</th></tr></thead>
            <tbody>${gateRows}</tbody>
          </table>
        </section>

        <section class="print-section print-card">
          <h2>3. Verbatim Transcripts</h2>
          <div class="print-grid">
            <div class="print-subcard">
              <h3>Round 1 (${escHtml(r1.passed ?? 0)}/${escHtml(r1.total ?? 0)} · ${escHtml(r1.wc ?? 0)}w)</h3>
              <blockquote class="print-quote">“${escHtml(r1.responseText || "")}”</blockquote>
            </div>
            <div class="print-subcard">
              <h3>Round ${escHtml(lastRoundNum)} (${escHtml(rLast.passed ?? 0)}/${escHtml(rLast.total ?? 0)} · ${escHtml(rLast.wc ?? 0)}w)</h3>
              <blockquote class="print-quote">“${escHtml(rLast.responseText || "")}”</blockquote>
            </div>
          </div>
        </section>

        <footer class="print-footer">
          Speaking Practice Studio · Provisional (0/18 communication jobs promoted) · Local self-practice delta replay.
        </footer>
      </div>`;
  }

  // =========================================================================
  // 3. WAR-ROOM BRIEF EXPORTS
  // =========================================================================
  function formatWarRoomBriefMarkdown(brief) {
    const b = brief || {};
    const beats = Array.isArray(b.opening_beats) ? b.opening_beats : [];
    const traps = Array.isArray(b.expected_traps) ? b.expected_traps : [];
    const cad = b.cadence_guidance || {};
    const boundary = b.claim_boundary || DEFAULT_EPISTEMIC_LINE;

    const lines = [
      `# 1-Page Pre-Event War-Room Brief — ${b.event_label || "High-Stakes Event"}`,
      "",
      `- **Generated:** ${b.generated_at || isoNow()}`,
      `- **Event Type:** ${b.event_label || b.event_type || "—"} (Arena: ${b.arena_label || b.arena_id || "—"})`,
      `- **Target Communication Job:** ${b.job_label || b.canonical_job || "—"}`,
      `- **Audience:** ${b.audience || "—"}`,
      `- **Topic & Stakes:** ${b.topic_stakes || "—"}`,
      "",
      `> **Epistemic Status:** Provisional (0/18 communication jobs promoted) — ${boundary}`,
      "",
      "## 1. Opening 3 Beats",
      "",
      ...beats.flatMap((beat) => [
        `### Beat ${beat.beat_number}: ${beat.beat_name}`,
        `- **Purpose:** ${beat.purpose}`,
        `- **Draft Cue:** ${beat.script_cue}`,
        `- **Delivery Cue:** ${beat.delivery_cue}`,
        "",
      ]),
      "## 2. Top 3 Expected Traps + Two-Track Counters",
      "",
      ...traps.flatMap((t) => [
        `### Trap ${t.trap_number}: ${t.trap_name}`,
        `- **Attacker Pattern:** ${t.attacker_pattern}`,
        `- **${t.track_a_label || "Track A"}:** ${t.track_a_script}`,
        `- **${t.track_b_label || "Track B"}:** ${t.track_b_script}`,
        `- **Combined Two-Track Counter:** ${t.two_track_counter}`,
        "",
      ]),
      "## 3. Target Cadence & Arena Signatures",
      "",
      `- **Target WPM Band:** ${cad.wpm_band || "—"}`,
      `- **Opening Pause:** ${cad.opening_pause || "—"}`,
      `- **Deliberate Pause Cadence:** ${cad.pause_cadence || "—"}`,
      `- **Arena Sentence Target:** ${cad.sentence_target || "—"}`,
      `- **Concrete Anchor Target:** ${cad.anchor_target || "—"}`,
      `- **Acoustic Boundary:** ${cad.acoustic_boundary || "—"}`,
      "",
      "## 4. Non-Fit Warning",
      "",
      b.non_fit_warning || "Preserve audience trust; adapt if the room shifts to collaborative discovery.",
      "",
      "---",
      "_Exported from Speaking Practice Studio (Provisional · 0/18 communication jobs promoted)._",
    ];

    return lines.join("\n") + "\n";
  }

  function formatWarRoomBriefPrintHtml(brief) {
    const b = brief || {};
    const beats = Array.isArray(b.opening_beats) ? b.opening_beats : [];
    const traps = Array.isArray(b.expected_traps) ? b.expected_traps : [];
    const cad = b.cadence_guidance || {};
    const boundary = b.claim_boundary || DEFAULT_EPISTEMIC_LINE;

    return `
      <div class="print-doc">
        <header class="print-header">
          <div class="print-badge">Provisional · 0/18 Communication Jobs Promoted</div>
          <h1>1-Page Pre-Event War-Room Brief: ${escHtml(b.event_label || "High-Stakes Event")}</h1>
          <p class="print-meta"><strong>Audience:</strong> ${escHtml(b.audience || "—")} · <strong>Job:</strong> ${escHtml(b.job_label || b.canonical_job || "—")} · <strong>Generated:</strong> ${escHtml(b.generated_at || isoNow())}</p>
          <p class="print-meta"><strong>Topic &amp; Stakes:</strong> ${escHtml(b.topic_stakes || "—")}</p>
          <p class="print-boundary">${escHtml(boundary)}</p>
        </header>

        <section class="print-section print-card">
          <h2>1. Opening 3 Beats</h2>
          <div class="print-grid">
            ${beats
              .map(
                (beat) => `
                <div class="print-subcard">
                  <h3>Beat ${escHtml(beat.beat_number)}: ${escHtml(beat.beat_name)}</h3>
                  <p><strong>Script Cue:</strong> ${escHtml(beat.script_cue)}</p>
                  <p><strong>Delivery:</strong> ${escHtml(beat.delivery_cue)}</p>
                </div>`
              )
              .join("")}
          </div>
        </section>

        <section class="print-section print-card">
          <h2>2. Top 3 Expected Traps + Two-Track Counters</h2>
          <div class="print-grid">
            ${traps
              .map(
                (t) => `
                <div class="print-subcard">
                  <h3>Trap ${escHtml(t.trap_number)}: ${escHtml(t.trap_name)}</h3>
                  <p><strong>Pattern:</strong> ${escHtml(t.attacker_pattern)}</p>
                  <p><strong>${escHtml(t.track_a_label || "Track A")}:</strong> ${escHtml(t.track_a_script)}</p>
                  <p><strong>${escHtml(t.track_b_label || "Track B")}:</strong> ${escHtml(t.track_b_script)}</p>
                </div>`
              )
              .join("")}
          </div>
        </section>

        <section class="print-section print-card">
          <h2>3. Target Cadence &amp; Non-Fit Boundary</h2>
          <table class="print-table">
            <tbody>
              <tr><th>WPM Band</th><td>${escHtml(cad.wpm_band || "—")}</td><th>Opening Pause</th><td>${escHtml(cad.opening_pause || "—")}</td></tr>
              <tr><th>Pause Cadence</th><td>${escHtml(cad.pause_cadence || "—")}</td><th>Sentence Target</th><td>${escHtml(cad.sentence_target || "—")}</td></tr>
              <tr><th>Anchor Target</th><td colspan="3">${escHtml(cad.anchor_target || "—")}</td></tr>
            </tbody>
          </table>
          <p style="margin-top:8px"><strong>Non-Fit Warning:</strong> ${escHtml(b.non_fit_warning || "")}</p>
        </section>

        <footer class="print-footer">
          Speaking Practice Studio · Provisional (0/18 communication jobs promoted) · 1-Page Pre-Event War-Room Brief.
        </footer>
      </div>`;
  }

  // =========================================================================
  // 4. EXPORT ACTIONS (DOWNLOAD, CLIPBOARD, PRINT SHEET)
  // =========================================================================
  function downloadMarkdown(filename, mdText) {
    if (typeof document === "undefined" || typeof Blob === "undefined") return false;
    const safeName = filename && filename.endsWith(".md") ? filename : `${filename || "studio-export"}.md`;
    const blob = new Blob([String(mdText || "")], { type: "text/markdown;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = safeName;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
    return true;
  }

  async function copyMarkdown(mdText) {
    if (typeof navigator === "undefined" || !navigator.clipboard || !navigator.clipboard.writeText) {
      return false;
    }
    try {
      await navigator.clipboard.writeText(String(mdText || ""));
      return true;
    } catch {
      return false;
    }
  }

  function printReport(htmlContent) {
    if (typeof document === "undefined" || typeof window === "undefined") return false;
    const sheet = document.getElementById("studio-print-sheet");
    if (!sheet) return false;
    sheet.innerHTML = String(htmlContent || "");
    sheet.setAttribute("aria-hidden", "false");
    if (typeof window.print === "function") {
      window.print();
    }
    return true;
  }

  return {
    formatSpeechDiagnosticMarkdown: formatSpeechDiagnosticMarkdown,
    formatSpeechDiagnosticPrintHtml: formatSpeechDiagnosticPrintHtml,
    formatSparringReplayMarkdown: formatSparringReplayMarkdown,
    formatSparringReplayPrintHtml: formatSparringReplayPrintHtml,
    formatWarRoomBriefMarkdown: formatWarRoomBriefMarkdown,
    formatWarRoomBriefPrintHtml: formatWarRoomBriefPrintHtml,
    downloadMarkdown: downloadMarkdown,
    copyMarkdown: copyMarkdown,
    printReport: printReport,
  };
});
