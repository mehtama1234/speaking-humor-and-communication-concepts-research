(function (root, factory) {
  const api = factory();
  if (typeof window !== "undefined") {
    window.MasteryTracker = api;
    window.MasteryTrackerEngine = api;
  }
  if (typeof module !== "undefined" && module.exports) {
    module.exports = api;
  }
})(typeof globalThis !== "undefined" ? globalThis : this, function () {
  "use strict";

  const CLAIM_BOUNDARY =
    "Provisional local self-practice telemetry (0/18 communication jobs promoted). Reflects your logged Studio reps, drills, red-team scans, and masterclass steps only — never validated persuasion or outcome proof.";

  const CANONICAL_ENGINES = [
    {
      id: "attention_predictive_control",
      label: "Attention & Predictive Control",
      shortLabel: "Attention",
      approaches: [1, 2, 3, 4, 5, 11],
      recommendedTab: "practice",
      actionHint: "Acoustic Mirror & Opening Pause Drill",
    },
    {
      id: "frame_reality_control",
      label: "Frame & Reality Control",
      shortLabel: "Framing",
      approaches: [6, 7, 8, 9, 10, 12],
      recommendedTab: "diagnose",
      actionHint: "Speech Diagnostic & War-Room Brief",
    },
    {
      id: "adversarial_interrogation",
      label: "Adversarial Pressure & Interrogation",
      shortLabel: "Adversarial",
      approaches: [13, 14, 15, 16, 17, 18],
      recommendedTab: "practice",
      actionHint: "Red-Team Scan + 5-Round Live Sparring",
    },
    {
      id: "emotional_transport_elevation",
      label: "Emotional Transport & Moral Elevation",
      shortLabel: "Elevation",
      approaches: [19, 20, 21, 22, 23],
      recommendedTab: "library",
      actionHint: "Masterclass Step-Through & Listener Check",
    },
    {
      id: "humor_status_recovery",
      label: "Humor, Status & Room Recovery",
      shortLabel: "Recovery",
      approaches: [24, 25, 26, 27],
      recommendedTab: "missions",
      actionHint: "Live Field Mission & Status Recovery Rep",
    },
  ];

  function clamp(val, min, max) {
    return Math.max(min, Math.min(max, val));
  }

  function mapApproachToEngine(approachNum) {
    const num = Number(approachNum);
    for (const eng of CANONICAL_ENGINES) {
      if (eng.approaches.includes(num)) return eng.id;
    }
    return "frame_reality_control";
  }

  function mapMasterclassToEngine(mcId) {
    const id = String(mcId || "").toLowerCase();
    if (id.includes("scotus") || id.includes("congress") || id.includes("hearing") || id.includes("debate")) {
      return "adversarial_interrogation";
    }
    if (id.includes("keynote") || id.includes("miller") || id.includes("speech")) {
      return "emotional_transport_elevation";
    }
    if (id.includes("humor") || id.includes("standup") || id.includes("comedy")) {
      return "humor_status_recovery";
    }
    return "frame_reality_control";
  }

  function computeMasteryProfile(store, DATA) {
    const safeStore = store && typeof store === "object" ? store : {};
    const archEngines =
      (DATA && DATA.master_architecture && Array.isArray(DATA.master_architecture.engines)
        ? DATA.master_architecture.engines
        : []) || [];
    const labelById = {};
    archEngines.forEach((e) => {
      if (e && e.id && e.name) labelById[e.id] = e.name;
    });

    const buckets = {};
    CANONICAL_ENGINES.forEach((eng) => {
      buckets[eng.id] = {
        id: eng.id,
        label: labelById[eng.id] || eng.label,
        shortLabel: eng.shortLabel,
        recommendedTab: eng.recommendedTab,
        actionHint: eng.actionHint,
        points: 0,
        signals: {
          practice_reps: 0,
          sparring_reps: 0,
          acoustic_takes: 0,
          diagnostics: 0,
          red_team_runs: 0,
          war_room_briefs: 0,
          masterclass_beats: 0,
          listener_checks: 0,
          missions_and_plan: 0,
        },
      };
    });

    // 1. Practice records (drills, sparring, acoustic takes)
    const practiceRecords = Array.isArray(safeStore.practiceRecords) ? safeStore.practiceRecords : [];
    practiceRecords.forEach((rec) => {
      if (!rec || typeof rec !== "object") return;
      const engId =
        rec.modality === "adversarial_sparring"
          ? "adversarial_interrogation"
          : mapApproachToEngine(rec.approach_number);
      const b = buckets[engId] || buckets.frame_reality_control;
      b.signals.practice_reps += 1;
      b.points += 14;
      if (rec.modality === "adversarial_sparring") {
        b.signals.sparring_reps += 1;
        b.points += 8;
      }
      if (rec.acoustic_observation) {
        buckets.attention_predictive_control.signals.acoustic_takes += 1;
        buckets.attention_predictive_control.points += 10;
      }
    });

    // 2. Speech Diagnostics -> Engine 1 (Attention/cadence) + Engine 2 (Frame/evidence)
    const diagnostics = Array.isArray(safeStore.speechDiagnostics) ? safeStore.speechDiagnostics : [];
    diagnostics.forEach(() => {
      buckets.attention_predictive_control.signals.diagnostics += 1;
      buckets.attention_predictive_control.points += 10;
      buckets.frame_reality_control.signals.diagnostics += 1;
      buckets.frame_reality_control.points += 12;
    });

    // 3. Red-Team Runs -> Engine 2 (Framing) + Engine 3 (Adversarial)
    const redTeamRuns = Array.isArray(safeStore.redTeamRuns) ? safeStore.redTeamRuns : [];
    redTeamRuns.forEach(() => {
      buckets.frame_reality_control.signals.red_team_runs += 1;
      buckets.frame_reality_control.points += 10;
      buckets.adversarial_interrogation.signals.red_team_runs += 1;
      buckets.adversarial_interrogation.points += 16;
    });

    // 4. War-Room Briefs -> Engine 2 (Framing) + Engine 3 (Adversarial)
    const warRoomBriefs = Array.isArray(safeStore.warRoomBriefs) ? safeStore.warRoomBriefs : [];
    warRoomBriefs.forEach(() => {
      buckets.frame_reality_control.signals.war_room_briefs += 1;
      buckets.frame_reality_control.points += 10;
      buckets.adversarial_interrogation.signals.war_room_briefs += 1;
      buckets.adversarial_interrogation.points += 6;
    });

    // 5. Masterclass Progress
    const mcProg =
      safeStore.masterclassProgress && typeof safeStore.masterclassProgress === "object"
        ? safeStore.masterclassProgress
        : {};
    Object.entries(mcProg).forEach(([mcId, prog]) => {
      if (!prog || typeof prog !== "object") return;
      const answered = Number(prog.answered) || 0;
      const correct = Number(prog.correct) || 0;
      if (answered <= 0) return;
      const engId = mapMasterclassToEngine(mcId);
      const b = buckets[engId] || buckets.frame_reality_control;
      b.signals.masterclass_beats += answered;
      b.points += answered * 5 + correct * 3;
    });

    // 6. Listener Checks -> mapped approach engine + Engine 4 (Emotional Transport / Listener resonance)
    const listenerChecks = Array.isArray(safeStore.listenerChecks) ? safeStore.listenerChecks : [];
    listenerChecks.forEach((chk) => {
      if (!chk || typeof chk !== "object") return;
      const engId = mapApproachToEngine(chk.approach_number);
      const bonus = chk.alignment === "aligned" ? 16 : 10;
      const b = buckets[engId] || buckets.emotional_transport_elevation;
      b.signals.listener_checks += 1;
      b.points += bonus;
      if (engId !== "emotional_transport_elevation") {
        buckets.emotional_transport_elevation.signals.listener_checks += 1;
        buckets.emotional_transport_elevation.points += 8;
      }
    });

    // 7. Completed Missions, Sprint Actions, Deconstructions, Custom Sparring
    const completedMissions = Object.values(safeStore.completedMissions || {}).filter(Boolean).length;
    if (completedMissions > 0) {
      buckets.humor_status_recovery.signals.missions_and_plan += completedMissions;
      buckets.humor_status_recovery.points += completedMissions * 12;
      buckets.emotional_transport_elevation.signals.missions_and_plan += completedMissions;
      buckets.emotional_transport_elevation.points += completedMissions * 6;
    }

    const completedSprint = Object.values(safeStore.completedSprintActions || {}).filter(Boolean).length;
    if (completedSprint > 0) {
      const perEngine = completedSprint * 3;
      CANONICAL_ENGINES.forEach((eng) => {
        buckets[eng.id].signals.missions_and_plan += completedSprint;
        buckets[eng.id].points += perEngine;
      });
    }

    const deconstructions = Array.isArray(safeStore.deconstructions) ? safeStore.deconstructions : [];
    if (deconstructions.length > 0) {
      buckets.emotional_transport_elevation.points += deconstructions.length * 10;
      buckets.humor_status_recovery.points += deconstructions.length * 8;
    }

    const customScenarios = Array.isArray(safeStore.customSparringScenarios)
      ? safeStore.customSparringScenarios
      : [];
    if (customScenarios.length > 0) {
      buckets.adversarial_interrogation.points += Math.min(20, customScenarios.length * 6);
    }

    // 8. 14-Day Mastery Plan checkoffs
    const planChecks =
      safeStore.masteryPlanChecks && typeof safeStore.masteryPlanChecks === "object"
        ? safeStore.masteryPlanChecks
        : {};
    const checkedPlanDays = Object.entries(planChecks).filter(([, v]) => Boolean(v));
    checkedPlanDays.forEach(([key]) => {
      const m = /^day_(\d+)$/.exec(key);
      const dayNum = Math.max(1, m && Number.isFinite(Number(m[1])) ? Number(m[1]) : 1);
      const eng = CANONICAL_ENGINES[(dayNum - 1) % CANONICAL_ENGINES.length];
      buckets[eng.id].signals.missions_and_plan += 1;
      buckets[eng.id].points += 7;
    });

    const engines = CANONICAL_ENGINES.map((eng) => {
      const b = buckets[eng.id];
      const score = clamp(Math.round(b.points), 0, 100);
      const totalSignals = Object.values(b.signals).reduce((s, n) => s + n, 0);
      let band = "Unstarted";
      if (score >= 70) band = "Active Practice";
      else if (score >= 35) band = "Building";
      else if (score > 0) band = "Early Reps";
      return {
        id: b.id,
        label: b.label,
        shortLabel: b.shortLabel,
        score,
        band,
        totalSignals,
        signals: b.signals,
        recommendedTab: b.recommendedTab,
        actionHint: b.actionHint,
      };
    });

    const sortedAsc = engines.slice().sort((a, b) => a.score - b.score);
    const overallReadiness = Math.round(
      engines.reduce((sum, e) => sum + e.score, 0) / Math.max(1, engines.length)
    );
    const totalSignals = engines.reduce((sum, e) => sum + e.totalSignals, 0);

    return {
      epistemic_status: "provisional",
      promoted_jobs: 0,
      total_jobs: 18,
      claim_boundary: CLAIM_BOUNDARY,
      engines,
      overall_readiness: overallReadiness,
      total_signals: totalSignals,
      weakest_engines: sortedAsc.slice(0, 2).map((e) => e.id),
      strongest_engine: sortedAsc[sortedAsc.length - 1]?.id || CANONICAL_ENGINES[0].id,
      checked_plan_days: checkedPlanDays.length,
    };
  }

  function escapeXml(str) {
    return String(str || "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&apos;");
  }

  function renderRadarSvg(profile, options = {}) {
    const engines = (profile && Array.isArray(profile.engines) ? profile.engines : []) || [];
    const width = Number(options.width) || 380;
    const height = Number(options.height) || 320;
    const cx = width / 2;
    const cy = height / 2 + 6;
    const radius = Math.min(width, height) * 0.34;
    const count = engines.length || 5;

    function polar(idx, ratio) {
      const angle = -Math.PI / 2 + (idx * 2 * Math.PI) / count;
      return {
        x: Number((cx + Math.cos(angle) * radius * ratio).toFixed(1)),
        y: Number((cy + Math.sin(angle) * radius * ratio).toFixed(1)),
      };
    }

    const ringRatios = [0.2, 0.4, 0.6, 0.8, 1.0];
    const ringsSvg = ringRatios
      .map((r) => {
        const pts = [];
        for (let i = 0; i < count; i++) {
          const p = polar(i, r);
          pts.push(`${p.x},${p.y}`);
        }
        return `<polygon points="${pts.join(" ")}" fill="${r === 1.0 ? "rgba(24,24,27,0.02)" : "none"}" stroke="#d6cfc2" stroke-width="1" />`;
      })
      .join("");

    const spokesSvg = engines
      .map((_, i) => {
        const outer = polar(i, 1.0);
        return `<line x1="${cx}" y1="${cy}" x2="${outer.x}" y2="${outer.y}" stroke="#d6cfc2" stroke-width="1" />`;
      })
      .join("");

    const dataPts = engines.map((eng, i) => {
      const ratio = clamp((Number(eng.score) || 0) / 100, 0.06, 1.0);
      return polar(i, ratio);
    });
    const dataPolyPoints = dataPts.map((p) => `${p.x},${p.y}`).join(" ");

    const verticesSvg = dataPts
      .map((p, i) => {
        const eng = engines[i];
        return `<circle cx="${p.x}" cy="${p.y}" r="4.5" fill="#1f6e54" stroke="#ffffff" stroke-width="1.5"><title>${escapeXml(eng.label)}: ${eng.score}/100 (provisional)</title></circle>`;
      })
      .join("");

    const labelsSvg = engines
      .map((eng, i) => {
        const p = polar(i, 1.24);
        let anchor = "middle";
        if (p.x < cx - 22) anchor = "end";
        else if (p.x > cx + 22) anchor = "start";
        const dy = p.y < cy - radius * 0.8 ? -4 : p.y > cy + radius * 0.8 ? 12 : 4;
        return `<text x="${p.x}" y="${p.y + dy}" text-anchor="${anchor}" font-size="11" font-weight="600" fill="#18181b">${escapeXml(eng.shortLabel)} (${eng.score})</text>`;
      })
      .join("");

    const ariaLabel = escapeXml(
      `5-Engine Provisional Skill Radar (${engines.map((e) => `${e.shortLabel} ${e.score}`).join(", ")})`
    );
    return `<svg viewBox="0 0 ${width} ${height}" class="mt-radar-svg" role="img" aria-label="${ariaLabel}">
      ${ringsSvg}
      ${spokesSvg}
      <polygon points="${dataPolyPoints}" fill="rgba(31, 110, 84, 0.22)" stroke="#1f6e54" stroke-width="2.2" />
      ${verticesSvg}
      ${labelsSvg}
    </svg>`;
  }

  const ENGINE_DRILL_TEMPLATES = {
    attention_predictive_control: [
      {
        title: "Opening Silence & Cadence Calibration",
        action_type: "Acoustic Mirror Take",
        studio_tab: "practice",
        duration_min: 10,
        description:
          "Record a 30-second opener in Acoustic Mirror, hold a 1.0s opening pause, and compare WPM against your target Arena IQR.",
      },
      {
        title: "Contrastive Pause & Dynamic Spread Rep",
        action_type: "Before/After Audio Compare",
        studio_tab: "practice",
        duration_min: 12,
        description:
          "Record Take 1 (rushed) and Take 2 (2+ deliberate pauses >=0.6s) and log the acoustic delta in Practice Lab.",
      },
      {
        title: "60-Second Opening Hook Diagnostic",
        action_type: "Speech Diagnostic",
        studio_tab: "diagnose",
        duration_min: 10,
        description:
          "Paste your talk opener into the Speech Diagnostic Workbench to trim filler hedges and tighten sentence length.",
      },
    ],
    frame_reality_control: [
      {
        title: "Denominator & Evidence Anchor Audit",
        action_type: "Red-Team My Talk",
        studio_tab: "diagnose",
        duration_min: 12,
        description:
          "Run Red-Team My Talk on your core slide claims and replace every bare percentage or absolute with a baseline and n-size.",
      },
      {
        title: "1-Page Pre-Event War-Room Brief",
        action_type: "War-Room Brief",
        studio_tab: "diagnose",
        duration_min: 15,
        description:
          "Generate a 1-page War-Room Brief for an upcoming Q&A or presentation and save your opening 3 beats.",
      },
      {
        title: "Primary-Source Proof Lookup",
        action_type: "335-Excerpt Proof Finder",
        studio_tab: "library",
        duration_min: 10,
        description:
          "Inspect 3 verbatim excerpts in Proof Finder for premise-separation and evidence-anchoring patterns.",
      },
    ],
    adversarial_interrogation: [
      {
        title: "5-Round Red-Team Sparring Gauntlet",
        action_type: "Live Sparring Arena",
        studio_tab: "practice",
        duration_min: 15,
        description:
          "Scan your talk in Red-Team My Talk, 1-click load all 5 persona attacks into Live Sparring Arena, and complete Rounds 1–5.",
      },
      {
        title: "Interruption & Binary-Lock Recovery",
        action_type: "SCOTUS / Congress Sparring",
        studio_tab: "practice",
        duration_min: 12,
        description:
          "Run the SCOTUS Counsel or Congressional Chair persona with interruption enabled and practice Two-Track counters.",
      },
      {
        title: "Hostile Question Reframe Drill",
        action_type: "Board CFO / Journalist Sparring",
        studio_tab: "practice",
        duration_min: 12,
        description:
          "Deliver a <20-word direct answer before pivoting, then log the sparring round to your local ledger.",
      },
    ],
    emotional_transport_elevation: [
      {
        title: "Primary-Source Masterclass Step-Through",
        action_type: "Interactive Masterclass",
        studio_tab: "library",
        duration_min: 15,
        description:
          "Step through a Miller Center or Keynote Masterclass and predict the structural turn at each beat.",
      },
      {
        title: "2-Minute Listener Restatement Check",
        action_type: "Listener Check",
        studio_tab: "missions",
        duration_min: 8,
        description:
          "Deliver one concrete story beat to a colleague and log their unprompted restatement to check clarity alignment.",
      },
      {
        title: "Concrete Scene vs. Abstract Claim Rewrite",
        action_type: "Talk Architect Beat",
        studio_tab: "practice",
        duration_min: 12,
        description:
          "Replace one abstract paragraph in your talk outline with a time-and-place scene anchored to a single decision.",
      },
    ],
    humor_status_recovery: [
      {
        title: "Live Field Mission: Benign Status Calibration",
        action_type: "Live Mission",
        studio_tab: "missions",
        duration_min: 10,
        description:
          "Complete one Live Field Mission focusing on calm room recovery or low-stakes self-deprecating tension release.",
      },
      {
        title: "Stand-Up & Storytelling Pause-Timing Study",
        action_type: "Acoustic Arena Band",
        studio_tab: "practice",
        duration_min: 10,
        description:
          "Compare a recorded story beat against the Stand-up & Storytelling Arena IQR (115–159 WPM, 9.4–13.5 pauses/min).",
      },
      {
        title: "High-Stakes Room Recovery Deconstruction",
        action_type: "Deconstruction Lab",
        studio_tab: "library",
        duration_min: 12,
        description:
          "Deconstruct one recovery exchange in the Library and note the exact non-fit boundary where humor would backfire.",
      },
    ],
  };

  function build14DayPlan(profile, store, DATA) {
    const prof = profile || computeMasteryProfile(store, DATA);
    const checks =
      store && store.masteryPlanChecks && typeof store.masteryPlanChecks === "object"
        ? store.masteryPlanChecks
        : {};
    const ordered = prof.engines.slice().sort((a, b) => a.score - b.score);
    const weakest1 = ordered[0] || prof.engines[0];
    const weakest2 = ordered[1] || prof.engines[1];
    const mid1 = ordered[2] || prof.engines[2];
    const mid2 = ordered[3] || prof.engines[3];
    const strongest = ordered[4] || prof.engines[4];

    // Weight 8 of 14 days toward the 2 lowest-scoring engines; 5 days rotate remaining 3; Day 14 capstone
    const scheduleEngines = [
      weakest1,
      weakest2,
      weakest1,
      mid1,
      weakest2,
      weakest1,
      mid2,
      weakest2,
      weakest1,
      strongest,
      weakest2,
      mid1,
      mid2,
      weakest1,
    ];

    const usedCount = {};
    const days = scheduleEngines.map((eng, idx) => {
      const day = idx + 1;
      const dayId = `day_${day}`;
      const templates = ENGINE_DRILL_TEMPLATES[eng.id] || ENGINE_DRILL_TEMPLATES.frame_reality_control;
      const count = usedCount[eng.id] || 0;
      usedCount[eng.id] = count + 1;
      const tpl = templates[count % templates.length];
      const isCapstone = day === 14;

      return {
        day,
        id: dayId,
        engine_id: eng.id,
        engine_label: eng.label,
        engine_short: eng.shortLabel,
        priority: eng.id === weakest1.id || eng.id === weakest2.id ? "focus" : "maintain",
        title: isCapstone ? `Capstone Rehearsal · ${eng.shortLabel} + Full Audit` : tpl.title,
        action_type: isCapstone ? "Full Talk + Listener Check" : tpl.action_type,
        studio_tab: isCapstone ? "practice" : tpl.studio_tab,
        duration_min: isCapstone ? 20 : tpl.duration_min,
        description: isCapstone
          ? `Run a complete recorded rehearsal targeting ${eng.label}, compare against your Arena Acoustic IQR, and log a 2-minute Listener Check.`
          : tpl.description,
        checked: Boolean(checks[dayId]),
      };
    });

    const completedCount = days.filter((d) => d.checked).length;

    return {
      epistemic_status: "provisional",
      promoted_jobs: 0,
      total_jobs: 18,
      claim_boundary: CLAIM_BOUNDARY,
      focus_engines: [weakest1.label, weakest2.label],
      completed_days: completedCount,
      total_days: 14,
      days,
    };
  }

  return {
    CLAIM_BOUNDARY,
    CANONICAL_ENGINES,
    computeMasteryProfile,
    renderRadarSvg,
    build14DayPlan,
  };
});
