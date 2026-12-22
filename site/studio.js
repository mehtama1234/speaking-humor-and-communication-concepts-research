(() => {
  "use strict";

  const DATA = window.SPEAKING_STUDIO_DATA;
  if (!DATA) {
    console.error("SPEAKING_STUDIO_DATA missing. Run scripts/build_speaking_studio_bundle.py.");
    return;
  }

  const STORAGE_KEY = "speaking_practice_studio_state_v1";

  const defaultStore = () => ({
    practiceRecords: [],
    listenerChecks: [],
    completedMissions: {},
    completedSprintActions: {},
    checkedPreflight: {},
    talkOutline: { title: "", audience: "", beats: [] },
    customSparringScenarios: [],
    deconstructions: [],
    speechDiagnostics: [],
    warRoomBriefs: [],
    redTeamRuns: [],
    masterclassProgress: {},
    masteryPlanChecks: {},
  });

  function isPlainObject(val) {
    return Boolean(val) && typeof val === "object" && !Array.isArray(val);
  }

  function normalizeStore(raw) {
    const base = defaultStore();
    if (!isPlainObject(raw)) return base;
    const outline = isPlainObject(raw.talkOutline) ? raw.talkOutline : {};
    return {
      practiceRecords: Array.isArray(raw.practiceRecords) ? raw.practiceRecords : [],
      listenerChecks: Array.isArray(raw.listenerChecks) ? raw.listenerChecks : [],
      completedMissions: isPlainObject(raw.completedMissions) ? { ...raw.completedMissions } : {},
      completedSprintActions: isPlainObject(raw.completedSprintActions) ? { ...raw.completedSprintActions } : {},
      checkedPreflight: isPlainObject(raw.checkedPreflight) ? { ...raw.checkedPreflight } : {},
      talkOutline: {
        title: typeof outline.title === "string" ? outline.title : "",
        audience: typeof outline.audience === "string" ? outline.audience : "",
        beats: Array.isArray(outline.beats) ? outline.beats : [],
      },
      customSparringScenarios: Array.isArray(raw.customSparringScenarios) ? raw.customSparringScenarios : [],
      deconstructions: Array.isArray(raw.deconstructions) ? raw.deconstructions : [],
      speechDiagnostics: Array.isArray(raw.speechDiagnostics) ? raw.speechDiagnostics : [],
      warRoomBriefs: Array.isArray(raw.warRoomBriefs) ? raw.warRoomBriefs : [],
      redTeamRuns: Array.isArray(raw.redTeamRuns) ? raw.redTeamRuns : [],
      masterclassProgress: isPlainObject(raw.masterclassProgress) ? { ...raw.masterclassProgress } : {},
      masteryPlanChecks: isPlainObject(raw.masteryPlanChecks) ? { ...raw.masteryPlanChecks } : {},
    };
  }

  function loadStore() {
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      if (!raw) return defaultStore();
      return normalizeStore(JSON.parse(raw));
    } catch {
      return defaultStore();
    }
  }

  let store = loadStore();

  function saveStore() {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(store));
    } catch (err) {
      console.warn("Could not persist studio state:", err);
    }
  }

  function esc(str) {
    return String(str ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function toast(message) {
    const el = document.getElementById("status-toast");
    if (!el) return;
    el.textContent = message;
    el.classList.add("is-visible");
    clearTimeout(toast._timer);
    toast._timer = setTimeout(() => el.classList.remove("is-visible"), 2600);
  }

  // Lookup maps
  const approachByNum = new Map(DATA.approaches.map((a) => [a.number, a]));
  const jobByKey = new Map(DATA.communication_jobs.map((j) => [j.canonical_job, j]));
  const curriculumBySlug = new Map(DATA.curricula.map((c) => [c.slug, c]));
  const patternById = new Map((DATA.presentation_patterns || []).map((p) => [p.pattern_id, p]));
  const triadById = new Map((DATA.compound_triads || []).map((t) => [t.triad_id, t]));
  const conceptBySlug = new Map((DATA.style_concepts || []).map((c) => [c.slug, c]));
  const familyById = new Map(DATA.prompt_families.map((f) => [f.id, f]));
  const checklistById = new Map(DATA.preflight_checklists.map((c) => [c.id, c]));

  // Epistemic header summary & dynamic View 6 promotion stat binding
  const promoSummary = (DATA.promotion_status && DATA.promotion_status.summary) || {};
  const promotedJobsCount =
    typeof promoSummary.promoted_jobs === "number"
      ? promoSummary.promoted_jobs
      : (DATA.counts.promoted_jobs ?? 0);
  const totalJobsCount =
    typeof promoSummary.total_jobs === "number"
      ? promoSummary.total_jobs
      : (DATA.counts.communication_jobs ?? 18);

  const epistemicSummary = document.getElementById("epistemic-summary");
  if (epistemicSummary) {
    const primaryCount = DATA.counts.primary_adversarial_transcripts ?? 105;
    const archetypeCount = DATA.counts.speaker_archetypes ?? 8;
    const masterclassCount = DATA.counts.masterclasses ?? (DATA.masterclass_case_studies?.masterclasses?.length || 8);
    const evidenceCount = DATA.counts.evidence_search_excerpts ?? (DATA.evidence_search_index?.excerpts?.length || 0);
    epistemicSummary.textContent =
      `${DATA.counts.approaches} moves · ${DATA.counts.presentation_patterns} themes/subthemes · ` +
      `${DATA.counts.compound_triads} sequences · ${DATA.counts.style_concepts} style concepts · ` +
      `${primaryCount} primary transcripts · ${archetypeCount} archetypes · ` +
      `${masterclassCount} masterclasses · ${evidenceCount} verified proofs · ` +
      `${DATA.counts.communication_jobs} jobs (${promotedJobsCount}/${totalJobsCount} promoted) · ` +
      `${DATA.counts.curricula} curricula.`;
  }

  const validationPromotedStat = document.getElementById("validation-promoted-stat");
  if (validationPromotedStat) {
    validationPromotedStat.textContent = `${promotedJobsCount} / ${totalJobsCount}`;
  }

  // =========================================================================
  // NAVIGATION TABS
  // =========================================================================
  const tabBtns = Array.from(document.querySelectorAll(".tab-btn"));
  const viewPanels = Array.from(document.querySelectorAll(".view-panel"));

  function switchView(viewId) {
    tabBtns.forEach((btn) => btn.classList.toggle("is-active", btn.dataset.view === viewId));
    viewPanels.forEach((panel) => panel.classList.toggle("is-active", panel.id === `view-${viewId}`));
    if (viewId === "ledger") renderLedger();
    if (viewId === "missions") renderMissionsAndSprint();
    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  tabBtns.forEach((btn) => {
    btn.addEventListener("click", () => switchView(btn.dataset.view));
  });

  // =========================================================================
  // VIEW 1: DIAGNOSTIC ROUTER
  // =========================================================================
  const diagState = {
    roomId: DATA.diagnostic.rooms[1]?.id || DATA.diagnostic.rooms[0].id,
    frictionId: DATA.diagnostic.frictions[0].id,
    budget: "5m",
  };

  function renderDiagnosticControls() {
    const roomWrap = document.getElementById("room-options");
    roomWrap.innerHTML = DATA.diagnostic.rooms
      .map(
        (r) => `
        <button class="choice-btn ${r.id === diagState.roomId ? "is-selected" : ""}" data-room="${esc(r.id)}" type="button">
          <span class="choice-title">${esc(r.label)}</span>
          <span class="choice-sub">${esc(r.tagline)}</span>
        </button>`
      )
      .join("");

    roomWrap.querySelectorAll("[data-room]").forEach((btn) => {
      btn.addEventListener("click", () => {
        diagState.roomId = btn.dataset.room;
        renderDiagnosticControls();
        renderDiagnosticPlan();
      });
    });

    const frictionWrap = document.getElementById("friction-options");
    frictionWrap.innerHTML = DATA.diagnostic.frictions
      .map(
        (f) => `
        <button class="choice-btn ${f.id === diagState.frictionId ? "is-selected" : ""}" data-friction="${esc(f.id)}" type="button">
          <span class="choice-title">${esc(f.label)}</span>
        </button>`
      )
      .join("");

    frictionWrap.querySelectorAll("[data-friction]").forEach((btn) => {
      btn.addEventListener("click", () => {
        diagState.frictionId = btn.dataset.friction;
        renderDiagnosticControls();
        renderDiagnosticPlan();
      });
    });

    document.querySelectorAll("#budget-options [data-budget]").forEach((btn) => {
      btn.classList.toggle("is-selected", btn.dataset.budget === diagState.budget);
      btn.onclick = () => {
        diagState.budget = btn.dataset.budget;
        renderDiagnosticControls();
        renderDiagnosticPlan();
      };
    });
  }

  function renderDiagnosticPlan() {
    const room = DATA.diagnostic.rooms.find((r) => r.id === diagState.roomId) || DATA.diagnostic.rooms[0];
    const friction = DATA.diagnostic.frictions.find((f) => f.id === diagState.frictionId) || DATA.diagnostic.frictions[0];
    const curriculum = curriculumBySlug.get(room.curriculum_slug);

    // Prioritize approaches that match BOTH room and friction, then fall back to room primary approaches
    const overlap = room.primary_approaches.filter((n) => friction.approaches.includes(n));
    const orderedNums = [...new Set([...overlap, ...room.primary_approaches, ...friction.approaches])].slice(0, 3);
    const primaryMove = approachByNum.get(orderedNums[0]);
    const secondaryMoves = orderedNums.slice(1).map((n) => approachByNum.get(n)).filter(Boolean);

    const jobKey = (primaryMove?.linked_jobs?.[0]) || room.primary_jobs[0];
    const pairedJob = jobByKey.get(jobKey);
    const promptFamilyId = room.prompt_family_ids[0] || DATA.prompt_families[0].id;
    const checklistId = room.checklist_id || DATA.preflight_checklists[0].id;

    const budgetCopy = {
      "5m": "Run the 60-second reset, scan your room checklist, and focus on one primary move.",
      "15m": "Read the primary move + non-fit limits (5m), then do two 60-second recorded reps in the Practice Lab (10m).",
      "30d": `Follow the ${curriculum?.title || "matched"} curriculum (${curriculum?.session_count || 6} sessions) alongside the 4-week sprint.`,
    }[diagState.budget];

    const planEl = document.getElementById("diagnostic-plan");
    planEl.innerHTML = `
      <p class="eyebrow">Your Matched Session Plan</p>
      <h2 style="margin-bottom: 8px">${esc(room.label)}</h2>
      <p style="margin: 0 0 14px; font-size: 0.92rem; color: var(--ink-soft)">${esc(budgetCopy)}</p>

      <div class="plan-item">
        <span class="step-label" style="margin-bottom: 4px">Primary Move To Deploy</span>
        <h3 style="margin-bottom: 4px">#${primaryMove.number} — ${esc(primaryMove.title)}</h3>
        <p style="margin: 0; font-size: 0.9rem; color: var(--ink-soft)">${esc(primaryMove.summary)}</p>
        <div class="btn-row" style="margin-top: 10px">
          <button class="btn btn-primary btn-sm" id="plan-launch-lab" type="button">
            Practice in Lab
          </button>
          <button class="btn btn-sm" id="plan-study-move" type="button">
            Study Move &amp; Evidence
          </button>
        </div>
      </div>

      ${
        pairedJob
          ? `<div class="plan-item">
              <div style="display:flex; justify-content:space-between; align-items:center; gap:8px; margin-bottom:4px">
                <span class="step-label" style="margin:0">Paired Fixed-Corpus Job</span>
                <span class="badge badge-provisional">Provisional</span>
              </div>
              <strong>${esc(pairedJob.label)}</strong>
              <p style="margin: 4px 0 0; font-size: 0.88rem; color: var(--ink-soft)">
                <strong>Repeatable form:</strong> ${esc(pairedJob.repeatable_form)}
              </p>
            </div>`
          : ""
      }

      ${
        curriculum
          ? `<div class="plan-item">
              <span class="step-label" style="margin-bottom: 4px">Matched Curriculum (${curriculum.session_count} sessions)</span>
              <strong>${esc(curriculum.title)}</strong>
              <p style="margin: 4px 0 0; font-size: 0.88rem; color: var(--ink-soft)">${esc(curriculum.summary)}</p>
              <div class="btn-row" style="margin-top: 8px">
                <button class="btn btn-sm" id="plan-open-curriculum" type="button">View Sessions</button>
                <a class="btn btn-sm" href="./${esc(curriculum.reader_anchor)}">Open in Full Book</a>
              </div>
            </div>`
          : ""
      }

      ${
        secondaryMoves.length
          ? `<div class="plan-item">
              <span class="step-label" style="margin-bottom: 6px">Supporting Moves</span>
              <div class="tag-row">
                ${secondaryMoves
                  .map(
                    (m) =>
                      `<button class="btn btn-sm" data-open-move="${m.number}" type="button">#${m.number} ${esc(m.title)}</button>`
                  )
                  .join("")}
              </div>
            </div>`
          : ""
      }
    `;

    document.getElementById("plan-launch-lab")?.addEventListener("click", () => {
      loadLabPreset(primaryMove.number, promptFamilyId, checklistId);
      switchView("practice");
    });

    document.getElementById("plan-study-move")?.addEventListener("click", () => {
      openMoveDrawer(primaryMove.number);
      switchView("library");
    });

    document.getElementById("plan-open-curriculum")?.addEventListener("click", () => {
      libState.subtab = "curricula";
      renderLibraryControls();
      openCurriculumDrawer(curriculum.slug);
      switchView("library");
    });

    planEl.querySelectorAll("[data-open-move]").forEach((btn) => {
      btn.addEventListener("click", () => {
        openMoveDrawer(Number(btn.dataset.openMove));
        switchView("library");
      });
    });
  }

  // =========================================================================
  // VIEW 2: MOVES, THEMES, SEQUENCES, STYLE CONCEPTS, JOBS & TALK ARCHITECT
  // =========================================================================
  let launchSparringPersona = null;
  let refreshSparringUI = null;

  const libState = {
    subtab: "approaches",
    patternCategory: "all",
    rhetoricFamily: "all",
    arenaFilter: "all",
    masterEngine: "all",
    masterArena: "congressional_hearing",
    archetypeArena: "all",
    proofArena: "all",
    proofFamily: "all",
    proofSourceType: "all",
    proofCorpus: "all",
    proofLimit: 30,
    masterclassArena: "all",
    activeMasterclassId: null,
    mcBeatIdx: 0,
    mcPredictions: {},
    query: "",
  };

  let activeWarRoomBrief = null;
  let teleprompterController = null;
  const nextBeatState = {
    arena: "all",
    fromMove: "opening_orientation",
    manualMove: false,
  };

  const MOVE_INFERENCE_KEYWORDS = [
    ["opening_orientation", ["opening", "orient", "route", "agenda", "destination", "start", "frame"]],
    ["contrast_reframe", ["contrast", "reframe", "distinction", "not about", "instead", "pivot", "separate"]],
    ["concession_pivot", ["concession", "concede", "agree", "acknowledge", "grant", "fair point"]],
    ["story_scene_entry", ["story", "scene", "anecdote", "moment", "remember", "narrative"]],
    ["question_hook", ["question", "ask", "cross", "hypothetical", "binary", "interrogat"]],
    ["metaphor_analogy", ["metaphor", "analogy", "like a", "imagine"]],
    ["explicit_signpost", ["signpost", "first", "second", "third", "three", "roadmap", "structure"]],
    ["uncertainty_boundary", ["uncertainty", "boundary", "caveat", "unknown", "limit", "hedge", "nuance"]],
    ["value_elevation", ["value", "mission", "principle", "stakes", "moral", "purpose", "why it matters"]],
    ["audience_call", ["audience", "call", "room", "you", "action", "next step", "ask"]],
    ["humor_callback", ["humor", "callback", "laugh", "comed", "wit", "tension release"]],
    ["compression_headline", ["compress", "headline", "bluf", "bottom line", "takeaway", "blade", "summary"]],
  ];

  function inferMoveFamilyFromBeat(beat, catalog) {
    if (!beat) return (catalog && catalog[0] && catalog[0].move_id) || "opening_orientation";
    if (beat.moveId && (catalog || []).some((m) => m.move_id === beat.moveId)) {
      return beat.moveId;
    }
    const haystack = `${beat.label || ""} ${beat.kind || ""} ${beat.promptHint || ""} ${beat.note || ""}`.toLowerCase();
    for (const m of catalog || []) {
      if (haystack.includes(m.move_id.toLowerCase()) || haystack.includes(String(m.label || "").toLowerCase())) {
        return m.move_id;
      }
    }
    for (const [moveId, keywords] of MOVE_INFERENCE_KEYWORDS) {
      if (keywords.some((kw) => haystack.includes(kw))) {
        return moveId;
      }
    }
    return (catalog && catalog[0] && catalog[0].move_id) || "opening_orientation";
  }

  function findVerifiedTransitionExample(atlas, fromMove, toMove, arena) {
    const examples = Array.isArray(atlas?.verified_examples) ? atlas.verified_examples : [];
    if (!examples.length) return null;
    const exactArena =
      arena && arena !== "all"
        ? examples.find((e) => e.from_move === fromMove && e.to_move === toMove && e.arena === arena)
        : null;
    if (exactArena) return exactArena;
    const exactGlobal = examples.find((e) => e.from_move === fromMove && e.to_move === toMove);
    if (exactGlobal) return exactGlobal;
    const sameToArena =
      arena && arena !== "all"
        ? examples.find((e) => e.to_move === toMove && e.arena === arena)
        : null;
    if (sameToArena) return sameToArena;
    const sameFromArena =
      arena && arena !== "all"
        ? examples.find((e) => e.from_move === fromMove && e.arena === arena)
        : null;
    if (sameFromArena) return sameFromArena;
    return (
      examples.find((e) => e.to_move === toMove) ||
      (arena && arena !== "all" ? examples.find((e) => e.arena === arena) : null) ||
      examples[0]
    );
  }

  function renderNextBeatRecommender() {
    const container = document.getElementById("talk-next-beat-recommender");
    const atlas = DATA.transition_escalation_atlas;
    if (!container || !atlas) return;

    const catalog = Array.isArray(atlas.move_catalog) ? atlas.move_catalog : [];
    const byArena = atlas.by_arena || {};
    const arenaIds = Object.keys(byArena);
    const beats = store.talkOutline?.beats || [];

    if (!nextBeatState.manualMove) {
      const lastBeat = beats.length ? beats[beats.length - 1] : null;
      nextBeatState.fromMove = inferMoveFamilyFromBeat(lastBeat, catalog);
    }
    if (!catalog.some((m) => m.move_id === nextBeatState.fromMove) && catalog.length) {
      nextBeatState.fromMove = catalog[0].move_id;
    }

    const currentMoveObj = catalog.find((m) => m.move_id === nextBeatState.fromMove) || catalog[0];
    const currentMoveLabel = currentMoveObj ? currentMoveObj.label : nextBeatState.fromMove;

    let recs = [];
    let scopeLabel = "Global (All 6 Arenas · 585 Transcripts)";
    if (nextBeatState.arena !== "all" && byArena[nextBeatState.arena]) {
      const arenaObj = byArena[nextBeatState.arena];
      scopeLabel = `${arenaObj.label} (${arenaObj.transcripts_scanned} transcripts)`;
      const arenaRecs = arenaObj.next_move_recommendations?.[nextBeatState.fromMove];
      if (Array.isArray(arenaRecs) && arenaRecs.length) {
        recs = arenaRecs.slice(0, 5);
      }
    }
    if (!recs.length) {
      const globalRow = atlas.global_matrix?.[nextBeatState.fromMove]?.transitions || {};
      const globalEntries = Object.entries(globalRow)
        .map(([toMove, stats]) => {
          const toObj = catalog.find((m) => m.move_id === toMove);
          return {
            to_move: toMove,
            to_label: toObj ? toObj.label : toMove,
            count: stats.count || 0,
            prob: stats.prob || 0,
            lift: stats.lift || 1.0,
          };
        })
        .sort((a, b) => b.prob - a.prob || b.count - a.count)
        .slice(0, 5);
      recs = globalEntries.length ? globalEntries : (currentMoveObj?.recommended_next || []).slice(0, 5);
    }

    const arenaOptions = [
      `<option value="all" ${nextBeatState.arena === "all" ? "selected" : ""}>Global (All 6 Arenas · ${atlas.totals?.transcripts_scanned || 585} transcripts)</option>`,
      ...arenaIds.map((aid) => {
        const a = byArena[aid];
        return `<option value="${esc(aid)}" ${nextBeatState.arena === aid ? "selected" : ""}>${esc(a.label)} (${a.transcripts_scanned} transcripts)</option>`;
      }),
    ].join("");

    const moveOptions = catalog
      .map(
        (m) =>
          `<option value="${esc(m.move_id)}" ${nextBeatState.fromMove === m.move_id ? "selected" : ""}>${esc(m.label)} (${m.outgoing_transitions} outgoing)</option>`
      )
      .join("");

    const cardsHtml = recs
      .map((rec, idx) => {
        const pct = (Number(rec.prob || 0) * 100).toFixed(1);
        const liftVal = Number(rec.lift || 1).toFixed(2);
        const ex = findVerifiedTransitionExample(atlas, nextBeatState.fromMove, rec.to_move, nextBeatState.arena);
        const exHtml = ex
          ? `
            <div class="nb-example-box">
              <div style="font-weight:600; margin-bottom:3px">
                Disk-Verified Example (${esc(ex.arena_label || ex.arena)} · ${esc(ex.verification_mode)}):
              </div>
              <div><strong>${esc(ex.from_label)}:</strong> “${esc(String(ex.quote_from || "").slice(0, 140))}”</div>
              <div style="margin-top:3px"><strong>&rarr; ${esc(ex.to_label)}:</strong> “${esc(String(ex.quote_to || "").slice(0, 140))}”</div>
            </div>
          `
          : "";
        return `
          <article class="nb-rec-card" data-nb-to-move="${esc(rec.to_move)}">
            <div style="display:flex; justify-content:space-between; align-items:center; gap:6px; flex-wrap:wrap">
              <strong>#${idx + 1} · ${esc(rec.to_label)}</strong>
              <span class="badge badge-provisional">Provisional · 0/18 promoted</span>
            </div>
            <div style="font-size:0.82rem; color:var(--ink-soft)">
              <strong>P(next | current) = ${pct}%</strong> · ${rec.count} transitions · ${liftVal}x lift
            </div>
            ${exHtml}
            <div style="margin-top:auto; padding-top:4px">
              <button
                class="btn btn-sm btn-primary"
                type="button"
                data-nb-add-move="${esc(rec.to_move)}"
                data-nb-add-label="${esc(rec.to_label)}"
                data-nb-add-hint="Follow ${esc(currentMoveLabel)} with ${esc(rec.to_label)} (${pct}% empirical transition, ${liftVal}x lift · Provisional 0/18 promoted)."
              >
                + Add Next Beat
              </button>
            </div>
          </article>
        `;
      })
      .join("");

    container.innerHTML = `
      <div class="nb-header-row">
        <div>
          <p class="eyebrow" style="margin-bottom:4px">Campaign 6 · Interactive Next-Beat Recommender</p>
          <h4 style="margin:0">Empirical Next Moves after “${esc(currentMoveLabel)}”</h4>
        </div>
        <span class="badge badge-provisional">Provisional · 0/18 promoted · ${atlas.totals?.verified_examples_count || 54}/${atlas.totals?.verified_examples_count || 54} Disk-Verified</span>
      </div>
      <div class="nb-controls-grid">
        <div class="field" style="margin:0">
          <label for="nb-arena-select">Arena Scope</label>
          <select class="select-input" id="nb-arena-select" style="width:100%">${arenaOptions}</select>
        </div>
        <div class="field" style="margin:0">
          <label for="nb-from-move-select">Current Beat Move ${beats.length && !nextBeatState.manualMove ? "(Auto-inferred from last beat)" : "(Manual)"}</label>
          <select class="select-input" id="nb-from-move-select" style="width:100%">${moveOptions}</select>
        </div>
      </div>
      <p style="margin:0 0 10px; font-size:0.8rem; color:var(--ink-muted)">
        Scope: ${esc(scopeLabel)} · Descriptive Markov co-sequence across ${atlas.totals?.transcripts_scanned || 585} local transcripts (0/18 communication jobs promoted).
      </p>
      <div class="nb-rec-grid">${cardsHtml}</div>
    `;

    container.querySelector("#nb-arena-select")?.addEventListener("change", (e) => {
      nextBeatState.arena = e.target.value;
      renderNextBeatRecommender();
    });
    container.querySelector("#nb-from-move-select")?.addEventListener("change", (e) => {
      nextBeatState.fromMove = e.target.value;
      nextBeatState.manualMove = true;
      renderNextBeatRecommender();
    });
    container.querySelectorAll("[data-nb-add-move]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const moveId = btn.getAttribute("data-nb-add-move") || "";
        const moveLabel = btn.getAttribute("data-nb-add-label") || moveId;
        const hint = btn.getAttribute("data-nb-add-hint") || "";
        nextBeatState.manualMove = false;
        addTalkBeat(moveLabel, "Next-Beat Move", hint, moveId);
      });
    });
  }

  function addTalkBeat(label, kind, promptHint, moveId) {
    if (!store.talkOutline) store.talkOutline = { title: "", audience: "", beats: [] };
    store.talkOutline.beats.push({
      id: `beat-${Date.now()}-${Math.random().toString(36).slice(2, 6)}`,
      label,
      kind,
      promptHint: promptHint || "",
      note: "",
      ...(moveId ? { moveId } : {}),
    });
    saveStore();
    renderTalkArchitect();
    toast(`Added "${label}" to Talk Outline.`);
  }

  function renderTalkArchitect() {
    if (!store.talkOutline) store.talkOutline = { title: "", audience: "", beats: [] };
    const outline = store.talkOutline;
    const titleEl = document.getElementById("talk-title-input");
    const audEl = document.getElementById("talk-audience-input");
    if (titleEl && titleEl.value !== outline.title) titleEl.value = outline.title || "";
    if (audEl && audEl.value !== outline.audience) audEl.value = outline.audience || "";

    document.getElementById("talk-beat-count").textContent = String(outline.beats.length);
    const list = document.getElementById("talk-beats-list");
    if (!outline.beats.length) {
      list.innerHTML = `<p style="margin:0; font-size:0.88rem; color:var(--ink-muted)">Click <strong>+ Add to Talk</strong> on any Move, Theme/Subtheme, or Compound Sequence below — or use the Next-Beat Recommender — to assemble your speech outline.</p>`;
      renderNextBeatRecommender();
      return;
    }

    list.innerHTML = outline.beats
      .map(
        (b, idx) => `
        <div class="plan-item" style="padding:10px 0">
          <div style="display:flex; justify-content:space-between; align-items:center; gap:8px; flex-wrap:wrap; margin-bottom:6px">
            <span><strong>Beat ${idx + 1}: ${esc(b.label)}</strong> <span class="badge badge-neutral">${esc(b.kind)}</span></span>
            <button class="btn btn-sm" data-remove-beat="${esc(b.id)}" type="button">Remove</button>
          </div>
          ${b.promptHint ? `<p style="margin:0 0 6px; font-size:0.82rem; color:var(--ink-muted)">${esc(b.promptHint)}</p>` : ""}
          <input class="search-input" style="width:100%" type="text" data-beat-note="${esc(b.id)}" value="${esc(b.note)}" placeholder="Draft your own line, example, or transition for this beat..." />
        </div>`
      )
      .join("");

    list.querySelectorAll("[data-remove-beat]").forEach((btn) =>
      btn.addEventListener("click", () => {
        store.talkOutline.beats = store.talkOutline.beats.filter((b) => b.id !== btn.dataset.removeBeat);
        saveStore();
        renderTalkArchitect();
      })
    );
    list.querySelectorAll("[data-beat-note]").forEach((inp) =>
      inp.addEventListener("input", () => {
        const beat = store.talkOutline.beats.find((b) => b.id === inp.dataset.beatNote);
        if (beat) {
          beat.note = inp.value;
          saveStore();
        }
      })
    );
    renderNextBeatRecommender();
  }

  document.getElementById("talk-title-input")?.addEventListener("input", (e) => {
    store.talkOutline.title = e.target.value;
    saveStore();
  });
  document.getElementById("talk-audience-input")?.addEventListener("input", (e) => {
    store.talkOutline.audience = e.target.value;
    saveStore();
  });
  document.getElementById("btn-talk-launch-teleprompter")?.addEventListener("click", () => {
    if (teleprompterController && typeof teleprompterController.loadExternalScript === "function") {
      teleprompterController.loadExternalScript("talk_outline", store.talkOutline, {
        label: store.talkOutline?.title ? `Talk: ${store.talkOutline.title}` : "Talk Outline",
      });
    }
    switchView("practice");
    document.getElementById("teleprompter-coach-panel")?.scrollIntoView({ behavior: "smooth" });
  });
  document.getElementById("btn-clear-talk")?.addEventListener("click", () => {
    store.talkOutline = { title: "", audience: "", beats: [] };
    nextBeatState.manualMove = false;
    saveStore();
    renderTalkArchitect();
    toast("Cleared talk outline.");
  });
  document.getElementById("btn-copy-talk-md")?.addEventListener("click", async () => {
    const o = store.talkOutline || { title: "", audience: "", beats: [] };
    const lines = [
      `# ${o.title || "Untitled Speech Outline"}`,
      o.audience ? `**Audience & Goal:** ${o.audience}` : "",
      "",
      ...o.beats.map(
        (b, i) => `## Beat ${i + 1}: ${b.label} (${b.kind})\n- **Pattern guidance:** ${b.promptHint || "—"}\n- **My line / note:** ${b.note || "(draft here)"}\n`
      ),
    ].filter((l) => l !== null);
    try {
      await navigator.clipboard.writeText(lines.join("\n"));
      toast("Copied Markdown talk outline.");
    } catch {
      toast("Clipboard unavailable.");
    }
  });

  function renderArchetypeArenaBar() {
    const bar = document.getElementById("archetype-arena-bar");
    if (!bar) return;
    const arenas = DATA.speaker_archetypes?.arena_signatures || [];
    bar.innerHTML = `
      <span style="font-size: 0.82rem; font-weight: 600; color: var(--ink-muted); align-self: center">Arena Filter:</span>
      <button class="btn btn-sm ${libState.archetypeArena === "all" ? "btn-dark" : ""}" data-arch-arena="all" type="button">All Arenas (${arenas.length})</button>
      ${arenas
        .map(
          (a) =>
            `<button class="btn btn-sm ${libState.archetypeArena === a.arena_id ? "btn-dark" : ""}" data-arch-arena="${esc(a.arena_id)}" type="button">${esc(a.label)} (${a.transcript_count})</button>`
        )
        .join("")}
    `;
    bar.querySelectorAll("[data-arch-arena]").forEach((btn) =>
      btn.addEventListener("click", () => {
        libState.archetypeArena = btn.dataset.archArena;
        renderLibraryControls();
      })
    );
  }

  function getMasterclassesList() {
    return Array.isArray(DATA.masterclass_case_studies?.masterclasses)
      ? DATA.masterclass_case_studies.masterclasses
      : [];
  }

  function persistMasterclassProgress(mc) {
    if (!mc) return;
    if (!isPlainObject(store.masterclassProgress)) store.masterclassProgress = {};
    const beats = Array.isArray(mc.beats) ? mc.beats : [];
    let answered = 0;
    let correct = 0;
    beats.forEach((_, idx) => {
      const rec = libState.mcPredictions[`${mc.id}:${idx}`];
      if (rec && rec.revealed) {
        answered += 1;
        if (rec.correct) correct += 1;
      }
    });
    store.masterclassProgress[mc.id] = {
      answered,
      correct,
      total: beats.length,
      lastBeatIdx: libState.mcBeatIdx,
      updatedAt: new Date().toISOString(),
    };
    saveStore();
  }

  function renderMasterclassViewer() {
    const panel = document.getElementById("masterclass-viewer-panel");
    const stage = document.getElementById("mc-stage");
    const titleEl = document.getElementById("mc-active-title");
    const metaEl = document.getElementById("mc-active-meta");
    const progBadge = document.getElementById("mc-progress-badge");
    const scoreBadge = document.getElementById("mc-score-badge");
    const progFill = document.getElementById("mc-progress-fill");
    if (!panel || !stage) return;

    const allMcs = getMasterclassesList();
    if (!allMcs.length) {
      stage.innerHTML = `<p style="margin:0; color:var(--ink-muted)">No masterclasses loaded.</p>`;
      return;
    }

    let mc = allMcs.find((m) => m.id === libState.activeMasterclassId) || allMcs[0];
    libState.activeMasterclassId = mc.id;
    const beats = Array.isArray(mc.beats) ? mc.beats : [];
    if (!beats.length) return;
    if (libState.mcBeatIdx < 0) libState.mcBeatIdx = 0;
    if (libState.mcBeatIdx >= beats.length) libState.mcBeatIdx = beats.length - 1;

    const beat = beats[libState.mcBeatIdx];
    const predKey = `${mc.id}:${libState.mcBeatIdx}`;
    const predState = libState.mcPredictions[predKey] || null;

    let answeredCount = 0;
    let correctCount = 0;
    beats.forEach((_, idx) => {
      const r = libState.mcPredictions[`${mc.id}:${idx}`];
      if (r && r.revealed) {
        answeredCount += 1;
        if (r.correct) correctCount += 1;
      }
    });

    if (titleEl) titleEl.textContent = mc.title;
    if (metaEl) {
      metaEl.textContent = `${mc.subtitle || mc.source_title || ""} · ${mc.portal} · ${mc.source_file}`;
    }
    if (progBadge) progBadge.textContent = `Beat ${libState.mcBeatIdx + 1} of ${beats.length}`;
    if (scoreBadge) scoreBadge.textContent = `Score: ${correctCount} / ${answeredCount}`;
    if (progFill) progFill.style.width = `${Math.round(((libState.mcBeatIdx + 1) / beats.length) * 100)}%`;

    const pnm = beat.predict_next_move || {};
    const choices = Array.isArray(pnm.choices) ? pnm.choices : [];
    const actualChoiceId = pnm.actual_choice_id || (choices.find((c) => c.is_actual) || {}).id;
    const chosenChoice = predState ? choices.find((c) => c.id === predState.chosenId) : null;

    const choicesHtml = choices
      .map((c) => {
        let extraCls = "";
        if (predState && predState.revealed) {
          if (c.is_actual || c.id === actualChoiceId) extraCls = "is-correct";
          else if (predState.chosenId === c.id) extraCls = "is-wrong";
        }
        return `
          <button
            class="choice-btn mc-choice-btn ${extraCls}"
            data-mc-choice="${esc(c.id)}"
            type="button"
            ${predState && predState.revealed ? "disabled" : ""}
          >
            <strong>${esc(String(c.id || "").toUpperCase())}.</strong> ${esc(c.label)}
          </button>`;
      })
      .join("");

    const revealHtml =
      predState && predState.revealed
        ? `
        <div class="mc-reveal-box" id="mc-reveal-box">
          <div style="display:flex; gap:8px; align-items:center; flex-wrap:wrap; margin-bottom:8px">
            <span class="badge ${predState.correct ? "badge-sage" : "badge-provisional"}" id="mc-verdict-badge">
              ${predState.skipped ? "Revealed Actual Move" : predState.correct ? "Correct Prediction" : "Actual Move Revealed"}
            </span>
            <span class="badge badge-neutral" id="mc-tactic-badge">${esc(beat.tactic_label || beat.move_label)}</span>
            <span class="badge badge-sage">${esc(beat.verification_mode || "exact_literal")} · Disk-Verified</span>
          </div>
          ${chosenChoice && chosenChoice.feedback ? `<p style="margin:0 0 8px; font-size:0.88rem"><strong>Feedback:</strong> ${esc(chosenChoice.feedback)}</p>` : ""}
          <div class="quote-box" style="margin:8px 0">
            <p class="quote-text" id="mc-verbatim-quote" style="font-size:0.93rem">“${esc(beat.quote)}”</p>
            <p class="quote-cite" style="margin-top:6px">— ${esc(beat.speaker)} (${esc(beat.speaker_role || "Speaker")}, Turn #${esc(beat.turn_index)})</p>
          </div>
          <p id="mc-tactical-rationale" style="margin:8px 0 6px; font-size:0.88rem"><strong>Why it worked:</strong> ${esc(beat.breakdown_why_it_worked)}</p>
          ${beat.two_track_note ? `<p style="margin:0 0 8px; font-size:0.85rem; color:var(--ink-soft)"><strong>Two-Track Note:</strong> ${esc(beat.two_track_note)}</p>` : ""}
          <div class="proof-citation">
            Provenance: ${esc(mc.source_file)} (lines ${esc(beat.line_start)}–${esc(beat.line_end)}, chars ${esc(beat.char_start)}–${esc(beat.char_end)}, ${esc(beat.verification_mode || "exact_literal")})
          </div>
        </div>`
        : "";

    stage.innerHTML = `
      <div style="display:flex; gap:8px; align-items:center; flex-wrap:wrap; margin-bottom:8px">
        <span class="badge badge-neutral">${esc(mc.arena_label || mc.arena)}</span>
        <span class="badge badge-neutral">Speaker: ${esc(beat.speaker)}</span>
        <span class="badge badge-neutral">Job: ${esc(beat.canonical_job)}</span>
      </div>
      <p style="margin:0 0 8px; font-size:0.94rem; font-weight:600" id="mc-predict-prompt">${esc(pnm.prompt || "Predict the speaker's next move:")}</p>
      <div class="mc-choices-grid" id="mc-choices-grid">${choicesHtml}</div>
      ${revealHtml}
      <div class="btn-row" style="margin-top:14px">
        <button class="btn btn-sm" id="btn-mc-prev" type="button" ${libState.mcBeatIdx === 0 ? "disabled" : ""}>← Previous Beat</button>
        <button class="btn btn-sm btn-primary" id="btn-mc-next" type="button" ${libState.mcBeatIdx >= beats.length - 1 ? "disabled" : ""}>Next Beat →</button>
        <button class="btn btn-sm" id="btn-mc-reveal" type="button" ${predState && predState.revealed ? "disabled" : ""}>Reveal Verbatim Move</button>
        <button class="btn btn-sm" id="btn-mc-reset" type="button">Reset Case Study</button>
      </div>
    `;

    stage.querySelectorAll("[data-mc-choice]").forEach((btn) =>
      btn.addEventListener("click", () => {
        const chosenId = btn.dataset.mcChoice;
        const picked = choices.find((c) => c.id === chosenId);
        const isCorrect = Boolean(picked && (picked.is_actual || picked.id === actualChoiceId));
        libState.mcPredictions[predKey] = {
          chosenId,
          correct: isCorrect,
          revealed: true,
          skipped: false,
        };
        persistMasterclassProgress(mc);
        renderMasterclassViewer();
      })
    );

    document.getElementById("btn-mc-prev")?.addEventListener("click", () => {
      if (libState.mcBeatIdx > 0) {
        libState.mcBeatIdx -= 1;
        renderMasterclassViewer();
      }
    });
    document.getElementById("btn-mc-next")?.addEventListener("click", () => {
      if (libState.mcBeatIdx < beats.length - 1) {
        libState.mcBeatIdx += 1;
        renderMasterclassViewer();
      }
    });
    document.getElementById("btn-mc-reveal")?.addEventListener("click", () => {
      libState.mcPredictions[predKey] = {
        chosenId: actualChoiceId,
        correct: false,
        revealed: true,
        skipped: true,
      };
      persistMasterclassProgress(mc);
      renderMasterclassViewer();
    });
    document.getElementById("btn-mc-reset")?.addEventListener("click", () => {
      beats.forEach((_, idx) => {
        delete libState.mcPredictions[`${mc.id}:${idx}`];
      });
      libState.mcBeatIdx = 0;
      persistMasterclassProgress(mc);
      renderMasterclassViewer();
      toast(`Reset "${mc.title}" to Beat 1.`);
    });
  }

  function initMasterclassControls() {
    const bar = document.getElementById("masterclass-arena-bar");
    if (!bar) return;
    bar.querySelectorAll("[data-mc-arena]").forEach((btn) =>
      btn.addEventListener("click", () => {
        libState.masterclassArena = btn.dataset.mcArena;
        renderLibraryControls();
      })
    );
  }

  function renderLibraryControls() {
    document.querySelectorAll(".subtab-btn").forEach((btn) => {
      btn.classList.toggle("is-active", btn.dataset.subtab === libState.subtab);
    });
    const pcatBar = document.getElementById("pattern-category-bar");
    if (pcatBar) {
      pcatBar.hidden = libState.subtab !== "patterns";
      pcatBar.querySelectorAll("[data-pcat]").forEach((btn) => {
        btn.classList.toggle("btn-dark", btn.dataset.pcat === libState.patternCategory);
      });
    }
    const rfamBar = document.getElementById("rhetoric-family-bar");
    if (rfamBar) {
      rfamBar.hidden = libState.subtab !== "rhetoric";
    }
    const arenaBar = document.getElementById("arena-filter-bar");
    if (arenaBar) {
      arenaBar.hidden = libState.subtab !== "arenas";
    }
    const decPanel = document.getElementById("clip-deconstructor-panel");
    if (decPanel) {
      decPanel.hidden = libState.subtab !== "arenas";
    }
    const masterEngineBar = document.getElementById("master-engine-bar");
    if (masterEngineBar) {
      masterEngineBar.hidden = libState.subtab !== "master";
      masterEngineBar.querySelectorAll("[data-mengine]").forEach((btn) => {
        btn.classList.toggle("btn-dark", btn.dataset.mengine === libState.masterEngine);
      });
    }
    const masterArenaBar = document.getElementById("master-arena-bar");
    if (masterArenaBar) {
      masterArenaBar.hidden = libState.subtab !== "master";
      masterArenaBar.querySelectorAll("[data-marena]").forEach((btn) => {
        btn.classList.toggle("btn-dark", btn.dataset.marena === libState.masterArena);
      });
    }
    const archArenaBar = document.getElementById("archetype-arena-bar");
    if (archArenaBar) {
      archArenaBar.hidden = libState.subtab !== "archetypes";
      if (!archArenaBar.hidden) renderArchetypeArenaBar();
    }
    const proofBar = document.getElementById("proof-finder-bar");
    if (proofBar) {
      proofBar.hidden = libState.subtab !== "proofs";
    }
    const mcArenaBar = document.getElementById("masterclass-arena-bar");
    if (mcArenaBar) {
      mcArenaBar.hidden = libState.subtab !== "masterclasses";
      mcArenaBar.querySelectorAll("[data-mc-arena]").forEach((btn) => {
        btn.classList.toggle("btn-dark", btn.dataset.mcArena === libState.masterclassArena);
      });
    }
    const mcViewerPanel = document.getElementById("masterclass-viewer-panel");
    if (mcViewerPanel) {
      mcViewerPanel.hidden = libState.subtab !== "masterclasses";
      if (!mcViewerPanel.hidden) {
        if (!libState.activeMasterclassId) {
          const first = getMasterclassesList()[0];
          if (first) libState.activeMasterclassId = first.id;
        }
        renderMasterclassViewer();
      }
    }
    renderLibraryGrid();
    renderTalkArchitect();
  }

  function initProofFinderControls() {
    const idx = DATA.evidence_search_index || {};
    const excerpts = Array.isArray(idx.excerpts) ? idx.excerpts : [];
    const arenaSel = document.getElementById("proof-arena-select");
    const familySel = document.getElementById("proof-family-select");
    const sourceSel = document.getElementById("proof-source-select");
    const corpusSel = document.getElementById("proof-corpus-select");
    const resetBtn = document.getElementById("btn-proof-reset");

    function normalizeProofCounts(raw, keyField) {
      const counts = new Map();
      const labels = new Map();
      if (Array.isArray(raw)) {
        raw.forEach((row) => {
          if (!row || typeof row !== "object") return;
          const key = row[keyField];
          if (typeof key !== "string" || !key) return;
          if (typeof row.count === "number" && Number.isFinite(row.count)) {
            counts.set(key, row.count);
          }
          if (typeof row.label === "string" && row.label) {
            labels.set(key, row.label);
          }
        });
      } else if (raw && typeof raw === "object") {
        Object.entries(raw).forEach(([key, val]) => {
          if (!key) return;
          if (typeof val === "number" && Number.isFinite(val)) {
            counts.set(key, val);
          } else if (val && typeof val === "object" && typeof val.count === "number" && Number.isFinite(val.count)) {
            counts.set(key, val.count);
            if (typeof val.label === "string" && val.label) {
              labels.set(key, val.label);
            }
          }
        });
      }
      return { counts, labels };
    }

    if (arenaSel) {
      const { counts: arenaCounts, labels: arenaLabels } = normalizeProofCounts(idx.by_arena, "arena");
      excerpts.forEach((ex) => {
        if (ex.arena && !arenaLabels.has(ex.arena)) {
          arenaLabels.set(ex.arena, ex.arena_label || ex.arena);
        }
      });
      arenaCounts.forEach((_, k) => {
        if (!arenaLabels.has(k)) {
          arenaLabels.set(k, k);
        }
      });
      const opts = Array.from(arenaLabels.entries())
        .sort((a, b) => a[1].localeCompare(b[1]))
        .map(([k, lbl]) => {
          const cnt = arenaCounts.has(k) ? arenaCounts.get(k) : excerpts.filter((e) => e.arena === k).length;
          return `<option value="${esc(k)}">${esc(lbl)} (${cnt})</option>`;
        })
        .join("");
      arenaSel.innerHTML = `<option value="all">All ${arenaLabels.size || 6} Arenas (${excerpts.length})</option>${opts}`;
      arenaSel.addEventListener("change", (e) => {
        libState.proofArena = e.target.value;
        libState.proofLimit = 30;
        renderLibraryGrid();
      });
    }

    if (familySel) {
      const { counts: famCounts, labels: famLabels } = normalizeProofCounts(idx.by_move_family, "move_family");
      excerpts.forEach((ex) => {
        if (ex.move_family && !famLabels.has(ex.move_family)) {
          famLabels.set(ex.move_family, ex.move_label || ex.move_family);
        }
      });
      famCounts.forEach((_, k) => {
        if (!famLabels.has(k)) {
          famLabels.set(k, k);
        }
      });
      const opts = Array.from(famLabels.entries())
        .sort((a, b) => a[1].localeCompare(b[1]))
        .map(([k, lbl]) => {
          const cnt = famCounts.has(k) ? famCounts.get(k) : excerpts.filter((e) => e.move_family === k).length;
          return `<option value="${esc(k)}">${esc(lbl)} (${cnt})</option>`;
        })
        .join("");
      familySel.innerHTML = `<option value="all">All Move Families (${famLabels.size})</option>${opts}`;
      familySel.addEventListener("change", (e) => {
        libState.proofFamily = e.target.value;
        libState.proofLimit = 30;
        renderLibraryGrid();
      });
    }

    if (sourceSel) {
      sourceSel.addEventListener("change", (e) => {
        libState.proofSourceType = e.target.value;
        libState.proofLimit = 30;
        renderLibraryGrid();
      });
    }

    if (corpusSel) {
      const { counts: corpusCounts } = normalizeProofCounts(idx.by_corpus, "corpus");
      const corpora = Array.from(
        new Set([...corpusCounts.keys(), ...excerpts.map((e) => e.corpus).filter(Boolean)])
      ).sort();
      const opts = corpora
        .map((c) => {
          const cnt = corpusCounts.has(c) ? corpusCounts.get(c) : excerpts.filter((e) => e.corpus === c).length;
          return `<option value="${esc(c)}">${esc(c)} (${cnt})</option>`;
        })
        .join("");
      corpusSel.innerHTML = `<option value="all">All ${corpora.length || 18} Corpora</option>${opts}`;
      corpusSel.addEventListener("change", (e) => {
        libState.proofCorpus = e.target.value;
        libState.proofLimit = 30;
        renderLibraryGrid();
      });
    }

    resetBtn?.addEventListener("click", () => {
      libState.proofArena = "all";
      libState.proofFamily = "all";
      libState.proofSourceType = "all";
      libState.proofCorpus = "all";
      libState.proofLimit = 30;
      libState.query = "";
      if (arenaSel) arenaSel.value = "all";
      if (familySel) familySel.value = "all";
      if (sourceSel) sourceSel.value = "all";
      if (corpusSel) corpusSel.value = "all";
      const searchEl = document.getElementById("library-search");
      if (searchEl) searchEl.value = "";
      renderLibraryGrid();
    });
  }

  document.querySelectorAll(".subtab-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      libState.subtab = btn.dataset.subtab;
      if (libState.subtab === "proofs") libState.proofLimit = 30;
      document.getElementById("study-drawer").hidden = true;
      renderLibraryControls();
    });
  });

  document.querySelectorAll("[data-pcat]").forEach((btn) => {
    btn.addEventListener("click", () => {
      libState.patternCategory = btn.dataset.pcat;
      renderLibraryControls();
    });
  });

  document.querySelectorAll("[data-mengine]").forEach((btn) => {
    btn.addEventListener("click", () => {
      libState.masterEngine = btn.dataset.mengine;
      renderLibraryControls();
    });
  });

  document.querySelectorAll("[data-marena]").forEach((btn) => {
    btn.addEventListener("click", () => {
      libState.masterArena = btn.dataset.marena;
      renderLibraryControls();
    });
  });

  document.getElementById("library-search").addEventListener("input", (e) => {
    libState.query = e.target.value.trim().toLowerCase();
    libState.proofLimit = 30;
    renderLibraryGrid();
  });

  function openPatternDrawer(pid) {
    const p = patternById.get(pid);
    if (!p) return;
    const drawer = document.getElementById("study-drawer");
    drawer.hidden = false;
    drawer.innerHTML = `
      <div class="drawer-header">
        <div>
          <div style="display:flex; gap:8px; align-items:center; margin-bottom:6px; flex-wrap:wrap">
            <span class="eyebrow" style="margin:0">${esc(p.category.replace(/_/g, " "))}</span>
            <span class="badge badge-provisional">${esc(p.status.replace(/_/g, " "))}</span>
            <span class="badge badge-neutral">${p.canonical_video_count} fixed-corpus videos</span>
          </div>
          <h2 style="margin-bottom:6px">${esc(p.label)}</h2>
          <p style="margin:0; color:var(--ink-soft)">${esc(p.candidate_form)}</p>
        </div>
        <button class="btn btn-sm" id="close-drawer" type="button">Close</button>
      </div>
      <div class="detail-section">
        <h4>When To Use</h4>
        <p style="margin:0; color:var(--ink-soft)">${esc(p.use_when)}</p>
      </div>
      <div class="detail-section">
        <h4>Move Sequence</h4>
        <ol style="margin:0; padding-left:20px; color:var(--ink-soft)">
          ${p.move_sequence.map((m) => `<li>${esc(m)}</li>`).join("")}
        </ol>
      </div>
      <div class="detail-section">
        <h4>Drafting Prompt &amp; Listener Check</h4>
        <p style="margin:0 0 6px; color:var(--ink-soft)"><strong>Draft:</strong> ${esc(p.draft_prompt)}</p>
        <p style="margin:0; color:var(--ink-soft)"><strong>Check:</strong> ${esc(p.practice_check)}</p>
      </div>
      <div class="detail-section">
        <h4>Safety &amp; Non-Fit Boundary</h4>
        <div class="nonfit-box">${esc(p.safety_boundary)}</div>
      </div>
      <div class="btn-row">
        <button class="btn btn-primary" id="drawer-add-pattern" type="button">+ Add to Talk Outline</button>
      </div>
    `;
    document.getElementById("close-drawer").addEventListener("click", () => (drawer.hidden = true));
    document.getElementById("drawer-add-pattern").addEventListener("click", () => {
      addTalkBeat(p.label, p.category.replace(/_/g, " "), p.candidate_form);
    });
    drawer.scrollIntoView({ behavior: "smooth", block: "start" });
  }

  function openConceptDrawer(slug) {
    const c = conceptBySlug.get(slug);
    if (!c) return;
    const drawer = document.getElementById("study-drawer");
    drawer.hidden = false;
    drawer.innerHTML = `
      <div class="drawer-header">
        <div>
          <p class="eyebrow">First-Principles Speaking Style Concept</p>
          <h2 style="margin-bottom:6px">${esc(c.title)}</h2>
          <p style="margin:0; color:var(--ink-soft)">${esc(c.moment_it_matters)}</p>
        </div>
        <button class="btn btn-sm" id="close-drawer" type="button">Close</button>
      </div>
      ${c.definition ? `<div class="detail-section"><h4>Definition</h4><p style="margin:0; color:var(--ink-soft)">${esc(c.definition)}</p></div>` : ""}
      ${c.why_it_matters ? `<div class="detail-section"><h4>Why It Matters</h4><p style="margin:0; color:var(--ink-soft)">${esc(c.why_it_matters)}</p></div>` : ""}
      <div class="btn-row">
        <button class="btn btn-primary" id="drawer-add-concept" type="button">+ Add Style Reminder to Talk</button>
        <a class="btn" href="./${esc(c.detail_url)}">Read Full Concept Essay (${c.word_count.toLocaleString()} words)</a>
      </div>
    `;
    document.getElementById("close-drawer").addEventListener("click", () => (drawer.hidden = true));
    document.getElementById("drawer-add-concept").addEventListener("click", () => {
      addTalkBeat(c.title, "style principle", c.definition || c.moment_it_matters);
    });
    drawer.scrollIntoView({ behavior: "smooth", block: "start" });
  }

  function renderLibraryGrid() {
    const grid = document.getElementById("library-grid");
    const q = libState.query;

    if (libState.subtab === "approaches") {
      const items = DATA.approaches.filter(
        (a) =>
          !q ||
          a.title.toLowerCase().includes(q) ||
          a.summary.toLowerCase().includes(q) ||
          a.linked_jobs.some((j) => j.includes(q))
      );
      grid.innerHTML = items
        .map(
          (a) => `
          <article class="item-card">
            <div class="item-meta">
              <span>Move #${String(a.number).padStart(2, "0")}</span>
              <span>${a.word_count.toLocaleString()} words</span>
            </div>
            <h3 style="margin:0">${esc(a.title)}</h3>
            <p>${esc(a.summary)}</p>
            <div class="tag-row">
              ${a.linked_jobs.map((j) => `<span class="tag">${esc(j.replace(/_/g, " "))}</span>`).join("")}
            </div>
            <div class="btn-row" style="margin-top:auto">
              <button class="btn btn-sm btn-primary" data-study-move="${a.number}" type="button">Study &amp; Evidence</button>
              <button class="btn btn-sm" data-practice-move="${a.number}" type="button">Practice</button>
              <button class="btn btn-sm" data-add-move="${a.number}" type="button">+ Talk</button>
            </div>
          </article>`
        )
        .join("");

      grid.querySelectorAll("[data-study-move]").forEach((btn) =>
        btn.addEventListener("click", () => openMoveDrawer(Number(btn.dataset.studyMove)))
      );
      grid.querySelectorAll("[data-practice-move]").forEach((btn) =>
        btn.addEventListener("click", () => {
          loadLabPreset(Number(btn.dataset.practiceMove));
          switchView("practice");
        })
      );
      grid.querySelectorAll("[data-add-move]").forEach((btn) =>
        btn.addEventListener("click", () => {
          const a = approachByNum.get(Number(btn.dataset.addMove));
          if (a) addTalkBeat(`#${a.number} ${a.title}`, "concrete move", a.summary);
        })
      );
    } else if (libState.subtab === "master") {
      const ma = DATA.master_architecture || {};
      const engines = ma.engines || [];
      const arenas = ma.arenas || [];
      const engineById = new Map(engines.map((e) => [e.id, e]));
      const activeArenaObj = arenas.find((a) => a.id === libState.masterArena) || {
        id: libState.masterArena,
        label: libState.masterArena.replace(/_/g, " "),
      };

      const filteredPlaybooks = (ma.playbooks || []).filter((pb) => {
        if (libState.masterEngine !== "all" && pb.engine_id !== libState.masterEngine) return false;
        if (!q) return true;
        return (
          pb.name.toLowerCase().includes(q) ||
          pb.when_to_deploy.toLowerCase().includes(q) ||
          pb.beats.some((b) => b.action.toLowerCase().includes(q) || b.example_line.toLowerCase().includes(q))
        );
      });

      const filteredSubthemes = (ma.subthemes || []).filter((st) => {
        if (libState.masterEngine !== "all" && st.engine_id !== libState.masterEngine) return false;
        if (!q) return true;
        return (
          st.name.toLowerCase().includes(q) ||
          st.cognitive_mechanism.toLowerCase().includes(q) ||
          st.counter_move.toLowerCase().includes(q) ||
          st.micro_techniques.some((m) => m.name.toLowerCase().includes(q) || m.template.toLowerCase().includes(q))
        );
      });

      const selectedEngineObj =
        libState.masterEngine !== "all" ? engineById.get(libState.masterEngine) : null;

      grid.innerHTML = `
        <article class="item-card" style="grid-column: 1 / -1">
          <div class="item-meta">
            <span>Unified First-Principles Operating System</span>
            <span class="badge badge-provisional">${ma.summary?.engines || 5} Engines · ${ma.summary?.subthemes || 20} Subthemes · ${ma.summary?.micro_techniques || 60} Micro-Techniques · ${ma.summary?.playbooks || 15} Playbooks</span>
          </div>
          ${
            selectedEngineObj
              ? `
                <h3 style="margin:0">Engine ${selectedEngineObj.number}: ${esc(selectedEngineObj.name)} — ${esc(selectedEngineObj.subtitle)}</h3>
                <p style="margin:6px 0 4px"><strong>Core Mechanism:</strong> ${esc(selectedEngineObj.core_mechanism)}</p>
                <p style="margin:0; font-size:0.88rem; color:var(--ink-soft)"><strong>Diagnostic Question:</strong> ${esc(selectedEngineObj.primary_question)} · <strong style="color:var(--warn)">Failure Signature:</strong> ${esc(selectedEngineObj.failure_signature)}</p>
              `
              : `
                <h3 style="margin:0">5 Master Engines of Persuasion, Interrogation &amp; Command</h3>
                <p style="margin:6px 0 0; color:var(--ink-soft)">Showing <strong>${filteredPlaybooks.length} End-to-End Strategic Playbooks</strong> and <strong>${filteredSubthemes.length} Repeatable Subthemes</strong> viewed through the <strong>${esc(activeArenaObj.label)}</strong> lens. Switch the Engine or Arena Lens above to see how the exact same psychological mechanism mutates across hearings, courtrooms, debates, keynotes, executive Q&amp;A, and comedy.</p>
              `
          }
        </article>

        ${filteredPlaybooks
          .map((pb) => {
            const eng = engineById.get(pb.engine_id);
            const arenaMatch = (pb.target_arenas || []).includes(libState.masterArena);
            return `
              <article class="item-card" style="${arenaMatch ? "border-color: var(--accent);" : ""}">
                <div class="item-meta">
                  <span>Engine ${eng ? eng.number : ""} · Strategy Playbook</span>
                  <span class="badge ${arenaMatch ? "badge-sage" : "badge-neutral"}">${pb.beats.length} beats${arenaMatch ? " · Top Fit" : ""}</span>
                </div>
                <h3 style="margin:0">${esc(pb.name)}</h3>
                <p style="font-size:0.88rem">${esc(pb.when_to_deploy)}</p>
                <p style="font-size:0.82rem; color:var(--sage); margin:0"><strong>Escape valves closed:</strong> ${esc(pb.escape_valves_closed)}</p>
                <div class="btn-row" style="margin-top:auto">
                  <button class="btn btn-sm btn-primary" data-study-playbook="${esc(pb.id)}" type="button">Inspect ${pb.beats.length}-Beat Playbook</button>
                  <button class="btn btn-sm" data-load-playbook="${esc(pb.id)}" type="button">+ Load Beats to Talk</button>
                  <button class="btn btn-sm" data-drill-playbook="${esc(pb.id)}" type="button">90s Drill</button>
                </div>
              </article>`;
          })
          .join("")}

        ${filteredSubthemes
          .map((st) => {
            const eng = engineById.get(st.engine_id);
            const arenaTip = st.cross_arena_transfer?.[libState.masterArena] || "";
            const sig = st.corpus_signal || {};
            return `
              <article class="item-card">
                <div class="item-meta">
                  <span>Engine ${eng ? eng.number : ""} · Subtheme</span>
                  <span class="badge badge-provisional">${st.micro_techniques.length} techniques · ${sig.corpora_covered || 0}/14 corpora</span>
                </div>
                <h3 style="margin:0">${esc(st.name)}</h3>
                <p style="font-size:0.86rem">${esc(st.cognitive_mechanism)}</p>
                <p style="font-size:0.83rem; color:var(--ink-soft); margin:0"><strong>In ${esc(activeArenaObj.label)}:</strong> ${esc(arenaTip)}</p>
                <div class="btn-row" style="margin-top:auto">
                  <button class="btn btn-sm btn-primary" data-study-subtheme="${esc(st.id)}" type="button">Techniques, Transfer &amp; Proof</button>
                </div>
              </article>`;
          })
          .join("")}
      `;

      grid.querySelectorAll("[data-study-playbook]").forEach((btn) =>
        btn.addEventListener("click", () => {
          const pb = (ma.playbooks || []).find((p) => p.id === btn.dataset.studyPlaybook);
          if (!pb) return;
          const eng = engineById.get(pb.engine_id);
          const drawer = document.getElementById("study-drawer");
          drawer.hidden = false;
          drawer.innerHTML = `
            <div class="drawer-header">
              <div>
                <div style="display:flex; gap:8px; align-items:center; margin-bottom:6px; flex-wrap:wrap">
                  <span class="eyebrow" style="margin:0">Engine ${eng ? eng.number : ""} · ${esc(eng ? eng.name : "")}</span>
                  <span class="badge badge-provisional">End-to-End Strategic Playbook</span>
                </div>
                <h2 style="margin-bottom:6px">${esc(pb.name)}</h2>
                <p style="margin:0; color:var(--ink-soft)">${esc(pb.when_to_deploy)}</p>
              </div>
              <button class="btn btn-sm" id="close-drawer" type="button">Close</button>
            </div>
            <div class="detail-section">
              <h4>Step-by-Step Beat Execution</h4>
              ${pb.beats
                .map(
                  (b) => `
                  <div class="plan-item" style="padding:10px 0">
                    <strong>${esc(b.beat_label)}</strong> — ${esc(b.action)}
                    <div class="quote-box" style="margin:6px 0">
                      <p class="quote-text" style="font-size:0.94rem">“${esc(b.example_line)}”</p>
                      <div class="quote-meta">Prosody / Delivery Cue: ${esc(b.prosody_cue)}</div>
                    </div>
                  </div>`
                )
                .join("")}
            </div>
            <div class="detail-section">
              <h4>Live Room Signals &amp; Counter / Recovery</h4>
              <p style="margin:0 0 8px; color:var(--ink-soft)"><strong>Live Room Signal:</strong> ${esc(pb.live_room_signals)}</p>
              <div class="nonfit-box"><strong>Counter / Failure Guard:</strong> ${esc(pb.counter_strategy)}</div>
            </div>
            <div class="detail-section">
              <h4>90-Second Spoken Drill</h4>
              <p style="margin:0; color:var(--ink-soft)">${esc(pb.drill_90s)}</p>
            </div>
            <div class="btn-row">
              <button class="btn btn-primary" id="drawer-load-playbook" type="button">+ Load All ${pb.beats.length} Beats into Talk Outline</button>
              <button class="btn" id="drawer-drill-playbook" type="button">Launch 90s Drill in Practice Lab</button>
            </div>
          `;
          document.getElementById("close-drawer").addEventListener("click", () => (drawer.hidden = true));
          document.getElementById("drawer-load-playbook").addEventListener("click", () => {
            pb.beats.forEach((b) => addTalkBeat(`${pb.name} — ${b.beat_label}`, "playbook beat", `${b.action} | Cue: ${b.prosody_cue}`));
          });
          document.getElementById("drawer-drill-playbook").addEventListener("click", () => {
            const firstMove = (pb.linked_moves && pb.linked_moves[0]) || 4;
            loadLabPreset(firstMove);
            switchView("practice");
          });
          drawer.scrollIntoView({ behavior: "smooth", block: "start" });
        })
      );

      grid.querySelectorAll("[data-load-playbook]").forEach((btn) =>
        btn.addEventListener("click", () => {
          const pb = (ma.playbooks || []).find((p) => p.id === btn.dataset.loadPlaybook);
          if (!pb) return;
          pb.beats.forEach((b) => addTalkBeat(`${pb.name} — ${b.beat_label}`, "playbook beat", `${b.action} | Cue: ${b.prosody_cue}`));
        })
      );

      grid.querySelectorAll("[data-drill-playbook]").forEach((btn) =>
        btn.addEventListener("click", () => {
          const pb = (ma.playbooks || []).find((p) => p.id === btn.dataset.drillPlaybook);
          if (!pb) return;
          const firstMove = (pb.linked_moves && pb.linked_moves[0]) || 4;
          loadLabPreset(firstMove);
          switchView("practice");
        })
      );

      grid.querySelectorAll("[data-study-subtheme]").forEach((btn) =>
        btn.addEventListener("click", () => {
          const st = (ma.subthemes || []).find((s) => s.id === btn.dataset.studySubtheme);
          if (!st) return;
          const eng = engineById.get(st.engine_id);
          const sig = st.corpus_signal || {};
          const drawer = document.getElementById("study-drawer");
          drawer.hidden = false;
          drawer.innerHTML = `
            <div class="drawer-header">
              <div>
                <div style="display:flex; gap:8px; align-items:center; margin-bottom:6px; flex-wrap:wrap">
                  <span class="eyebrow" style="margin:0">Engine ${eng ? eng.number : ""} · ${esc(eng ? eng.name : "")}</span>
                  <span class="badge badge-provisional">${sig.total_window_matches || 0} mined matches · ${sig.corpora_covered || 0}/14 corpora</span>
                </div>
                <h2 style="margin-bottom:6px">${esc(st.name)}</h2>
                <p style="margin:0; color:var(--ink-soft)">${esc(st.cognitive_mechanism)}</p>
              </div>
              <button class="btn btn-sm" id="close-drawer" type="button">Close</button>
            </div>
            <div class="detail-section">
              <h4>Linguistic &amp; Prosody Blueprint</h4>
              <p style="margin:0; color:var(--ink-soft)">${esc(st.linguistic_prosody_blueprint)}</p>
            </div>
            <div class="detail-section">
              <h4>3 Atomic Micro-Techniques</h4>
              ${st.micro_techniques
                .map(
                  (mt, idx) => `
                  <div class="plan-item" style="padding:10px 0">
                    <strong>${idx + 1}. ${esc(mt.name)}</strong>
                    <div class="quote-box" style="margin:6px 0">
                      <p class="quote-text" style="font-size:0.94rem">“${esc(mt.template)}”</p>
                      <div class="quote-meta">Delivery Cue: ${esc(mt.delivery_cue)}</div>
                    </div>
                    <p style="margin:0; font-size:0.83rem; color:var(--warn)"><strong>Failure mode:</strong> ${esc(mt.failure_mode)}</p>
                  </div>`
                )
                .join("")}
            </div>
            <div class="detail-section">
              <h4>6-Arena Cross-Transfer Matrix</h4>
              ${arenas
                .map(
                  (ar) => `
                  <p style="margin:0 0 6px; font-size:0.88rem; color:var(--ink-soft)">
                    <strong>${esc(ar.label)}:</strong> ${esc(st.cross_arena_transfer?.[ar.id] || "")}
                  </p>`
                )
                .join("")}
            </div>
            <div class="detail-section">
              <h4>Counter-Move (Defense When Deployed Against You)</h4>
              <div class="nonfit-box">${esc(st.counter_move)}</div>
            </div>
            ${
              (sig.top_excerpts || []).length
                ? `<div class="detail-section">
                    <h4>Mined Verbatim Transcript Proof (480 Local Transcripts)</h4>
                    ${sig.top_excerpts
                      .map(
                        (ex) => `
                        <div class="quote-box">
                          <p class="quote-text">“${esc(ex.excerpt)}”</p>
                          <div class="quote-meta">${esc(ex.corpus)} · ${esc(ex.file)} · ${esc(ex.start)}</div>
                        </div>`
                      )
                      .join("")}
                  </div>`
                : ""
            }
            ${
              Array.isArray(st.primary_source_proofs) && st.primary_source_proofs.length
                ? `<div class="detail-section">
                    <h4>Primary-Source Verbatim Proofs (SCOTUS &amp; Congressional Hearings · Provisional)</h4>
                    ${st.primary_source_proofs
                      .map((proof) => {
                        const portalLabel =
                          proof.portal === "oyez-scotus"
                            ? "Oyez SCOTUS"
                            : proof.portal === "govinfo-congress"
                            ? "GovInfo Congress"
                            : proof.arena || "Primary Source";
                        const metaBits = [
                          portalLabel,
                          proof.question_type,
                          proof.response_class,
                          proof.frame_stance ? `frame: ${proof.frame_stance}` : "",
                        ]
                          .filter(Boolean)
                          .join(" · ");
                        const turnsHtml = Array.isArray(proof.turns)
                          ? proof.turns
                              .map(
                                (t) =>
                                  `<p style="margin:4px 0; font-size:0.86rem"><strong>${esc(t.speaker || "Speaker")}${
                                    t.start_seconds != null ? ` @ ${Number(t.start_seconds).toFixed(1)}s` : ""
                                  }:</strong> “${esc(t.text || "")}”</p>`
                              )
                              .join("")
                          : proof.excerpt
                          ? `<p class="quote-text">“${esc(proof.excerpt)}”</p>`
                          : "";
                        return `
                        <div class="quote-box">
                          <div class="quote-meta" style="margin-bottom:6px">
                            <strong>${esc(proof.title || "Primary-Source Exchange")}</strong> · ${esc(metaBits)}
                          </div>
                          ${turnsHtml}
                        </div>`;
                      })
                      .join("")}
                  </div>`
                : ""
            }
            <div class="btn-row">
              ${(st.linked_moves || [])
                .map((num) => `<button class="btn btn-sm" data-jump-move-master="${num}" type="button">Study Move #${num}</button>`)
                .join("")}
            </div>
          `;
          document.getElementById("close-drawer").addEventListener("click", () => (drawer.hidden = true));
          drawer.querySelectorAll("[data-jump-move-master]").forEach((mbtn) =>
            mbtn.addEventListener("click", () => openMoveDrawer(Number(mbtn.dataset.jumpMoveMaster)))
          );
          drawer.scrollIntoView({ behavior: "smooth", block: "start" });
        })
      );
    } else if (libState.subtab === "patterns") {
      const items = (DATA.presentation_patterns || []).filter(
        (p) =>
          (libState.patternCategory === "all" || p.category === libState.patternCategory) &&
          (!q ||
            p.label.toLowerCase().includes(q) ||
            p.candidate_form.toLowerCase().includes(q) ||
            p.use_when.toLowerCase().includes(q))
      );
      grid.innerHTML = items
        .map(
          (p) => `
          <article class="item-card">
            <div class="item-meta">
              <span>${esc(p.category.replace(/_/g, " "))}</span>
              <span class="badge badge-provisional">${p.canonical_video_count} videos</span>
            </div>
            <h3 style="margin:0">${esc(p.label)}</h3>
            <p>${esc(p.candidate_form)}</p>
            <div class="btn-row" style="margin-top:auto">
              <button class="btn btn-sm btn-primary" data-study-pattern="${esc(p.pattern_id)}" type="button">Inspect Pattern</button>
              <button class="btn btn-sm" data-add-pattern="${esc(p.pattern_id)}" type="button">+ Add to Talk</button>
            </div>
          </article>`
        )
        .join("");
      grid.querySelectorAll("[data-study-pattern]").forEach((btn) =>
        btn.addEventListener("click", () => openPatternDrawer(btn.dataset.studyPattern))
      );
      grid.querySelectorAll("[data-add-pattern]").forEach((btn) =>
        btn.addEventListener("click", () => {
          const p = patternById.get(btn.dataset.addPattern);
          if (p) addTalkBeat(p.label, p.category.replace(/_/g, " "), p.candidate_form);
        })
      );
    } else if (libState.subtab === "triads") {
      const items = (DATA.compound_triads || []).filter(
        (t) =>
          !q ||
          t.pattern_names.join(" ").toLowerCase().includes(q) ||
          t.candidate_form.toLowerCase().includes(q)
      );
      grid.innerHTML = items
        .map(
          (t) => `
          <article class="item-card">
            <div class="item-meta">
              <span>3-Move Sequence</span>
              <span class="badge badge-neutral">${t.cooccurrence_review_count} co-occurrences</span>
            </div>
            <h3 style="margin:0">${esc(t.pattern_names.map((n) => n.replace(/_/g, " ")).join(" → "))}</h3>
            <p>${esc(t.candidate_form)}</p>
            <p style="font-size:0.82rem; color:var(--warn)"><strong>Non-fit:</strong> ${esc(t.non_fit_warning)}</p>
            <div class="btn-row" style="margin-top:auto">
              <button class="btn btn-sm btn-primary" data-add-triad="${esc(t.triad_id)}" type="button">+ Add Sequence to Talk</button>
            </div>
          </article>`
        )
        .join("");
      grid.querySelectorAll("[data-add-triad]").forEach((btn) =>
        btn.addEventListener("click", () => {
          const t = triadById.get(btn.dataset.addTriad);
          if (t) {
            addTalkBeat(
              t.pattern_names.map((n) => n.replace(/_/g, " ")).join(" → "),
              "3-move sequence",
              t.candidate_form
            );
          }
        })
      );
    } else if (libState.subtab === "concepts") {
      const items = (DATA.style_concepts || []).filter(
        (c) =>
          !q ||
          c.title.toLowerCase().includes(q) ||
          c.moment_it_matters.toLowerCase().includes(q) ||
          c.definition.toLowerCase().includes(q)
      );
      grid.innerHTML = items
        .map(
          (c) => `
          <article class="item-card">
            <div class="item-meta">
              <span>Speaking Style Concept</span>
              <span>${c.word_count.toLocaleString()} words</span>
            </div>
            <h3 style="margin:0">${esc(c.title)}</h3>
            <p>${esc(c.moment_it_matters || c.definition)}</p>
            <div class="btn-row" style="margin-top:auto">
              <button class="btn btn-sm btn-primary" data-study-concept="${esc(c.slug)}" type="button">Read Principles</button>
              <a class="btn btn-sm" href="./${esc(c.detail_url)}">Full Essay</a>
            </div>
          </article>`
        )
        .join("");
      grid.querySelectorAll("[data-study-concept]").forEach((btn) =>
        btn.addEventListener("click", () => openConceptDrawer(btn.dataset.studyConcept))
      );
    } else if (libState.subtab === "rhetoric") {
      const rfamBar = document.getElementById("rhetoric-family-bar");
      if (rfamBar) {
        rfamBar.hidden = false;
        rfamBar.querySelectorAll("[data-rfam]").forEach((btn) => {
          btn.classList.toggle("btn-dark", btn.dataset.rfam === libState.rhetoricFamily);
          btn.onclick = () => {
            libState.rhetoricFamily = btn.dataset.rfam;
            renderLibraryGrid();
          };
        });
      }
      const cards = DATA.rhetoric_persuasion_pack?.cards || [];
      const items = cards.filter(
        (c) =>
          (libState.rhetoricFamily === "all" || c.family === libState.rhetoricFamily) &&
          (!q ||
            c.title.toLowerCase().includes(q) ||
            c.structural_formula.toLowerCase().includes(q) ||
            c.ethical_use.toLowerCase().includes(q) ||
            c.propaganda_mirror.toLowerCase().includes(q) ||
            c.counter_move.toLowerCase().includes(q))
      );
      grid.innerHTML = items
        .map(
          (c) => `
          <article class="item-card">
            <div class="item-meta">
              <span>${esc(c.family.replace(/_/g, " "))}</span>
              <span class="badge badge-provisional">Two-Sided Move</span>
            </div>
            <h3 style="margin:0">${esc(c.title)}</h3>
            <p>${esc(c.structural_formula)}</p>
            <p style="font-size:0.84rem; color:var(--sage)"><strong>Ethical use:</strong> ${esc(c.ethical_use)}</p>
            <div class="btn-row" style="margin-top:auto">
              <button class="btn btn-sm btn-primary" data-study-rhetoric="${esc(c.id)}" type="button">Ethical vs. Propaganda</button>
              <button class="btn btn-sm" data-add-rhetoric="${esc(c.id)}" type="button">+ Talk</button>
            </div>
          </article>`
        )
        .join("");

      grid.querySelectorAll("[data-study-rhetoric]").forEach((btn) =>
        btn.addEventListener("click", () => {
          const card = cards.find((c) => c.id === btn.dataset.studyRhetoric);
          if (!card) return;
          const drawer = document.getElementById("study-drawer");
          drawer.hidden = false;
          drawer.innerHTML = `
            <div class="drawer-header">
              <div>
                <div style="display:flex; gap:8px; align-items:center; margin-bottom:6px; flex-wrap:wrap">
                  <span class="eyebrow" style="margin:0">${esc(card.family.replace(/_/g, " "))}</span>
                  <span class="badge badge-provisional">Two-Sided Rhetorical Framework</span>
                </div>
                <h2 style="margin-bottom:6px">${esc(card.title)}</h2>
                <p style="margin:0; color:var(--ink-soft)">${esc(card.structural_formula)}</p>
              </div>
              <button class="btn btn-sm" id="close-drawer" type="button">Close</button>
            </div>
            <div class="detail-section">
              <h4>Ethical Use (Speeches, Meetings &amp; Debates)</h4>
              <p style="margin:0; color:var(--ink-soft)">${esc(card.ethical_use)}</p>
            </div>
            <div class="detail-section">
              <h4>Propaganda / Manipulation Mirror &amp; How To Disarm It</h4>
              <div class="nonfit-box">
                <strong>How it gets abused:</strong> ${esc(card.propaganda_mirror)}<br/><br/>
                <strong>Counter-move:</strong> ${esc(card.counter_move)}
              </div>
            </div>
            <div class="detail-section">
              <h4>60-Second Spoken Drill</h4>
              <p style="margin:0; color:var(--ink-soft)">${esc(card.practice_drill)}</p>
            </div>
            <div class="detail-section">
              <h4>Non-Fit Warning</h4>
              <p style="margin:0; color:var(--ink-muted)">${esc(card.non_fit_warning)}</p>
            </div>
            <div class="btn-row">
              <button class="btn btn-primary" id="drawer-add-rhetoric" type="button">+ Add to Talk Outline</button>
            </div>
          `;
          document.getElementById("close-drawer").addEventListener("click", () => (drawer.hidden = true));
          document.getElementById("drawer-add-rhetoric").addEventListener("click", () => {
            addTalkBeat(card.title, card.family.replace(/_/g, " "), card.structural_formula);
          });
          drawer.scrollIntoView({ behavior: "smooth", block: "start" });
        })
      );

      grid.querySelectorAll("[data-add-rhetoric]").forEach((btn) =>
        btn.addEventListener("click", () => {
          const card = cards.find((c) => c.id === btn.dataset.addRhetoric);
          if (card) addTalkBeat(card.title, card.family.replace(/_/g, " "), card.structural_formula);
        })
      );
    } else if (libState.subtab === "arenas") {
      const arenaBar = document.getElementById("arena-filter-bar");
      if (arenaBar) {
        arenaBar.hidden = false;
        arenaBar.querySelectorAll("[data-arena]").forEach((btn) => {
          btn.classList.toggle("btn-dark", btn.dataset.arena === libState.arenaFilter);
          btn.onclick = () => {
            libState.arenaFilter = btn.dataset.arena;
            renderLibraryGrid();
          };
        });
      }
      renderSavedDeconstructions();
      const cards = DATA.arena_deconstruction_pack?.deconstructions || [];
      const items = cards.filter(
        (c) =>
          (libState.arenaFilter === "all" || c.arena === libState.arenaFilter) &&
          (!q ||
            c.title.toLowerCase().includes(q) ||
            c.context_setup.toLowerCase().includes(q) ||
            c.reusable_skeleton.toLowerCase().includes(q) ||
            c.turning_point.toLowerCase().includes(q))
      );
      grid.innerHTML = items
        .map(
          (c) => `
          <article class="item-card">
            <div class="item-meta">
              <span>${esc(c.arena.replace(/_/g, " "))}</span>
              <span class="badge badge-neutral">${c.turn_by_turn_moves.length} beats</span>
            </div>
            <h3 style="margin:0">${esc(c.title)}</h3>
            <p>${esc(c.context_setup)}</p>
            <p style="font-size:0.84rem; color:var(--sage)"><strong>Skeleton:</strong> ${esc(c.reusable_skeleton)}</p>
            <div class="btn-row" style="margin-top:auto">
              <button class="btn btn-sm btn-primary" data-study-arena="${esc(c.id)}" type="button">Turn-by-Turn Breakdown</button>
              <button class="btn btn-sm" data-add-arena="${esc(c.id)}" type="button">+ Talk</button>
            </div>
          </article>`
        )
        .join("");

      grid.querySelectorAll("[data-study-arena]").forEach((btn) =>
        btn.addEventListener("click", () => {
          const card = cards.find((c) => c.id === btn.dataset.studyArena);
          if (!card) return;
          const drawer = document.getElementById("study-drawer");
          drawer.hidden = false;
          drawer.innerHTML = `
            <div class="drawer-header">
              <div>
                <div style="display:flex; gap:8px; align-items:center; margin-bottom:6px; flex-wrap:wrap">
                  <span class="eyebrow" style="margin:0">${esc(card.arena.replace(/_/g, " "))}</span>
                  <span class="badge badge-provisional">6-Pass Deconstruction</span>
                </div>
                <h2 style="margin-bottom:6px">${esc(card.title)}</h2>
                <p style="margin:0; color:var(--ink-soft)">${esc(card.context_setup)}</p>
              </div>
              <button class="btn btn-sm" id="close-drawer" type="button">Close</button>
            </div>
            <div class="detail-section">
              <h4>Pass 1 — Turn-by-Turn Move Sequence</h4>
              ${card.turn_by_turn_moves
                .map(
                  (m) => `
                  <div class="plan-item" style="padding:10px 0">
                    <strong>Beat ${m.beat} · ${esc(m.move_verb)}</strong>
                    <div class="quote-box" style="margin:6px 0">
                      <p class="quote-text" style="font-size:0.94rem">“${esc(m.example_line)}”</p>
                      <div class="quote-meta">Why it works: ${esc(m.why_it_works)}</div>
                    </div>
                  </div>`
                )
                .join("")}
            </div>
            <div class="detail-section">
              <h4>Pass 2 &amp; 3 — Turning Point &amp; Delivery Mechanics</h4>
              <p style="margin:0 0 6px; color:var(--ink-soft)"><strong>10-Second Turning Point:</strong> ${esc(card.turning_point)}</p>
              <p style="margin:0; color:var(--ink-soft)"><strong>Delivery Cues:</strong> ${esc(card.delivery_cues)}</p>
            </div>
            <div class="detail-section">
              <h4>Pass 4 — Reusable [A]/[B] Skeleton</h4>
              <div class="quote-box"><p class="quote-text" style="font-size:0.95rem">${esc(card.reusable_skeleton)}</p></div>
            </div>
            <div class="detail-section">
              <h4>Pass 5 — Non-Fit Warning</h4>
              <div class="nonfit-box">${esc(card.non_fit_warning)}</div>
            </div>
            <div class="detail-section">
              <h4>Pass 6 — Immediate Transfer Drill &amp; Primary Sources</h4>
              <p style="margin:0 0 6px; color:var(--ink-soft)"><strong>Drill:</strong> ${esc(card.transfer_drill)}</p>
              <p style="margin:0; font-size:0.84rem; color:var(--ink-muted)"><strong>Study primary sources:</strong> ${esc(card.primary_sources_to_study)}</p>
            </div>
            <div class="btn-row">
              <button class="btn btn-primary" id="drawer-add-arena" type="button">+ Add Skeleton to Talk Outline</button>
            </div>
          `;
          document.getElementById("close-drawer").addEventListener("click", () => (drawer.hidden = true));
          document.getElementById("drawer-add-arena").addEventListener("click", () => {
            addTalkBeat(card.title, card.arena.replace(/_/g, " "), card.reusable_skeleton);
          });
          drawer.scrollIntoView({ behavior: "smooth", block: "start" });
        })
      );

      grid.querySelectorAll("[data-add-arena]").forEach((btn) =>
        btn.addEventListener("click", () => {
          const card = cards.find((c) => c.id === btn.dataset.addArena);
          if (card) addTalkBeat(card.title, card.arena.replace(/_/g, " "), card.reusable_skeleton);
        })
      );
    } else if (libState.subtab === "synthesis") {
      const syn = DATA.deep_synthesis;
      const adv = DATA.adversarial_analysis || {};
      const advT = adv.totals || {};
      const advEx = (adv.featured_exchanges || []).slice(0, 4);
      const t = syn?.totals || {};
      const tensions = (syn?.concept_tensions || []).filter(
        (ct) =>
          !q ||
          ct.tension.toLowerCase().includes(q) ||
          ct.decision_rule.toLowerCase().includes(q)
      );
      const chains = (syn?.top_move_trigrams || []).slice(0, 6);
      const univ = (syn?.move_universality || []).slice(0, 6);

      grid.innerHTML = `
        <article class="item-card" style="grid-column: 1 / -1">
          <div class="item-meta">
            <span>Cross-Corpus Quantitative Summary</span>
            <span class="badge badge-provisional">${t.corpora_analyzed || 14} corpora · ${t.transcripts_analyzed || 480} transcripts</span>
          </div>
          <h3 style="margin:0">${(t.total_words || 0).toLocaleString()} Words &amp; ${(t.total_cues_analyzed || 0).toLocaleString()} Cues Analyzed</h3>
          <div class="acoustic-metrics" style="margin-top:4px">
            <div class="acoustic-metric"><div class="acoustic-metric-val">${t.median_wpm ?? "—"} WPM</div><div class="acoustic-metric-lbl">Median speaking rate</div></div>
            <div class="acoustic-metric"><div class="acoustic-metric-val">${(t.compression_spikes || 0).toLocaleString()}</div><div class="acoustic-metric-lbl">Setup→Punchline spikes</div></div>
            <div class="acoustic-metric"><div class="acoustic-metric-val">${(t.pauses_ge_600ms || 0).toLocaleString()}</div><div class="acoustic-metric-lbl">Cue pauses &ge;0.6s</div></div>
            <div class="acoustic-metric"><div class="acoustic-metric-val">${(t.pauses_ge_1200ms || 0).toLocaleString()}</div><div class="acoustic-metric-lbl">Deep pauses &ge;1.2s</div></div>
          </div>
        </article>

        ${
          advT.primary_transcripts
            ? `
            <article class="item-card" style="grid-column: 1 / -1">
              <div class="item-meta">
                <span>Horizon 1 · Primary-Source Adversarial Turn Analysis (SCOTUS &amp; U.S. Senate)</span>
                <span class="badge badge-sage">${advT.primary_transcripts} primary transcripts · ${(advT.total_turns || 0).toLocaleString()} speaker turns</span>
              </div>
              <h3 style="margin:0">${(advT.total_words || 0).toLocaleString()} Primary-Source Words · ${advT.interruption_cutoffs || 0} Cutoffs · ${advT.hypothetical_stress_tests || 0} Hypothetical Stress-Tests · ${advT.binary_record_locks || 0} Binary Locks</h3>
              <div style="display:grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap:12px; margin-top:10px">
                ${advEx
                  .map(
                    (ex) => `
                    <div class="quote-box" style="margin:0">
                      <div class="quote-meta" style="margin-bottom:6px"><strong>${esc(ex.title)}</strong> · ${esc(ex.question_type.replace(/_/g, " "))} → ${esc(ex.response_class.replace(/_/g, " "))}</div>
                      ${ex.turns
                        .map(
                          (tr) => `<p style="margin:0 0 6px; font-size:0.84rem"><strong>${esc(tr.speaker)}:</strong> “${esc(tr.text)}”</p>`
                        )
                        .join("")}
                    </div>`
                  )
                  .join("")}
              </div>
            </article>`
            : ""
        }

        <article class="item-card" style="grid-column: 1 / -1">
          <div class="item-meta">
            <span>Universal Invariants (Cross-Corpus)</span>
            <span class="badge badge-sage">Top 6 Structural Families</span>
          </div>
          <div class="tag-row">
            ${univ
              .map(
                (m) =>
                  `<span class="tag">${esc(m.label)}: ${m.corpora_count}/${t.corpora_analyzed} corpora (${m.transcript_count} files)</span>`
              )
              .join("")}
          </div>
        </article>

        ${chains
          .map(
            (tri, idx) => `
            <article class="item-card">
              <div class="item-meta">
                <span>Recurring 3-Move Chain</span>
                <span class="badge badge-neutral">${tri.corpora_count} corpora · ${tri.transcript_count} files</span>
              </div>
              <h3 style="margin:0; font-size:1rem">${esc(tri.chain.join(" → "))}</h3>
              <div class="btn-row" style="margin-top:auto">
                <button class="btn btn-sm btn-primary" data-add-chain="${idx}" type="button">+ Add Chain to Talk</button>
              </div>
            </article>`
          )
          .join("")}

        ${tensions
          .map(
            (ct) => `
            <article class="item-card">
              <div class="item-meta">
                <span>Concept-Tension Decision Rule</span>
                <span class="badge badge-sage">Tradeoff</span>
              </div>
              <h3 style="margin:0">${esc(ct.tension)}</h3>
              <p style="font-size:0.86rem"><strong>Decision rule:</strong> ${esc(ct.decision_rule)}</p>
              <div class="btn-row" style="margin-top:auto">
                ${(ct.linked_moves || [])
                  .map((num) => `<button class="btn btn-sm" data-jump-move-syn="${num}" type="button">Move #${num}</button>`)
                  .join("")}
              </div>
            </article>`
          )
          .join("")}
      `;

      grid.querySelectorAll("[data-add-chain]").forEach((btn) =>
        btn.addEventListener("click", () => {
          const tri = chains[Number(btn.dataset.addChain)];
          if (tri) addTalkBeat(tri.chain.join(" → "), "3-move chain", `Observed across ${tri.corpora_count} corpora (${tri.transcript_count} transcripts).`);
        })
      );
      grid.querySelectorAll("[data-jump-move-syn]").forEach((btn) =>
        btn.addEventListener("click", () => openMoveDrawer(Number(btn.dataset.jumpMoveSyn)))
      );
    } else if (libState.subtab === "archetypes") {
      const sa = DATA.speaker_archetypes || {};
      const arenas = sa.arena_signatures || [];
      const roles = sa.role_signatures || [];
      const allArchetypes = sa.archetypes || [];
      const totals = sa.totals || {};
      const totalWordsM = totals.total_words ? `${(totals.total_words / 1_000_000).toFixed(2)}M` : "—";
      const promotedJobs = sa.promoted_jobs ?? DATA.counts?.promoted_jobs ?? 0;
      const totalJobs = sa.total_jobs ?? DATA.counts?.communication_jobs ?? 18;
      const fmtNull = (val, suffix = "") => (val === null || val === undefined ? "—" : `${val}${suffix}`);

      const filteredArchetypes = allArchetypes.filter((a) => {
        if (libState.archetypeArena !== "all" && a.arena_fit !== libState.archetypeArena) return false;
        if (!q) return true;
        return (
          (a.name || "").toLowerCase().includes(q) ||
          (a.arena_label || "").toLowerCase().includes(q) ||
          (a.role_fit || "").toLowerCase().includes(q) ||
          (a.core_mechanism || "").toLowerCase().includes(q) ||
          (a.non_fit_boundary || "").toLowerCase().includes(q) ||
          (a.recommended_moves || []).join(" ").toLowerCase().includes(q)
        );
      });

      const visibleRoles =
        libState.archetypeArena === "all"
          ? roles
          : roles.filter((r) => r.arena_id === libState.archetypeArena);

      grid.innerHTML = `
        <article class="item-card" id="archetype-signature-matrix" style="grid-column: 1 / -1">
          <div class="item-meta">
            <span>Quantitative Arena &amp; Role Behavioral Signatures</span>
            <span class="badge badge-provisional">${totals.total_transcripts || 585} transcripts · ${totalWordsM} words · Provisional · ${promotedJobs}/${totalJobs} promoted</span>
          </div>
          <h3 style="margin:0 0 6px">Cross-Arena Behavioral Signature Matrix (${arenas.length} Canonical Arenas · ${roles.length} Speaker Roles)</h3>
          <p style="margin:0 0 8px; font-size:0.86rem; color:var(--ink-soft)">
            Computed deterministically across ${totals.primary_transcripts || 105} primary-source portal transcripts + ${totals.youtube_transcripts || 480} YouTube transcripts.
            Arenas without audio timestamps display <code>—</code> for WPM and pause rates rather than fabricated zeros.
          </p>
          <div class="sig-table-wrap">
            <table class="sig-table">
              <thead>
                <tr>
                  <th>Arena</th>
                  <th>Files</th>
                  <th>Med Turn</th>
                  <th>Med Sent</th>
                  <th>Med WPM</th>
                  <th>Pauses &ge;0.6s/1k</th>
                  <th>Anchors/1k</th>
                  <th>Questions/1k</th>
                  <th>Pivots/1k</th>
                  <th>Cutoffs/1k</th>
                  <th>We-Ratio</th>
                </tr>
              </thead>
              <tbody>
                ${arenas
                  .map(
                    (a) => `
                    <tr class="${libState.archetypeArena === a.arena_id ? "is-active-arena" : ""}">
                      <td><strong>${esc(a.label)}</strong></td>
                      <td class="num">${a.transcript_count}</td>
                      <td class="num">${fmtNull(a.median_turn_words, "w")}</td>
                      <td class="num">${fmtNull(a.median_sentence_words, "w")}</td>
                      <td class="num">${fmtNull(a.median_wpm)}</td>
                      <td class="num">${fmtNull(a.pauses_ge_600ms_per_1k)}</td>
                      <td class="num">${fmtNull(a.anchor_rate_per_1k)}</td>
                      <td class="num">${fmtNull(a.question_rate_per_1k)}</td>
                      <td class="num">${fmtNull(a.frame_pivot_rate_per_1k)}</td>
                      <td class="num">${fmtNull(a.interruption_rate_per_1k)}</td>
                      <td class="num">${typeof a.pronoun_we_ratio === "number" ? a.pronoun_we_ratio.toFixed(2) : "—"}</td>
                    </tr>`
                  )
                  .join("")}
              </tbody>
            </table>
          </div>
          <details style="margin-top:8px">
            <summary style="cursor:pointer; font-size:0.85rem; font-weight:600; color:var(--ink)">
              Role Behavioral Signatures (${visibleRoles.length} ${libState.archetypeArena === "all" ? "across all arenas" : "in selected arena"})
            </summary>
            <div class="sig-table-wrap" style="margin-top:8px">
              <table class="sig-table">
                <thead>
                  <tr>
                    <th>Speaker Role</th>
                    <th>Turns</th>
                    <th>Med Turn</th>
                    <th>Questions/1k</th>
                    <th>Hypotheticals/1k</th>
                    <th>Binary Locks/1k</th>
                    <th>Premise Sep/1k</th>
                    <th>Hedges/1k</th>
                    <th>Anchors/1k</th>
                  </tr>
                </thead>
                <tbody>
                  ${visibleRoles
                    .map(
                      (r) => `
                      <tr>
                        <td><strong>${esc(r.label)}</strong></td>
                        <td class="num">${r.turn_count}</td>
                        <td class="num">${fmtNull(r.median_turn_words, "w")}</td>
                        <td class="num">${fmtNull(r.question_rate_per_1k)}</td>
                        <td class="num">${fmtNull(r.hypothetical_rate_per_1k)}</td>
                        <td class="num">${fmtNull(r.binary_lock_rate_per_1k)}</td>
                        <td class="num">${fmtNull(r.premise_separation_rate_per_1k)}</td>
                        <td class="num">${fmtNull(r.hedge_rate_per_1k)}</td>
                        <td class="num">${fmtNull(r.anchor_rate_per_1k)}</td>
                      </tr>`
                    )
                    .join("")}
                </tbody>
              </table>
            </div>
          </details>
          <p style="margin:8px 0 0; font-size:0.79rem; color:var(--ink-muted)">
            <strong>Epistemic boundary:</strong> ${esc(sa.claim_boundary || "Provisional descriptive signatures only; 0/18 communication jobs promoted.")}
          </p>
        </article>

        ${filteredArchetypes
          .map((a) => {
            const sm = a.signature_metrics || {};
            return `
            <article class="item-card" data-archetype-card="${esc(a.id)}">
              <div class="item-meta">
                <span>${esc(a.arena_label || a.arena_fit)} · ${esc((a.role_fit || "").replace(/_/g, " "))}</span>
                <span class="badge badge-provisional">Provisional</span>
              </div>
              <h3 style="margin:0">${esc(a.name)}</h3>
              <div style="margin:4px 0 6px">
                <span class="badge badge-neutral">Engine: ${esc((a.primary_engine || "").replace(/_/g, " "))}</span>
              </div>
              <p style="font-size:0.86rem; margin:0 0 8px">${esc(a.core_mechanism)}</p>
              <div class="arch-metrics-grid">
                <div class="arch-metric-pill">
                  <strong>${sm.source_transcripts ?? "—"} files</strong>
                  <span>Source corpus</span>
                </div>
                <div class="arch-metric-pill">
                  <strong>${fmtNull(sm.median_turn_words, "w")}</strong>
                  <span>Median turn</span>
                </div>
                <div class="arch-metric-pill">
                  <strong>${fmtNull(sm.key_metric_value)}</strong>
                  <span>${esc(sm.key_metric_label || "Key metric")}</span>
                </div>
              </div>
              <div class="nonfit-box" style="margin:8px 0; font-size:0.82rem">
                <strong>Non-Fit Warning:</strong> ${esc(a.non_fit_boundary)}
              </div>
              <div class="btn-row" style="margin-top:auto">
                <button class="btn btn-sm btn-primary" data-study-archetype="${esc(a.id)}" type="button">Inspect Archetype</button>
                <button class="btn btn-sm" data-add-archetype="${esc(a.id)}" type="button">+ Add to Talk</button>
                <button class="btn btn-sm btn-dark" data-spar-archetype="${esc(a.persona_id || "congress_chair")}" type="button">Spar This Arena →</button>
              </div>
            </article>`;
          })
          .join("")}
      `;

      grid.querySelectorAll("[data-study-archetype]").forEach((btn) =>
        btn.addEventListener("click", () => openArchetypeDrawer(btn.dataset.studyArchetype))
      );
      grid.querySelectorAll("[data-add-archetype]").forEach((btn) =>
        btn.addEventListener("click", () => {
          const arch = allArchetypes.find((x) => x.id === btn.dataset.addArchetype);
          if (arch) {
            addTalkBeat(
              arch.name,
              `Archetype (${arch.arena_label || arch.arena_fit})`,
              `${arch.core_mechanism} Move: ${(arch.recommended_moves || [])[0] || ""}`
            );
          }
        })
      );
      grid.querySelectorAll("[data-spar-archetype]").forEach((btn) =>
        btn.addEventListener("click", () => {
          const pid = btn.dataset.sparArchetype;
          switchView("practice");
          if (typeof launchSparringPersona === "function") {
            launchSparringPersona(pid, true);
          }
        })
      );
    } else if (libState.subtab === "proofs") {
      const idx = DATA.evidence_search_index || {};
      const allExcerpts = Array.isArray(idx.excerpts) ? idx.excerpts : [];
      const filtered = allExcerpts.filter((ex) => {
        if (libState.proofArena !== "all" && ex.arena !== libState.proofArena) return false;
        if (libState.proofFamily !== "all" && ex.move_family !== libState.proofFamily) return false;
        if (libState.proofSourceType !== "all" && ex.source_type !== libState.proofSourceType) return false;
        if (libState.proofCorpus !== "all" && ex.corpus !== libState.proofCorpus) return false;
        if (q) {
          const hay = [
            ex.quote,
            ex.speaker,
            ex.corpus,
            ex.arena_label,
            ex.move_label,
            ex.move_family,
            ex.source_title,
            ex.source_id,
            ex.source_file,
            ex.turning_point_tag,
          ]
            .filter(Boolean)
            .join(" ")
            .toLowerCase();
          if (!hay.includes(q)) return false;
        }
        return true;
      });

      const shown = filtered.slice(0, libState.proofLimit);
      const countEl = document.getElementById("proof-finder-count");
      if (countEl) {
        countEl.textContent = `${filtered.length} matching (showing ${shown.length} of ${allExcerpts.length})`;
      }

      if (shown.length === 0) {
        grid.innerHTML = `<div class="panel-card" style="grid-column:1/-1"><p style="margin:0; color:var(--ink-muted)">No verified excerpts match the current filters. Click <strong>Reset Filters</strong> to view all ${allExcerpts.length} disk-verified excerpts.</p></div>`;
      } else {
        const cardsHtml = shown
          .map((ex) => {
            const srcBadge = ex.source_type === "primary" ? "Primary Portal" : "YouTube Corpus";
            const srcClass = ex.source_type === "primary" ? "badge-sage" : "badge-neutral";
            const tsLabel =
              ex.start_seconds != null && Number.isFinite(Number(ex.start_seconds))
                ? ` · ${Math.floor(Number(ex.start_seconds) / 60)}:${String(Math.floor(Number(ex.start_seconds) % 60)).padStart(2, "0")}`
                : "";
            return `
            <article class="item-card" data-proof-card="${esc(ex.id)}">
              <div class="item-meta" style="flex-wrap:wrap; gap:6px">
                <span class="badge ${srcClass}">${esc(srcBadge)}</span>
                <span class="badge badge-neutral">${esc(ex.arena_label || ex.arena)}</span>
                <span class="badge badge-provisional">Provisional</span>
              </div>
              <div style="display:flex; gap:6px; flex-wrap:wrap; margin:4px 0">
                <span class="badge badge-sage">${esc(ex.move_label || ex.move_family)}</span>
                ${ex.turning_point_tag ? `<span class="badge badge-neutral">${esc(String(ex.turning_point_tag).replace(/_/g, " "))}</span>` : ""}
              </div>
              <div class="quote-box" style="margin:6px 0">
                <p class="quote-text" style="font-size:0.92rem">“${esc(ex.quote)}”</p>
                <div class="quote-meta">${esc(ex.speaker || "Speaker")} · ${esc(ex.source_title || ex.source_id)}${esc(tsLabel)}</div>
              </div>
              <div class="proof-citation">${esc(ex.corpus)} / ${esc(ex.source_file)}</div>
              <div class="btn-row" style="margin-top:auto">
                <button class="btn btn-sm btn-primary" data-add-proof="${esc(ex.id)}" type="button">+ Add to Talk</button>
                <button class="btn btn-sm" data-copy-proof="${esc(ex.id)}" type="button">Copy Quote</button>
              </div>
            </article>`;
          })
          .join("");

        const remaining = filtered.length - shown.length;
        const loadMoreHtml =
          remaining > 0
            ? `<div class="proof-load-more-wrap"><button class="btn" id="btn-proof-load-more" type="button">Load More Verified Proofs (${remaining} remaining)</button></div>`
            : "";

        grid.innerHTML = cardsHtml + loadMoreHtml;

        const excerptById = new Map(shown.map((e) => [e.id, e]));
        grid.querySelectorAll("[data-add-proof]").forEach((btn) =>
          btn.addEventListener("click", () => {
            const ex = excerptById.get(btn.dataset.addProof);
            if (!ex) return;
            addTalkBeat(
              `${ex.move_label || ex.move_family} — ${ex.speaker || ex.corpus}`,
              `verified proof (${ex.arena_label || ex.arena})`,
              `“${ex.quote}” [${ex.corpus} / ${ex.source_file}]`
            );
          })
        );
        grid.querySelectorAll("[data-copy-proof]").forEach((btn) =>
          btn.addEventListener("click", async () => {
            const ex = excerptById.get(btn.dataset.copyProof);
            if (!ex) return;
            const cite = `“${ex.quote}” — ${ex.speaker || "Speaker"} (${ex.source_title || ex.source_id}; ${ex.corpus} / ${ex.source_file})`;
            try {
              await navigator.clipboard.writeText(cite);
              toast("Copied verbatim quote & disk citation.");
            } catch {
              toast("Clipboard unavailable.");
            }
          })
        );
        document.getElementById("btn-proof-load-more")?.addEventListener("click", () => {
          libState.proofLimit += 30;
          renderLibraryGrid();
        });
      }
    } else if (libState.subtab === "masterclasses") {
      const allMcs = getMasterclassesList();
      const filtered = allMcs.filter((mc) => {
        if (libState.masterclassArena !== "all" && mc.arena !== libState.masterclassArena) return false;
        if (q) {
          const hay = [
            mc.title,
            mc.subtitle,
            mc.arena_label,
            mc.portal,
            mc.source_title,
            mc.executive_takeaway,
            ...(mc.beats || []).map((b) => `${b.speaker} ${b.tactic_label} ${b.quote}`),
          ]
            .join(" ")
            .toLowerCase();
          if (!hay.includes(q)) return false;
        }
        return true;
      });
      if (!filtered.length) {
        grid.innerHTML = `<div class="panel-card" style="grid-column:1/-1"><p style="margin:0; color:var(--ink-muted)">No masterclasses match the current arena filter or search query.</p></div>`;
      } else {
        grid.innerHTML = filtered
          .map((mc) => {
            const prog = (store.masterclassProgress && store.masterclassProgress[mc.id]) || null;
            const isActive = mc.id === libState.activeMasterclassId;
            return `
            <article class="item-card" data-masterclass-card="${esc(mc.id)}" ${isActive ? 'style="border-color: var(--sage)"' : ""}>
              <div class="item-meta">
                <span>${esc(mc.arena_label || mc.arena)}</span>
                <span class="badge badge-sage">${esc(mc.beat_count || (mc.beats || []).length)} Beats · 100% Verbatim</span>
              </div>
              <div style="display:flex; gap:6px; flex-wrap:wrap; margin-bottom:6px">
                <span class="badge badge-provisional">Provisional · 0/18 Promoted</span>
                ${prog && prog.answered ? `<span class="badge badge-neutral">Score: ${prog.correct}/${prog.answered}</span>` : ""}
              </div>
              <h3 style="margin:0">${esc(mc.title)}</h3>
              <p style="margin:0; font-size:0.84rem; color:var(--ink-muted)">${esc(mc.subtitle || mc.source_title)}</p>
              <p style="font-size:0.86rem">${esc(mc.executive_takeaway)}</p>
              <div class="proof-citation">${esc(mc.portal)} / ${esc(mc.source_file)}</div>
              <div class="btn-row" style="margin-top:auto">
                <button class="btn btn-sm btn-primary" data-launch-masterclass="${esc(mc.id)}" type="button">
                  ${isActive ? "Active in Viewer" : "Step Through Beats →"}
                </button>
              </div>
            </article>`;
          })
          .join("");

        grid.querySelectorAll("[data-launch-masterclass]").forEach((btn) =>
          btn.addEventListener("click", () => {
            libState.activeMasterclassId = btn.dataset.launchMasterclass;
            libState.mcBeatIdx = 0;
            renderMasterclassViewer();
            renderLibraryGrid();
            document.getElementById("masterclass-viewer-panel")?.scrollIntoView({ behavior: "smooth", block: "start" });
          })
        );
      }
    } else if (libState.subtab === "jobs") {
      const items = DATA.communication_jobs.filter(
        (j) =>
          !q ||
          j.label.toLowerCase().includes(q) ||
          j.communication_problem.toLowerCase().includes(q) ||
          j.repeatable_form.toLowerCase().includes(q)
      );
      grid.innerHTML = items
        .map(
          (j) => `
          <article class="item-card">
            <div class="item-meta">
              <span>${esc(j.canonical_job)}</span>
              <span class="badge badge-provisional">Provisional</span>
            </div>
            <h3 style="margin:0">${esc(j.label)}</h3>
            <p>${esc(j.communication_problem)}</p>
            <p style="font-size:0.84rem; color:var(--ink-muted)"><strong>Form:</strong> ${esc(j.repeatable_form)}</p>
            <div class="btn-row" style="margin-top:auto">
              <button class="btn btn-sm btn-primary" data-study-job="${esc(j.canonical_job)}" type="button">
                Inspect Quotes &amp; Limits (${j.examples.length})
              </button>
            </div>
          </article>`
        )
        .join("");

      grid.querySelectorAll("[data-study-job]").forEach((btn) =>
        btn.addEventListener("click", () => openJobDrawer(btn.dataset.studyJob))
      );
    } else {
      const items = DATA.curricula.filter(
        (c) => !q || c.title.toLowerCase().includes(q) || c.summary.toLowerCase().includes(q)
      );
      grid.innerHTML = items
        .map(
          (c) => `
          <article class="item-card">
            <div class="item-meta">
              <span>Curriculum ${String(c.number).padStart(2, "0")}</span>
              <span class="badge badge-sage">${c.session_count} sessions</span>
            </div>
            <h3 style="margin:0">${esc(c.title)}</h3>
            <p>${esc(c.summary)}</p>
            <div class="btn-row" style="margin-top:auto">
              <button class="btn btn-sm btn-primary" data-study-curr="${esc(c.slug)}" type="button">View Sessions</button>
              <a class="btn btn-sm" href="./${esc(c.reader_anchor)}">Full Reader</a>
            </div>
          </article>`
        )
        .join("");

      grid.querySelectorAll("[data-study-curr]").forEach((btn) =>
        btn.addEventListener("click", () => openCurriculumDrawer(btn.dataset.studyCurr))
      );
    }
  }

  function openMasterPlaybookDrawer(playbookId) {
    const ma = DATA.master_architecture || {};
    const pb = (ma.playbooks || []).find((p) => p.id === playbookId);
    if (!pb) return;
    const eng = (ma.engines || []).find((e) => e.id === pb.engine_id);
    const drawer = document.getElementById("study-drawer");
    if (!drawer) return;
    drawer.hidden = false;
    drawer.innerHTML = `
      <div class="drawer-header">
        <div>
          <div style="display:flex; gap:8px; align-items:center; margin-bottom:6px; flex-wrap:wrap">
            <span class="eyebrow" style="margin:0">Engine ${eng ? eng.number : ""} · ${esc(eng ? eng.name : "")}</span>
            <span class="badge badge-provisional">End-to-End Strategic Playbook · Provisional</span>
          </div>
          <h2 style="margin-bottom:6px">${esc(pb.name)}</h2>
          <p style="margin:0; color:var(--ink-soft)">${esc(pb.when_to_deploy)}</p>
        </div>
        <button class="btn btn-sm" id="close-drawer" type="button">Close</button>
      </div>
      <div class="detail-section">
        <h4>Step-by-Step Beat Execution</h4>
        ${(pb.beats || [])
          .map(
            (b) => `
            <div class="plan-item" style="padding:10px 0">
              <strong>${esc(b.beat_label)}</strong> — ${esc(b.action)}
              <div class="quote-box" style="margin:6px 0">
                <p class="quote-text" style="font-size:0.94rem">“${esc(b.example_line)}”</p>
                <div class="quote-meta">Prosody / Delivery Cue: ${esc(b.prosody_cue)}</div>
              </div>
            </div>`
          )
          .join("")}
      </div>
      <div class="detail-section">
        <h4>Live Room Signals &amp; Counter / Recovery</h4>
        <p style="margin:0 0 8px; color:var(--ink-soft)"><strong>Live Room Signal:</strong> ${esc(pb.live_room_signals)}</p>
        <div class="nonfit-box"><strong>Counter / Failure Guard:</strong> ${esc(pb.counter_strategy)}</div>
      </div>
      <div class="detail-section">
        <h4>90-Second Spoken Drill</h4>
        <p style="margin:0; color:var(--ink-soft)">${esc(pb.drill_90s)}</p>
      </div>
      <div class="btn-row">
        <button class="btn btn-primary" id="drawer-load-playbook" type="button">+ Load All ${(pb.beats || []).length} Beats into Talk Outline</button>
        <button class="btn" id="drawer-drill-playbook" type="button">Launch 90s Drill in Practice Lab</button>
      </div>
    `;
    document.getElementById("close-drawer")?.addEventListener("click", () => (drawer.hidden = true));
    document.getElementById("drawer-load-playbook")?.addEventListener("click", () => {
      (pb.beats || []).forEach((b) =>
        addTalkBeat(`${pb.name} — ${b.beat_label}`, "playbook beat", `${b.action} | Cue: ${b.prosody_cue}`)
      );
    });
    document.getElementById("drawer-drill-playbook")?.addEventListener("click", () => {
      const firstMove = (pb.linked_moves && pb.linked_moves[0]) || 4;
      loadLabPreset(firstMove);
      switchView("practice");
    });
    drawer.scrollIntoView({ behavior: "smooth", block: "start" });
  }

  function openArchetypeDrawer(archId) {
    const sa = DATA.speaker_archetypes || {};
    const arch = (sa.archetypes || []).find((a) => a.id === archId);
    if (!arch) return;
    const sm = arch.signature_metrics || {};
    const drawer = document.getElementById("study-drawer");
    drawer.hidden = false;
    drawer.innerHTML = `
      <div class="drawer-header">
        <div>
          <div style="display:flex; gap:8px; align-items:center; margin-bottom:6px; flex-wrap:wrap">
            <span class="eyebrow" style="margin:0">${esc(arch.arena_label || arch.arena_fit)} · ${esc((arch.role_fit || "").replace(/_/g, " "))}</span>
            <span class="badge badge-provisional">Provisional</span>
            <span class="badge badge-neutral">Engine: ${esc((arch.primary_engine || "").replace(/_/g, " "))}</span>
          </div>
          <h2 style="margin-bottom:6px">${esc(arch.name)}</h2>
          <p style="margin:0; color:var(--ink-soft)">${esc(arch.core_mechanism)}</p>
        </div>
        <button class="btn btn-sm" id="close-drawer" type="button">Close</button>
      </div>

      <div class="detail-section">
        <h4>Quantitative Signature</h4>
        <div class="arch-metrics-grid">
          <div class="arch-metric-pill">
            <strong>${sm.source_transcripts ?? "—"}</strong>
            <span>Source transcripts</span>
          </div>
          <div class="arch-metric-pill">
            <strong>${sm.median_turn_words ?? "—"}w</strong>
            <span>Median turn words</span>
          </div>
          <div class="arch-metric-pill">
            <strong>${esc((sm.dominant_move_family || "—").replace(/_/g, " "))}</strong>
            <span>Dominant move family</span>
          </div>
          <div class="arch-metric-pill">
            <strong>${sm.key_metric_value ?? "—"}</strong>
            <span>${esc(sm.key_metric_label || "Key metric")}</span>
          </div>
        </div>
      </div>

      <div class="detail-section">
        <h4>Observable Behavioral Markers</h4>
        <ul style="margin:0; padding-left:18px; color:var(--ink-soft)">
          ${(arch.observable_markers || []).map((m) => `<li style="margin-bottom:4px">${esc(m)}</li>`).join("")}
        </ul>
      </div>

      <div class="detail-section">
        <h4>Real Verbatim Transcript Excerpts (${(arch.example_excerpts || []).length})</h4>
        ${(arch.example_excerpts || [])
          .map(
            (ex) => `
            <div class="quote-box">
              <div class="quote-meta"><strong>${esc(ex.speaker)}</strong> · <code>${esc(ex.source_id)}</code> · ${esc((ex.arena || "").replace(/_/g, " "))}</div>
              <p class="quote-text">“${esc(ex.quote)}”</p>
            </div>`
          )
          .join("")}
      </div>

      <div class="detail-section">
        <h4>Recommended Practice Moves</h4>
        <ul style="margin:0; padding-left:18px; color:var(--ink-soft)">
          ${(arch.recommended_moves || []).map((m) => `<li style="margin-bottom:4px">${esc(m)}</li>`).join("")}
        </ul>
      </div>

      <div class="detail-section">
        <h4>Non-Fit Boundary</h4>
        <div class="nonfit-box">${esc(arch.non_fit_boundary)}</div>
      </div>

      <div class="detail-section">
        <h4>Provisional Epistemic Boundary</h4>
        <p style="margin:0; font-size:0.84rem; color:var(--ink-muted)">
          ${esc(sa.claim_boundary || "Provisional descriptive behavioral signature; 0/18 communication jobs promoted until real human pilot gates close.")}
        </p>
      </div>

      <div class="btn-row" style="margin-top:14px">
        <button class="btn btn-sm" id="drawer-add-archetype" type="button">+ Add to Talk</button>
        <button class="btn btn-sm btn-primary" id="drawer-spar-archetype" type="button">Spar This Arena →</button>
      </div>
    `;
    document.getElementById("close-drawer").addEventListener("click", () => {
      drawer.hidden = true;
    });
    document.getElementById("drawer-add-archetype")?.addEventListener("click", () => {
      addTalkBeat(
        arch.name,
        `Archetype (${arch.arena_label || arch.arena_fit})`,
        `${arch.core_mechanism} Move: ${(arch.recommended_moves || [])[0] || ""}`
      );
    });
    document.getElementById("drawer-spar-archetype")?.addEventListener("click", () => {
      drawer.hidden = true;
      switchView("practice");
      if (typeof launchSparringPersona === "function") {
        launchSparringPersona(arch.persona_id || "congress_chair", true);
      }
    });
    drawer.scrollIntoView({ behavior: "smooth", block: "nearest" });
  }

  function openMoveDrawer(moveNum) {
    const move = approachByNum.get(moveNum);
    if (!move) return;
    const jobs = move.linked_jobs.map((k) => jobByKey.get(k)).filter(Boolean);
    const drawer = document.getElementById("study-drawer");
    drawer.hidden = false;
    drawer.innerHTML = `
      <div class="drawer-header">
        <div>
          <p class="eyebrow">Concrete Speaking Move #${move.number}</p>
          <h2 style="margin-bottom:6px">${esc(move.title)}</h2>
          <p style="margin:0; color:var(--ink-soft)">${esc(move.summary)}</p>
        </div>
        <button class="btn btn-sm" id="close-drawer" type="button">Close</button>
      </div>

      <div class="detail-section">
        <h4>${esc(move.principle.heading)}</h4>
        <p style="margin:0; color:var(--ink-soft)">${esc(move.principle.excerpt)}</p>
      </div>

      ${
        move.worked_application.excerpt
          ? `<div class="detail-section">
              <h4>${esc(move.worked_application.heading || "Worked Application")}</h4>
              <p style="margin:0; color:var(--ink-soft)">${esc(move.worked_application.excerpt)}</p>
            </div>`
          : ""
      }

      ${
        move.when_it_goes_wrong.excerpt
          ? `<div class="detail-section">
              <h4>Non-Fit &amp; Misuse Warning</h4>
              <div class="nonfit-box">${esc(move.when_it_goes_wrong.excerpt)}</div>
            </div>`
          : ""
      }

      ${
        move.practice_drill.excerpt
          ? `<div class="detail-section">
              <h4>${esc(move.practice_drill.heading || "Practice Drill")}</h4>
              <p style="margin:0; color:var(--ink-soft)">${esc(move.practice_drill.excerpt)}</p>
            </div>`
          : ""
      }

      ${
        jobs.length
          ? `<div class="detail-section">
              <h4>Paired Fixed-Corpus Evidence (best-speech-analysis)</h4>
              ${jobs
                .map(
                  (j) => `
                  <div style="margin-bottom:14px">
                    <div style="display:flex; align-items:center; gap:8px; flex-wrap:wrap; margin-bottom:6px">
                      <strong>${esc(j.label)}</strong>
                      <span class="badge badge-provisional">${esc(j.evidence_level.replace(/_/g, " "))}</span>
                    </div>
                    <p style="margin:0 0 6px; font-size:0.9rem; color:var(--ink-soft)">${esc(j.mechanism_hypothesis)}</p>
                    ${j.examples
                      .slice(0, 2)
                      .map(
                        (ex) => `
                        <div class="quote-box">
                          <p class="quote-text">“${esc(ex.quote)}”</p>
                          <div class="quote-meta">
                            ${esc(ex.title)} · ${ex.start_seconds != null ? `${Math.round(ex.start_seconds)}s` : ""} ·
                            <a href="${esc(ex.source_url)}" target="_blank" rel="noopener noreferrer">Watch timestamped clip</a>
                          </div>
                        </div>`
                      )
                      .join("")}
                    <p style="margin:6px 0 0; font-size:0.82rem; color:var(--ink-muted)">
                      <strong>Claim boundary:</strong> ${esc(j.claim_boundary)}
                    </p>
                  </div>`
                )
                .join("")}
            </div>`
          : ""
      }

      <div class="btn-row">
        <button class="btn btn-primary" id="drawer-practice-btn" type="button">Practice This Move in Lab</button>
        <a class="btn" href="./${esc(move.reader_anchor)}">Read Full Chapter (${move.word_count.toLocaleString()} words)</a>
      </div>
    `;

    document.getElementById("close-drawer").addEventListener("click", () => {
      drawer.hidden = true;
    });
    document.getElementById("drawer-practice-btn").addEventListener("click", () => {
      loadLabPreset(move.number);
      switchView("practice");
    });
    drawer.scrollIntoView({ behavior: "smooth", block: "start" });
  }

  function openJobDrawer(canonicalJob) {
    const job = jobByKey.get(canonicalJob);
    if (!job) return;
    const drawer = document.getElementById("study-drawer");
    drawer.hidden = false;
    drawer.innerHTML = `
      <div class="drawer-header">
        <div>
          <div style="display:flex; align-items:center; gap:8px; margin-bottom:6px">
            <span class="eyebrow" style="margin:0">Communication Job</span>
            <span class="badge badge-provisional">${esc(job.status.replace(/_/g, " "))}</span>
          </div>
          <h2 style="margin-bottom:6px">${esc(job.label)}</h2>
          <p style="margin:0; color:var(--ink-soft)">${esc(job.communication_problem)}</p>
        </div>
        <button class="btn btn-sm" id="close-drawer" type="button">Close</button>
      </div>

      <div class="detail-section">
        <h4>Repeatable Form &amp; Mechanism Hypothesis</h4>
        <p style="margin:0 0 6px"><strong>Form:</strong> ${esc(job.repeatable_form)}</p>
        <p style="margin:0; color:var(--ink-soft)">${esc(job.mechanism_hypothesis)}</p>
      </div>

      <div class="detail-section">
        <h4>Exact Transcript Examples (Unrepaired Captions)</h4>
        ${job.examples
          .map(
            (ex) => `
            <div class="quote-box">
              <p class="quote-text">“${esc(ex.quote)}”</p>
              <div class="quote-meta">
                ${esc(ex.title)} · <em>${esc(ex.function_label)}</em> ·
                <a href="${esc(ex.source_url)}" target="_blank" rel="noopener noreferrer">Source at ${Math.round(ex.start_seconds || 0)}s</a>
              </div>
            </div>`
          )
          .join("")}
      </div>

      <div class="detail-section">
        <h4>Non-Fit &amp; Do-Not-Claim Boundaries</h4>
        <div class="nonfit-box">
          <strong>Non-fit:</strong> ${esc(job.non_fit)}<br/>
          <strong>Do not claim:</strong> ${esc(job.do_not_claim.join(" · "))}
        </div>
      </div>

      ${
        job.linked_approaches.length
          ? `<div class="detail-section">
              <h4>Linked Concrete Moves</h4>
              <div class="btn-row" style="margin-top:6px">
                ${job.linked_approaches
                  .map((num) => {
                    const a = approachByNum.get(num);
                    return a
                      ? `<button class="btn btn-sm" data-jump-move="${num}" type="button">#${num} ${esc(a.title)}</button>`
                      : "";
                  })
                  .join("")}
              </div>
            </div>`
          : ""
      }
    `;

    document.getElementById("close-drawer").addEventListener("click", () => {
      drawer.hidden = true;
    });
    drawer.querySelectorAll("[data-jump-move]").forEach((btn) =>
      btn.addEventListener("click", () => openMoveDrawer(Number(btn.dataset.jumpMove)))
    );
    drawer.scrollIntoView({ behavior: "smooth", block: "start" });
  }

  function openCurriculumDrawer(slug) {
    const curr = curriculumBySlug.get(slug);
    if (!curr) return;
    const drawer = document.getElementById("study-drawer");
    drawer.hidden = false;
    drawer.innerHTML = `
      <div class="drawer-header">
        <div>
          <p class="eyebrow">Learning Path ${String(curr.number).padStart(2, "0")}</p>
          <h2 style="margin-bottom:6px">${esc(curr.title)}</h2>
          <p style="margin:0; color:var(--ink-soft)">${esc(curr.summary)}</p>
        </div>
        <button class="btn btn-sm" id="close-drawer" type="button">Close</button>
      </div>
      <div class="detail-section">
        <h4>Sessions (${curr.session_count})</h4>
        ${curr.sessions
          .map(
            (s) => `
            <div class="plan-item">
              <strong>${esc(s.heading)}</strong>
              <p style="margin:4px 0 6px; font-size:0.9rem; color:var(--ink-soft)">${esc(s.summary)}</p>
              ${
                s.approach_numbers.length
                  ? `<div class="tag-row">
                      ${s.approach_numbers
                        .map((n) => `<button class="btn btn-sm" data-jump-move="${n}" type="button">Move #${n}</button>`)
                        .join("")}
                    </div>`
                  : ""
              }
            </div>`
          )
          .join("")}
      </div>
      <div class="btn-row">
        <a class="btn btn-primary" href="./${esc(curr.reader_anchor)}">Open Full Curriculum in Book Reader</a>
      </div>
    `;

    document.getElementById("close-drawer").addEventListener("click", () => {
      drawer.hidden = true;
    });
    drawer.querySelectorAll("[data-jump-move]").forEach((btn) =>
      btn.addEventListener("click", () => openMoveDrawer(Number(btn.dataset.jumpMove)))
    );
    drawer.scrollIntoView({ behavior: "smooth", block: "start" });
  }

  // =========================================================================
  // VIEW 3: PRACTICE LAB (PROMPTS + TIMER + LOCAL AUDIO + LEDGER FORM)
  // =========================================================================
  const labState = {
    approachNum: 3,
    familyId: DATA.prompt_families[0].id,
    promptIndex: 0,
    checklistId: DATA.preflight_checklists[0].id,
    durationSec: 60,
  };

  function initPracticeLab() {
    const appSel = document.getElementById("lab-approach-select");
    appSel.innerHTML = DATA.approaches
      .map((a) => `<option value="${a.number}">#${String(a.number).padStart(2, "0")} — ${esc(a.title)}</option>`)
      .join("");
    appSel.value = String(labState.approachNum);
    appSel.addEventListener("change", () => {
      labState.approachNum = Number(appSel.value);
    });

    const famSel = document.getElementById("lab-family-select");
    famSel.innerHTML = DATA.prompt_families
      .map((f) => `<option value="${esc(f.id)}">${esc(f.title)}</option>`)
      .join("");
    famSel.value = labState.familyId;
    famSel.addEventListener("change", () => {
      labState.familyId = famSel.value;
      labState.promptIndex = 0;
      renderLabPrompt();
    });

    const chkSel = document.getElementById("lab-checklist-select");
    chkSel.innerHTML = DATA.preflight_checklists
      .map((c) => `<option value="${esc(c.id)}">${esc(c.title)}</option>`)
      .join("");
    chkSel.value = labState.checklistId;
    chkSel.addEventListener("change", () => {
      labState.checklistId = chkSel.value;
      renderLabChecklist();
    });

    document.getElementById("btn-next-prompt").addEventListener("click", () => {
      const fam = familyById.get(labState.familyId);
      if (!fam || !fam.prompts.length) return;
      labState.promptIndex = (labState.promptIndex + 1) % fam.prompts.length;
      renderLabPrompt();
    });

    document.getElementById("btn-view-move").addEventListener("click", () => {
      openMoveDrawer(labState.approachNum);
      switchView("library");
    });

    // 60-second reset steps
    const resetEl = document.getElementById("lab-reset-steps");
    resetEl.innerHTML = DATA.sixty_second_reset
      .map((step) => `<li>${esc(step)}</li>`)
      .join("");

    renderLabPrompt();
    renderLabChecklist();
    initTimer();
    initAudioRecorder();
    initPracticeForm();
  }

  function loadLabPreset(approachNum, familyId, checklistId) {
    if (approachNum && approachByNum.has(approachNum)) {
      labState.approachNum = approachNum;
      document.getElementById("lab-approach-select").value = String(approachNum);
    }
    if (familyId && familyById.has(familyId)) {
      labState.familyId = familyId;
      labState.promptIndex = 0;
      document.getElementById("lab-family-select").value = familyId;
    }
    if (checklistId && checklistById.has(checklistId)) {
      labState.checklistId = checklistId;
      document.getElementById("lab-checklist-select").value = checklistId;
    }
    renderLabPrompt();
    renderLabChecklist();
  }

  function renderLabPrompt() {
    const fam = familyById.get(labState.familyId) || DATA.prompt_families[0];
    const prompt = fam.prompts[labState.promptIndex % fam.prompts.length] || "Pick a real topic from your week and explain it in 60 seconds.";
    document.getElementById("lab-prompt-text").textContent = prompt;
    document.getElementById("lab-observe-list").innerHTML = fam.observe
      .map((o) => `<span class="tag">Observe: ${esc(o)}</span>`)
      .join("");
  }

  function renderLabChecklist() {
    const chk = checklistById.get(labState.checklistId) || DATA.preflight_checklists[0];
    const ul = document.getElementById("lab-checklist-items");
    if (!ul || !chk) return;
    ul.innerHTML = chk.items
      .map((item, idx) => {
        const key = `${chk.id}:${idx}`;
        const checked = Boolean(store.checkedPreflight[key]);
        return `<li>
          <input type="checkbox" id="chk-${esc(key)}" ${checked ? "checked" : ""} data-chk="${esc(key)}" />
          <label for="chk-${esc(key)}">${esc(item)}</label>
        </li>`;
      })
      .join("");
    ul.querySelectorAll("[data-chk]").forEach((cb) => {
      cb.addEventListener("change", () => {
        store.checkedPreflight[cb.dataset.chk] = cb.checked;
        saveStore();
      });
    });
  }

  // Timer
  let timerInterval = null;
  let timerRemaining = 60;
  let silenceRemaining = 0;

  function formatSec(sec) {
    const m = Math.floor(sec / 60);
    const s = sec % 60;
    return `${String(m).padStart(2, "0")}:${String(s).padStart(2, "0")}`;
  }

  function updateTimerUI(phaseText, pct) {
    document.getElementById("timer-display").textContent = formatSec(Math.max(0, timerRemaining));
    document.getElementById("timer-phase").textContent = phaseText;
    document.getElementById("timer-progress").style.width = `${Math.min(100, Math.max(0, pct))}%`;
  }

  function initTimer() {
    document.querySelectorAll("[data-duration]").forEach((btn) => {
      btn.addEventListener("click", () => {
        clearInterval(timerInterval);
        timerInterval = null;
        labState.durationSec = Number(btn.dataset.duration);
        timerRemaining = labState.durationSec;
        updateTimerUI("Ready", 0);
      });
    });

    document.getElementById("btn-timer-start").addEventListener("click", () => {
      if (timerInterval) {
        clearInterval(timerInterval);
        timerInterval = null;
        document.getElementById("btn-timer-start").textContent = "Resume Timer";
        updateTimerUI("Paused", ((labState.durationSec - timerRemaining) / labState.durationSec) * 100);
        return;
      }
      if (timerRemaining <= 0) timerRemaining = labState.durationSec;
      const useSilence = document.getElementById("silence-lead-in").checked && timerRemaining === labState.durationSec;
      silenceRemaining = useSilence ? 3 : 0;
      document.getElementById("btn-timer-start").textContent = "Pause Timer";

      timerInterval = setInterval(() => {
        if (silenceRemaining > 0) {
          document.getElementById("timer-phase").textContent = `Hold deliberate silence… ${silenceRemaining}s`;
          silenceRemaining -= 1;
          return;
        }
        timerRemaining -= 1;
        const pct = ((labState.durationSec - timerRemaining) / labState.durationSec) * 100;
        if (timerRemaining <= 0) {
          clearInterval(timerInterval);
          timerInterval = null;
          document.getElementById("btn-timer-start").textContent = "Start Timer";
          updateTimerUI("Rep complete — log what landed", 100);
          toast("Timer complete. Log your reflection below.");
        } else {
          updateTimerUI("Speaking — stay unhurried", pct);
        }
      }, 1000);
    });

    document.getElementById("btn-timer-reset").addEventListener("click", () => {
      clearInterval(timerInterval);
      timerInterval = null;
      timerRemaining = labState.durationSec;
      document.getElementById("btn-timer-start").textContent = "Start Timer";
      updateTimerUI("Ready", 0);
    });
  }

  // Local Audio Recorder & On-Device Acoustic Delivery Mirror
  let mediaRecorder = null;
  let audioChunks = [];
  let latestAcoustic = null;
  let savedTake1 = null;
  let savedTake2 = null;

  function renderAcousticAnalysis(analysis, label) {
    latestAcoustic = analysis;
    const panel = document.getElementById("acoustic-panel");
    const canvas = document.getElementById("acoustic-canvas");
    const metricsEl = document.getElementById("acoustic-metrics");
    if (!panel || !canvas || !metricsEl) return;

    panel.hidden = false;
    window.AcousticMirror?.renderWaveform(canvas, analysis);
    metricsEl.innerHTML = `
      <div class="acoustic-metric">
        <div class="acoustic-metric-val">${analysis.openingPauseSec.toFixed(2)}s</div>
        <div class="acoustic-metric-lbl">Opening pause</div>
      </div>
      <div class="acoustic-metric">
        <div class="acoustic-metric-val">${analysis.deliberatePauseCount}</div>
        <div class="acoustic-metric-lbl">Deliberate pauses (&ge;0.6s)</div>
      </div>
      <div class="acoustic-metric">
        <div class="acoustic-metric-val">${analysis.longestPauseSec.toFixed(2)}s</div>
        <div class="acoustic-metric-lbl">Longest pause</div>
      </div>
      <div class="acoustic-metric">
        <div class="acoustic-metric-val">${analysis.speechRatioPct}%</div>
        <div class="acoustic-metric-lbl">Speech ratio</div>
      </div>
      <div class="acoustic-metric">
        <div class="acoustic-metric-val">${analysis.dynamicRangeDb.toFixed(1)} dB</div>
        <div class="acoustic-metric-lbl">Dynamic range</div>
      </div>
    `;
    const statusEl = document.getElementById("rec-status");
    if (statusEl) {
      statusEl.textContent = `${label} analyzed locally (${analysis.durationSec.toFixed(1)}s, ${analysis.deliberatePauseCount} deliberate pauses).`;
    }
    renderAcousticArenaBand(analysis);
  }

  function getSelectedArenaBand() {
    const bands = window.AcousticMirror?.getArenaTargetBands
      ? window.AcousticMirror.getArenaTargetBands(DATA)
      : [];
    if (!bands.length) return null;
    const sel = document.getElementById("acoustic-arena-select");
    const chosenId = sel?.value || bands[0].arena_id;
    return bands.find((b) => b.arena_id === chosenId) || bands[0];
  }

  function renderAcousticArenaBand(analysis) {
    const card = document.getElementById("acoustic-target-band-card");
    const sel = document.getElementById("acoustic-arena-select");
    if (!card || !window.AcousticMirror?.getArenaTargetBands) return;
    const bands = window.AcousticMirror.getArenaTargetBands(DATA);
    if (!bands.length) {
      card.innerHTML = `<p style="margin:0; font-size:0.82rem; color:var(--ink-muted)">No corpus arena target bands loaded.</p>`;
      return;
    }
    if (sel && sel.options.length === 0) {
      sel.innerHTML = bands
        .map((b) => `<option value="${esc(b.arena_id)}">${esc(b.label)} (${b.transcript_count} transcripts)</option>`)
        .join("");
    }
    const band = getSelectedArenaBand();
    if (!band) return;
    const activeAnalysis = analysis || latestAcoustic;
    const promptWordCount = (document.getElementById("log-worked")?.value || "")
      .trim()
      .split(/\s+/)
      .filter(Boolean).length;
    const evalRes = activeAnalysis
      ? window.AcousticMirror.evaluateAgainstArenaBand(activeAnalysis, promptWordCount, band)
      : null;

    const wpmBandText = band.wpm_band
      ? `${band.wpm_band.p25}–${band.wpm_band.p75} WPM (median ${band.wpm_band.p50})`
      : "Not measured";
    const pauseBandText = band.pause_rate_per_min_band
      ? `${band.pause_rate_per_min_band.p25}–${band.pause_rate_per_min_band.p75} /min (median ${band.pause_rate_per_min_band.p50})`
      : "Not measured (contiguous Oyez turns)";
    const turnBandText = band.turn_duration_sec_band
      ? `${band.turn_duration_sec_band.p25}–${band.turn_duration_sec_band.p75}s (median ${band.turn_duration_sec_band.p50}s)`
      : null;

    card.innerHTML = `
      <div style="display:flex; justify-content:space-between; align-items:center; gap:8px; flex-wrap:wrap; margin-bottom:8px; font-size:0.82rem">
        <span><strong>${esc(band.label)}</strong> · ${esc(band.source_summary)}</span>
        <span class="badge badge-provisional">Provisional · 0/18 Promoted</span>
      </div>
      <div class="acoustic-band-grid">
        <div class="acoustic-band-tile">
          <div style="font-weight:600; color:var(--ink)">WPM Arena IQR</div>
          <div>${esc(wpmBandText)}</div>
          <div style="margin-top:4px; color:var(--ink-muted)">Status: <strong>${esc(evalRes ? evalRes.wpm.status : "Not measured")}</strong></div>
        </div>
        <div class="acoustic-band-tile">
          <div style="font-weight:600; color:var(--ink)">Deliberate Pause Rate IQR</div>
          <div>${esc(pauseBandText)}</div>
          <div style="margin-top:4px; color:var(--ink-muted)">${
            evalRes
              ? `Take: ${evalRes.pause_rate.measured_per_min}/min · <strong>${esc(evalRes.pause_rate.status)}</strong>`
              : "Status: <strong>Not measured</strong>"
          }</div>
        </div>
        <div class="acoustic-band-tile">
          <div style="font-weight:600; color:var(--ink)">Opening Pause Guidance</div>
          <div>${band.opening_pause_guidance_sec ? `${band.opening_pause_guidance_sec.min}–${band.opening_pause_guidance_sec.max}s` : "—"}</div>
          <div style="margin-top:4px; color:var(--ink-muted)">${
            evalRes
              ? `Take: ${evalRes.opening_pause.measured_sec.toFixed(2)}s · <strong>${esc(evalRes.opening_pause.status)}</strong>`
              : "Status: <strong>Not measured</strong>"
          }</div>
        </div>
        <div class="acoustic-band-tile">
          <div style="font-weight:600; color:var(--ink)">${turnBandText ? "Turn Duration IQR" : "Dynamic Range Guidance"}</div>
          <div>${
            turnBandText
              ? esc(turnBandText)
              : band.dynamic_range_guidance_db
                ? `${band.dynamic_range_guidance_db.min}–${band.dynamic_range_guidance_db.max} dB`
                : "—"
          }</div>
          <div style="margin-top:4px; color:var(--ink-muted)">${
            evalRes
              ? `Spread: ${evalRes.dynamic_range.measured_db.toFixed(1)} dB · <strong>${esc(evalRes.dynamic_range.status)}</strong>`
              : "Status: <strong>Not measured</strong>"
          }</div>
        </div>
      </div>
    `;
  }

  function renderTakeComparison() {
    const box = document.getElementById("take-compare-panel");
    if (!box) return;
    if (!savedTake1 && !savedTake2) {
      box.hidden = true;
      return;
    }
    box.hidden = false;
    if (savedTake1 && !savedTake2) {
      box.innerHTML = `<p style="margin:0; font-size:0.86rem; color:var(--ink-soft)"><strong>Take 1 (Before) saved</strong> — Opening pause ${savedTake1.openingPauseSec.toFixed(2)}s · ${savedTake1.deliberatePauseCount} deliberate pauses · ${savedTake1.dynamicRangeDb.toFixed(1)} dB. Now record or load Take 2 (After) to compare.</p>`;
      return;
    }
    if (!savedTake1 && savedTake2) {
      box.innerHTML = `<p style="margin:0; font-size:0.86rem; color:var(--ink-soft)"><strong>Take 2 (After) saved</strong> — Save a Take 1 (Before) to see the side-by-side delta.</p>`;
      return;
    }
    const delta = window.AcousticMirror.compareTakes(savedTake1, savedTake2);
    box.innerHTML = `
      <div style="display:flex; justify-content:space-between; align-items:center; gap:8px; flex-wrap:wrap; margin-bottom:8px">
        <strong>Before / After Take Comparison (Take 1 → Take 2)</strong>
        <span class="badge badge-sage">Local Acoustic Delta</span>
      </div>
      <div class="acoustic-metrics" style="margin-top:0">
        <div class="acoustic-metric">
          <div class="acoustic-metric-val">${savedTake1.openingPauseSec.toFixed(2)}s &rarr; ${savedTake2.openingPauseSec.toFixed(2)}s</div>
          <div class="acoustic-metric-lbl">Opening pause (${esc(delta.openingPauseDelta)})</div>
        </div>
        <div class="acoustic-metric">
          <div class="acoustic-metric-val">${savedTake1.deliberatePauseCount} &rarr; ${savedTake2.deliberatePauseCount}</div>
          <div class="acoustic-metric-lbl">Deliberate pauses (${esc(delta.pauseCountDelta)})</div>
        </div>
        <div class="acoustic-metric">
          <div class="acoustic-metric-val">${savedTake1.speechRatioPct}% &rarr; ${savedTake2.speechRatioPct}%</div>
          <div class="acoustic-metric-lbl">Speech ratio (${esc(delta.speechRatioDelta)})</div>
        </div>
        <div class="acoustic-metric">
          <div class="acoustic-metric-val">${savedTake1.dynamicRangeDb.toFixed(1)} &rarr; ${savedTake2.dynamicRangeDb.toFixed(1)} dB</div>
          <div class="acoustic-metric-lbl">Dynamic range (${esc(delta.dynamicRangeDelta)})</div>
        </div>
      </div>
    `;
  }

  async function processLocalAudioBlob(blob, label) {
    const audioEl = document.getElementById("audio-playback");
    if (audioEl) {
      audioEl.src = URL.createObjectURL(blob);
      audioEl.hidden = false;
    }
    try {
      const analysis = await window.AcousticMirror.analyzeBlob(blob);
      renderAcousticAnalysis(analysis, label);
    } catch (err) {
      const statusEl = document.getElementById("rec-status");
      if (statusEl) statusEl.textContent = `Playback ready; acoustic decode failed (${err.message}).`;
    }
  }

  function initAudioRecorder() {
    const startBtn = document.getElementById("btn-rec-start");
    const stopBtn = document.getElementById("btn-rec-stop");
    const statusEl = document.getElementById("rec-status");
    const audioEl = document.getElementById("audio-playback");
    const canvas = document.getElementById("acoustic-canvas");

    const arenaSelect = document.getElementById("acoustic-arena-select");
    if (arenaSelect && window.AcousticMirror?.getArenaTargetBands) {
      const bands = window.AcousticMirror.getArenaTargetBands(DATA);
      arenaSelect.innerHTML = bands
        .map((b) => `<option value="${esc(b.arena_id)}">${esc(b.label)} (${b.transcript_count} transcripts)</option>`)
        .join("");
      arenaSelect.addEventListener("change", () => renderAcousticArenaBand(latestAcoustic));
    }

    audioEl?.addEventListener("timeupdate", () => {
      if (latestAcoustic && audioEl.duration > 0) {
        window.AcousticMirror?.renderWaveform(canvas, latestAcoustic, audioEl.currentTime / audioEl.duration);
      }
    });

    document.getElementById("input-analyze-audio")?.addEventListener("change", async (e) => {
      const file = e.target.files?.[0];
      if (!file) return;
      await processLocalAudioBlob(file, file.name);
      e.target.value = "";
    });

    document.getElementById("btn-sample-before")?.addEventListener("click", async () => {
      const blob = window.AcousticMirror.createSampleWavBlob("before");
      await processLocalAudioBlob(blob, "Sample clip (Rushed)");
    });

    document.getElementById("btn-sample-after")?.addEventListener("click", async () => {
      const blob = window.AcousticMirror.createSampleWavBlob("after");
      await processLocalAudioBlob(blob, "Sample clip (Paused & Varied)");
    });

    document.getElementById("btn-save-take-1")?.addEventListener("click", () => {
      if (!latestAcoustic) return;
      savedTake1 = { ...latestAcoustic };
      renderTakeComparison();
      toast("Saved current clip as Take 1 (Before).");
    });

    document.getElementById("btn-save-take-2")?.addEventListener("click", () => {
      if (!latestAcoustic) return;
      savedTake2 = { ...latestAcoustic };
      renderTakeComparison();
      toast("Saved current clip as Take 2 (After).");
    });

    if (!navigator.mediaDevices || !window.MediaRecorder) {
      startBtn.disabled = true;
      statusEl.textContent = "Live mic unavailable here; you can still analyze local audio files or load the sample clips.";
      return;
    }

    startBtn.addEventListener("click", async () => {
      try {
        const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
        audioChunks = [];
        mediaRecorder = new MediaRecorder(stream);
        mediaRecorder.ondataavailable = (e) => {
          if (e.data.size > 0) audioChunks.push(e.data);
        };
        mediaRecorder.onstop = async () => {
          const blob = new Blob(audioChunks, { type: "audio/webm" });
          stream.getTracks().forEach((t) => t.stop());
          await processLocalAudioBlob(blob, "Live recording");
        };
        mediaRecorder.start();
        startBtn.disabled = true;
        stopBtn.disabled = false;
        statusEl.textContent = "Recording locally…";
      } catch {
        statusEl.textContent = "Microphone permission declined or unavailable. You can still analyze a local file or sample clip.";
      }
    });

    stopBtn.addEventListener("click", () => {
      if (mediaRecorder && mediaRecorder.state !== "inactive") {
        mediaRecorder.stop();
      }
      startBtn.disabled = false;
      stopBtn.disabled = true;
    });
  }

  function initPracticeForm() {
    const form = document.getElementById("practice-log-form");
    form.addEventListener("submit", (e) => {
      e.preventDefault();
      const move = approachByNum.get(labState.approachNum);
      const jobKey = move?.linked_jobs?.[0] || "transition_or_structure";
      const record = {
        schema_version: "1.0",
        record_type: "practice_record",
        record_id: `prac-${Date.now()}`,
        recorded_at: new Date().toISOString(),
        consent_scope: "local_only_not_research_evidence",
        claim_boundary: "Local self-practice record; does not establish learner validation or effectiveness.",
        approach_number: move.number,
        approach_title: move.title,
        canonical_job: jobKey,
        prompt_text: document.getElementById("lab-prompt-text").textContent,
        modality: document.getElementById("log-modality").value,
        what_worked: document.getElementById("log-worked").value.trim(),
        what_broke_down: document.getElementById("log-friction").value.trim(),
        next_revision: document.getElementById("log-revision").value.trim(),
        ...(latestAcoustic
          ? {
              acoustic_observation: {
                duration_sec: latestAcoustic.durationSec,
                opening_pause_sec: latestAcoustic.openingPauseSec,
                deliberate_pause_count: latestAcoustic.deliberatePauseCount,
                longest_pause_sec: latestAcoustic.longestPauseSec,
                speech_ratio_pct: latestAcoustic.speechRatioPct,
                dynamic_range_db: latestAcoustic.dynamicRangeDb,
              },
            }
          : {}),
      };
      store.practiceRecords.unshift(record);
      saveStore();
      renderAdaptiveQueue();
      form.reset();
      toast(`Saved practice record for Move #${move.number}`);
    });
  }

  // =========================================================================
  // VIEW 4: MISSIONS, 30-DAY SPRINT & 2-MINUTE LISTENER CHECK
  // =========================================================================
  function initListenerCheck() {
    const sel = document.getElementById("listener-move-select");
    sel.innerHTML = DATA.approaches
      .map((a) => `<option value="${a.number}">#${String(a.number).padStart(2, "0")} — ${esc(a.title)}</option>`)
      .join("");

    function renderPreview() {
      const a = approachByNum.get(Number(sel.value)) || DATA.approaches[0];
      const jobKey = a.linked_jobs?.[0] || "answer_or_response";
      const room = DATA.diagnostic.rooms.find((r) => r.id === diagState.roomId)?.label || "Real-Room Check";
      const qs = new URLSearchParams({
        move: String(a.number),
        job: jobKey,
        room,
      }).toString();
      const relUrl = `./listener-check.html?${qs}`;
      const fullUrl = new URL(relUrl, window.location.href).href;

      const openLink = document.getElementById("link-open-listener-form");
      if (openLink) openLink.href = relUrl;

      const copyLinkBtn = document.getElementById("btn-copy-listener-link");
      if (copyLinkBtn) {
        copyLinkBtn.onclick = async () => {
          try {
            await navigator.clipboard.writeText(fullUrl);
            toast("Copied shareable 2-minute listener link.");
          } catch {
            toast("Copy unavailable — open the form link directly.");
          }
        };
      }

      const promptText = `Quick 2-minute clarity check (testing "${a.title}"):\n1. In one sentence, what did you hear as my main point?\n2. Where did it feel clearest — and where did it feel murky or rushed?\n3. What is the next step as you understood it?`;
      document.getElementById("listener-prompt-preview").innerHTML = `
        <p class="quote-text" style="white-space: pre-line; font-family: var(--font-sans); font-size: 0.92rem">${esc(promptText)}</p>
      `;
      document.getElementById("btn-copy-listener-prompt").onclick = async () => {
        try {
          await navigator.clipboard.writeText(promptText);
          toast("Copied 3-question listener check.");
        } catch {
          toast("Copy unavailable — select and copy from the box.");
        }
      };
    }

    sel.addEventListener("change", renderPreview);
    renderPreview();

    document.getElementById("listener-check-form").addEventListener("submit", (e) => {
      e.preventDefault();
      const a = approachByNum.get(Number(sel.value)) || DATA.approaches[0];
      store.listenerChecks.unshift({
        record_type: "local_listener_check",
        record_id: `list-${Date.now()}`,
        recorded_at: new Date().toISOString(),
        approach_number: a.number,
        approach_title: a.title,
        listener_restatement: document.getElementById("listener-restatement").value.trim(),
        alignment: document.getElementById("listener-clarity").value,
        claim_boundary: "Informal local listener check; not a blinded outcome study.",
      });
      saveStore();
      e.target.reset();
      toast("Logged listener check locally.");
    });
  }

  function renderMissionsAndSprint() {
    const sprintWrap = document.getElementById("sprint-weeks-list");
    sprintWrap.innerHTML = DATA.sprint_weeks
      .map(
        (w) => `
        <div class="plan-item">
          <div style="display:flex; justify-content:space-between; align-items:center; gap:8px">
            <strong>${esc(w.title)}</strong>
            <span class="badge badge-neutral">Week ${w.week}</span>
          </div>
          <p style="margin:4px 0 8px; font-size:0.88rem; color:var(--ink-soft)">${esc(w.goal)}</p>
          <ul class="checklist-list">
            ${w.actions
              .map((act, idx) => {
                const key = `w${w.week}:${idx}`;
                const checked = Boolean(store.completedSprintActions[key]);
                return `<li>
                  <input type="checkbox" id="sp-${key}" ${checked ? "checked" : ""} data-sprint="${key}" />
                  <label for="sp-${key}">${esc(act)}</label>
                </li>`;
              })
              .join("")}
          </ul>
          <p style="margin:8px 0 0; font-size:0.84rem; color:var(--sage)">
            <strong>Sunday win:</strong> ${esc(w.success_by_sunday)}
          </p>
        </div>`
      )
      .join("");

    sprintWrap.querySelectorAll("[data-sprint]").forEach((cb) => {
      cb.addEventListener("change", () => {
        store.completedSprintActions[cb.dataset.sprint] = cb.checked;
        saveStore();
      });
    });

    const missionsWrap = document.getElementById("missions-list");
    missionsWrap.innerHTML = DATA.live_missions
      .map((m) => {
        const done = Boolean(store.completedMissions[m.id]);
        return `
          <div class="plan-item">
            <div style="display:flex; justify-content:space-between; align-items:flex-start; gap:12px">
              <div>
                <label style="display:flex; align-items:center; gap:8px; cursor:pointer; font-weight:600">
                  <input type="checkbox" ${done ? "checked" : ""} data-mission="${esc(m.id)}" />
                  <span>${esc(m.title)}</span>
                </label>
                <p style="margin:4px 0 0; font-size:0.88rem; color:var(--ink-soft)">${esc(m.summary)}</p>
              </div>
              ${done ? `<span class="badge badge-sage">Completed</span>` : ""}
            </div>
          </div>`;
      })
      .join("");

    missionsWrap.querySelectorAll("[data-mission]").forEach((cb) => {
      cb.addEventListener("change", () => {
        store.completedMissions[cb.dataset.mission] = cb.checked;
        saveStore();
        renderMissionsAndSprint();
      });
    });
  }

  // =========================================================================
  // VIEW 5: PROGRESS & LEDGER
  // =========================================================================
  function renderLedger() {
    const uniqueMoves = new Set(store.practiceRecords.map((r) => r.approach_number)).size;
    const completedMissions = Object.values(store.completedMissions).filter(Boolean).length;
    const completedSprint = Object.values(store.completedSprintActions).filter(Boolean).length;

    document.getElementById("ledger-stats").innerHTML = `
      <div class="stat-tile">
        <div class="stat-value">${store.practiceRecords.length}</div>
        <div class="stat-label">Practice reps logged</div>
      </div>
      <div class="stat-tile">
        <div class="stat-value">${uniqueMoves} / ${DATA.counts.approaches}</div>
        <div class="stat-label">Unique moves practiced</div>
      </div>
      <div class="stat-tile">
        <div class="stat-value">${store.listenerChecks.length}</div>
        <div class="stat-label">Listener checks logged</div>
      </div>
      <div class="stat-tile">
        <div class="stat-value">${completedMissions} / ${DATA.counts.live_missions}</div>
        <div class="stat-label">Live missions done</div>
      </div>
      <div class="stat-tile">
        <div class="stat-value">${completedSprint}</div>
        <div class="stat-label">Sprint actions checked</div>
      </div>
    `;

    const listEl = document.getElementById("ledger-list");
    const combined = [
      ...store.practiceRecords.map((r) => ({ ...r, _kind: "practice" })),
      ...store.listenerChecks.map((r) => ({ ...r, _kind: "listener" })),
    ].sort((a, b) => (b.recorded_at || "").localeCompare(a.recorded_at || ""));

    if (!combined.length) {
      listEl.innerHTML = `<p style="color:var(--ink-muted); margin:8px 0">No local practice or listener records yet. Complete a rep in the Practice Lab or log a 2-minute listener check.</p>`;
      renderMasteryTracker();
      return;
    }

    listEl.innerHTML = combined
      .map((item) => {
        const dt = new Date(item.recorded_at).toLocaleString();
        if (item._kind === "practice") {
          return `
            <div class="ledger-row">
              <div class="item-meta" style="margin-bottom:6px">
                <span><strong>Practice</strong> · Move #${item.approach_number} (${esc(item.approach_title)}) · ${esc(item.modality)}</span>
                <span>${esc(dt)}</span>
              </div>
              <p style="margin:0 0 4px; font-size:0.9rem"><strong>Worked:</strong> ${esc(item.what_worked)}</p>
              <p style="margin:0 0 4px; font-size:0.9rem"><strong>Broke down:</strong> ${esc(item.what_broke_down)}</p>
              <p style="margin:0; font-size:0.9rem; color:var(--accent-hover)"><strong>Next rep:</strong> ${esc(item.next_revision)}</p>
            </div>`;
        }
        return `
          <div class="ledger-row">
            <div class="item-meta" style="margin-bottom:6px">
              <span><strong>Listener Check</strong> · Move #${item.approach_number} (${esc(item.approach_title)}) · <span class="badge badge-sage">${esc(item.alignment)}</span></span>
              <span>${esc(dt)}</span>
            </div>
            <p style="margin:0; font-size:0.9rem"><strong>Listener restatement:</strong> “${esc(item.listener_restatement)}”</p>
          </div>`;
      })
      .join("");
    renderMasteryTracker();
  }

  function downloadFile(filename, content, mime) {
    const blob = new Blob([content], { type: mime });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = filename;
    a.click();
    URL.revokeObjectURL(url);
  }

  document.getElementById("btn-export-jsonl").addEventListener("click", () => {
    const lines = store.practiceRecords.map((r) => JSON.stringify(r)).join("\n");
    downloadFile("speaking-practice-records.jsonl", lines + (lines ? "\n" : ""), "application/x-ndjson");
    toast("Exported practice records JSONL.");
  });

  function buildBackupEnvelope() {
    const clean = normalizeStore(store);
    return {
      backup_type: "speaking_practice_studio_full_state",
      schema_version: "2.6",
      storage_key: STORAGE_KEY,
      exported_at: new Date().toISOString(),
      counts: {
        practiceRecords: clean.practiceRecords.length,
        listenerChecks: clean.listenerChecks.length,
        completedMissions: Object.values(clean.completedMissions).filter(Boolean).length,
        completedSprintActions: Object.values(clean.completedSprintActions).filter(Boolean).length,
        checkedPreflight: Object.values(clean.checkedPreflight).filter(Boolean).length,
        talkBeats: clean.talkOutline.beats.length,
        customSparringScenarios: clean.customSparringScenarios.length,
        deconstructions: clean.deconstructions.length,
        speechDiagnostics: clean.speechDiagnostics.length,
        warRoomBriefs: clean.warRoomBriefs.length,
        redTeamRuns: clean.redTeamRuns.length,
        masterclassProgress: Object.keys(clean.masterclassProgress).length,
        masteryPlanChecks: Object.values(clean.masteryPlanChecks).filter(Boolean).length,
      },
      state: clean,
    };
  }

  function setBackupStatus(message, isError = false) {
    const statusEl = document.getElementById("backup-restore-status");
    if (!statusEl) return;
    statusEl.hidden = false;
    statusEl.classList.toggle("is-error", isError);
    statusEl.classList.toggle("is-ok", !isError);
    statusEl.textContent = message;
  }

  document.getElementById("btn-export-backup").addEventListener("click", () => {
    const envelope = buildBackupEnvelope();
    downloadFile("speaking-studio-backup.json", JSON.stringify(envelope, null, 2), "application/json");
    const c = envelope.counts;
    setBackupStatus(
      `Exported full backup (schema 2.5): ${c.practiceRecords} practice, ${c.listenerChecks} listener checks, ` +
        `${c.talkBeats} talk beats, ${c.customSparringScenarios} custom sparring, ${c.deconstructions} deconstructions, ` +
        `${c.speechDiagnostics} diagnostics, ${c.warRoomBriefs} war-room briefs, ${c.redTeamRuns} red-team runs.`
    );
    toast("Exported full local backup JSON (schema 2.5).");
  });

  document.getElementById("btn-copy-backup-json")?.addEventListener("click", async () => {
    const envelope = buildBackupEnvelope();
    const jsonText = JSON.stringify(envelope, null, 2);
    try {
      await navigator.clipboard.writeText(jsonText);
      setBackupStatus(`Copied full backup JSON to clipboard (${jsonText.length} chars, schema 2.5).`);
      toast("Copied full backup JSON to clipboard.");
    } catch {
      setBackupStatus("Clipboard unavailable in this browser context — use Export Full Backup JSON instead.", true);
      toast("Clipboard unavailable.");
    }
  });

  document.getElementById("input-import-listener")?.addEventListener("change", async (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    try {
      const parsed = JSON.parse(await file.text());
      if (parsed.record_type !== "local_listener_check" || !parsed.listener_restatement) {
        toast("Not a valid listener check JSON file.");
        return;
      }
      store.listenerChecks.unshift(parsed);
      saveStore();
      renderLedger();
      renderAdaptiveQueue();
      toast(`Imported listener check for Move #${parsed.approach_number || "?"}.`);
    } catch {
      toast("Invalid JSON file.");
    } finally {
      e.target.value = "";
    }
  });

  document.getElementById("input-import-backup").addEventListener("change", async (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    try {
      let parsed;
      try {
        const text = await file.text();
        parsed = JSON.parse(text);
      } catch {
        setBackupStatus("Restore failed: file is not valid JSON.", true);
        toast("Invalid JSON backup file.");
        return;
      }
      if (!isPlainObject(parsed)) {
        setBackupStatus("Restore failed: backup file must contain a JSON object.", true);
        toast("Invalid backup JSON structure.");
        return;
      }
      const knownKeys = Object.keys(defaultStore());
      let incomingState = null;
      let sourceLabel = "legacy store";
      if (parsed.backup_type === "speaking_practice_studio_full_state") {
        if (!isPlainObject(parsed.state)) {
          setBackupStatus("Restore failed: backup envelope is missing a valid 'state' object.", true);
          toast("Invalid backup envelope.");
          return;
        }
        incomingState = parsed.state;
        sourceLabel = `schema ${parsed.schema_version || "2.0"} envelope`;
      } else if (knownKeys.some((k) => Object.prototype.hasOwnProperty.call(parsed, k))) {
        incomingState = parsed;
      } else {
        setBackupStatus(
          "Restore failed: JSON file does not match Speaking Practice Studio backup format.",
          true
        );
        toast("Unrecognized backup JSON file.");
        return;
      }

      store = normalizeStore(incomingState);
      saveStore();
      renderLedger();
      renderAdaptiveQueue();
      renderTalkArchitect();
      renderMissionsAndSprint();
      renderSavedDeconstructions();
      renderLabChecklist();
      if (typeof refreshSparringUI === "function") refreshSparringUI();

      const c = buildBackupEnvelope().counts;
      setBackupStatus(
        `Restored full Studio state from ${sourceLabel}: ${c.practiceRecords} practice, ` +
          `${c.listenerChecks} listener checks, ${c.talkBeats} talk beats, ` +
          `${c.customSparringScenarios} custom sparring, ${c.deconstructions} deconstructions, ` +
          `${c.speechDiagnostics} diagnostics.`
      );
      toast("Restored full Studio backup successfully.");
    } catch (err) {
      setBackupStatus(`Restore failed while applying backup: ${err?.message || "unexpected error"}.`, true);
      toast("Backup restore failed.");
    } finally {
      e.target.value = "";
    }
  });

  // =========================================================================
  // ADAPTIVE SPACED PRACTICE QUEUE & PWA SERVICE WORKER
  // =========================================================================
  function computeAdaptiveQueue() {
    const queue = [];
    const seen = new Set();
    const now = Date.now();

    // 1. Highest priority: moves with missed/partial real listener alignment
    for (const lc of store.listenerChecks || []) {
      const num = Number(lc.approach_number);
      if (!num || seen.has(num)) continue;
      if (lc.alignment === "missed" || lc.alignment === "partial") {
        const a = approachByNum.get(num);
        if (a) {
          seen.add(num);
          queue.push({
            approachNumber: num,
            title: a.title,
            tag: lc.alignment === "missed" ? "Listener Drift" : "Partial Match",
            badgeClass: "badge-provisional",
            reason: `Listener check was "${lc.alignment}" — revise and re-test your phrasing.`,
          });
        }
      }
      if (queue.length >= 3) break;
    }

    // 2. Spaced refreshers: practiced moves with revision notes or >5 days old
    const latestByMove = new Map();
    for (const r of store.practiceRecords || []) {
      const num = Number(r.approach_number);
      if (num && !latestByMove.has(num)) latestByMove.set(num, r);
    }
    for (const [num, rec] of latestByMove.entries()) {
      if (queue.length >= 3) break;
      if (seen.has(num)) continue;
      const ageDays = Math.floor((now - new Date(rec.recorded_at || now).getTime()) / 86400000);
      const a = approachByNum.get(num);
      if (a && (ageDays >= 5 || rec.next_revision)) {
        seen.add(num);
        queue.push({
          approachNumber: num,
          title: a.title,
          tag: ageDays >= 5 ? `Spaced Review (${ageDays}d)` : "Follow-Up Rep",
          badgeClass: "badge-sage",
          reason: rec.next_revision
            ? `Next adjustment noted: "${rec.next_revision}"`
            : `Last practiced ${ageDays} days ago — run one 60s retention rep.`,
        });
      }
    }

    // 3. Fill remaining slots with unpracticed moves from the active Diagnostic Room
    const room = DATA.diagnostic.rooms.find((r) => r.id === diagState.roomId) || DATA.diagnostic.rooms[0];
    for (const num of room.primary_approaches || []) {
      if (queue.length >= 3) break;
      if (seen.has(num)) continue;
      const a = approachByNum.get(num);
      if (a) {
        seen.add(num);
        queue.push({
          approachNumber: num,
          title: a.title,
          tag: room.label,
          badgeClass: "badge-neutral",
          reason: `Core move for ${room.label} — start with one 60s spoken rep.`,
        });
      }
    }

    return queue;
  }

  function renderAdaptiveQueue() {
    const listEl = document.getElementById("adaptive-queue-list");
    const sumEl = document.getElementById("adaptive-queue-summary");
    if (!listEl) return;
    const queue = computeAdaptiveQueue();
    if (sumEl) sumEl.textContent = `${queue.length} prioritized rep${queue.length === 1 ? "" : "s"}`;

    listEl.innerHTML = queue
      .map(
        (item) => `
        <article class="adaptive-item">
          <div style="display:flex; justify-content:space-between; align-items:center; gap:8px">
            <span class="badge ${esc(item.badgeClass)}">${esc(item.tag)}</span>
            <span style="font-family:var(--font-mono); font-size:0.74rem; color:var(--ink-muted)">Move #${item.approachNumber}</span>
          </div>
          <strong style="font-size:0.95rem">${esc(item.title)}</strong>
          <p style="margin:0; font-size:0.84rem; color:var(--ink-soft)">${esc(item.reason)}</p>
          <div style="margin-top:auto; padding-top:4px">
            <button class="btn btn-sm btn-primary" data-load-adaptive="${item.approachNumber}" type="button">Load Rep</button>
          </div>
        </article>`
      )
      .join("");

    listEl.querySelectorAll("[data-load-adaptive]").forEach((btn) =>
      btn.addEventListener("click", () => {
        const num = Number(btn.dataset.loadAdaptive);
        const room = DATA.diagnostic.rooms.find((r) => r.id === diagState.roomId) || DATA.diagnostic.rooms[0];
        loadLabPreset(num, room.prompt_family_ids?.[0], room.checklist_id);
        toast(`Loaded Move #${num} into Practice Lab.`);
      })
    );
  }

  function registerServiceWorker() {
    if (!("serviceWorker" in navigator)) return;
    if (window.location.protocol !== "http:" && window.location.protocol !== "https:") return;
    navigator.serviceWorker
      .register("./sw.js")
      .then(() => navigator.serviceWorker.ready)
      .then(() => {
        const badge = document.getElementById("pwa-status");
        if (badge) badge.hidden = false;
      })
      .catch(() => {});
  }

  // Expose helper for refreshing adaptive queue after listener form submit
  document.getElementById("listener-check-form")?.addEventListener("submit", () => {
    setTimeout(renderAdaptiveQueue, 0);
  });

  function renderValidationWorkbench() {
    const matrixEl = document.getElementById("promotion-matrix-list");
    const promo = DATA.promotion_status;
    if (matrixEl && promo && Array.isArray(promo.jobs)) {
      const badgeFor = (tier) => {
        if (tier === "outcome_tested") return '<span class="badge badge-sage">Outcome-Tested</span>';
        if (tier === "learner_tested") return '<span class="badge badge-sage">Learner-Tested</span>';
        if (tier === "independently_reviewed") return '<span class="badge badge-neutral">Independently Reviewed</span>';
        return '<span class="badge badge-provisional">Provisional</span>';
      };
      matrixEl.innerHTML = promo.jobs
        .map(
          (row) => `
          <div class="plan-item" style="display:flex; justify-content:space-between; align-items:flex-start; gap:12px; flex-wrap:wrap">
            <div>
              <strong>${esc(row.label)}</strong> ${badgeFor(row.promotion_tier)}
              <p style="margin:4px 0 0; font-size:0.84rem; color:var(--ink-soft)">
                Reviewers: ${row.independent_reviewer_count}/2 · Learner pilots: ${row.learner_pilot_count}/5 · Blinded listeners: ${row.blinded_listener_count}/10
              </p>
            </div>
            <span style="font-family:var(--font-mono); font-size:0.78rem; color:var(--ink-muted)">Next: ${esc(row.next_gate)}</span>
          </div>`
        )
        .join("");
    }

    const novel = DATA.novel_pattern_candidates;
    const scopeEl = document.getElementById("novel-corpus-scope");
    const gridEl = document.getElementById("novel-candidates-grid");
    if (scopeEl && novel?.totals) {
      scopeEl.textContent = `${novel.totals.total_transcripts_scanned} transcripts across ${novel.totals.total_corpora_scanned} corpora`;
    }
    if (gridEl && novel && Array.isArray(novel.candidates)) {
      gridEl.innerHTML = novel.candidates
        .map((c) => {
          const lead = c.sample_leads?.[0];
          return `
            <article class="item-card">
              <div class="item-meta">
                <span>${esc(c.target_genre.replace(/_/g, " "))}</span>
                <span class="badge badge-provisional">${c.matched_corpora_count} corpora · ${c.matched_transcript_count} files</span>
              </div>
              <h4 style="margin:0; font-size:1.02rem">${esc(c.label)}</h4>
              <p>${esc(c.hypothesis)}</p>
              ${
                lead
                  ? `<div class="quote-box" style="margin:4px 0">
                      <p class="quote-text" style="font-size:0.86rem">“${esc(lead.excerpt)}”</p>
                      <div class="quote-meta">${esc(lead.corpus)} · line ${lead.line}</div>
                    </div>`
                  : ""
              }
              <div class="btn-row" style="margin-top:auto">
                <button class="btn btn-sm" data-add-novel="${esc(c.theme_id)}" type="button">+ Add to Talk</button>
              </div>
            </article>`;
        })
        .join("");

      gridEl.querySelectorAll("[data-add-novel]").forEach((btn) =>
        btn.addEventListener("click", () => {
          const item = novel.candidates.find((c) => c.theme_id === btn.dataset.addNovel);
          if (item) addTalkBeat(item.label, "novel candidate theme", item.hypothesis);
        })
      );
    }
  }

  // =========================================================================
  // FULL-TALK CUE-CARD REHEARSAL & SURPRISE INTERRUPTION MODE
  // =========================================================================
  function initFullTalkRehearsal() {
    const STARTER_TEMPLATES = {
      update: {
        title: "3-Minute Project & Recommendation Update",
        audience: "Leadership / peers — align on one decision and next step",
        beats: [
          {
            id: "st-u1",
            label: "Establish Direction & Bottom Line",
            kind: "opening",
            promptHint: "State the topic, why it matters now, and your recommendation in one sentence.",
            note: "Headline first: here is where we are and the one decision I recommend today.",
          },
          {
            id: "st-u2",
            label: "Compress Before Expand (Core Evidence)",
            kind: "concrete move",
            promptHint: "Give the 2-3 sharpest facts or tradeoffs before offering deeper detail.",
            note: "Two key signals back this up, and here is the main tradeoff we are accepting.",
          },
          {
            id: "st-u3",
            label: "Anticipate the Obvious Objection",
            kind: "skeptical room",
            promptHint: "Name the room's likely concern directly and answer it with a boundary.",
            note: "You might wonder about timeline risk — here is how we contain it.",
          },
          {
            id: "st-u4",
            label: "Clear Next Step & Audience Turn",
            kind: "closing",
            promptHint: "End with one specific owner, date, or question rather than trailing off.",
            note: "If this looks right, I will kick off step one Thursday. What did I miss?",
          },
        ],
      },
      keynote: {
        title: "5-Minute Structured Presentation",
        audience: "Mixed room — build connection, land one memorable idea, and prompt action",
        beats: [
          {
            id: "st-k1",
            label: "Connection Before Content (Opening Hook)",
            kind: "opening",
            promptHint: "Open with a concrete moment or shared reality — no apology clutter.",
            note: "Start inside one 20-second scene the audience immediately recognizes.",
          },
          {
            id: "st-k2",
            label: "Intuition Before Formalism (Core Idea)",
            kind: "core theme",
            promptHint: "Explain the simple underlying principle before introducing details.",
            note: "In plain English, the shift comes down to one simple choice.",
          },
          {
            id: "st-k3",
            label: "One Concrete Story Moment",
            kind: "storytelling",
            promptHint: "Show a real turning point instead of summarizing an abstract lesson.",
            note: "Specific time, place, what went wrong, and the exact moment things changed.",
          },
          {
            id: "st-k4",
            label: "Contrast & Non-Fit Boundary",
            kind: "qualification",
            promptHint: "State what does NOT work and where this approach has limits.",
            note: "This works when X is true; do not force it when Y is happening.",
          },
          {
            id: "st-k5",
            label: "Callback Close & Next Action",
            kind: "closing",
            promptHint: "Echo the opening image and leave the audience with one clear action.",
            note: "Bring back the opening scene and name the one thing to try this week.",
          },
        ],
      },
    };

    const overlay = document.getElementById("rehearse-overlay");
    if (!overlay) return;

    const rState = {
      active: false,
      beats: [],
      title: "",
      idx: 0,
      beatTargetSec: 45,
      beatElapsed: [],
      totalElapsed: 0,
      interruptionsHandled: 0,
      inInterruption: false,
      tickTimer: null,
      interruptTimer: null,
      recorder: null,
      chunks: [],
      acoustic: null,
    };

    const surprisePool = [
      ...(DATA.prompt_families?.find((f) => f.id === "prompt-family-7")?.prompts || []),
      ...(DATA.prompt_families?.find((f) => f.id === "prompt-family-1")?.prompts || []),
    ];

    function stopTimers() {
      clearInterval(rState.tickTimer);
      clearInterval(rState.interruptTimer);
      rState.tickTimer = null;
      rState.interruptTimer = null;
    }

    function stopRecordingIfActive() {
      if (rState.recorder && rState.recorder.state !== "inactive") {
        rState.recorder.stop();
      }
      const recBtn = document.getElementById("btn-rehearse-rec");
      if (recBtn) recBtn.textContent = "Record Full Run";
    }

    function renderRehearseBeat() {
      const beat = rState.beats[rState.idx];
      if (!beat) return;
      const elapsed = rState.beatElapsed[rState.idx] || 0;
      const pct = Math.min(100, (elapsed / rState.beatTargetSec) * 100);

      document.getElementById("rehearse-total-clock").textContent = `Total ${formatSec(rState.totalElapsed)}`;
      document.getElementById("rehearse-beat-counter").textContent = `Beat ${rState.idx + 1} of ${rState.beats.length}`;
      document.getElementById("rehearse-beat-clock").textContent = `Beat ${formatSec(elapsed)} / ${formatSec(rState.beatTargetSec)}`;
      document.getElementById("rehearse-beat-title").textContent = beat.label;
      document.getElementById("rehearse-beat-guidance").textContent = beat.promptHint || "Deliver this beat in your own words — stay unhurried.";
      document.getElementById("rehearse-beat-note").textContent =
        beat.note || "(No drafted cue yet — speak the core point directly to your audience.)";
      document.getElementById("rehearse-beat-progress").style.width = `${pct}%`;

      document.getElementById("btn-rehearse-prev").disabled = rState.idx === 0;
      document.getElementById("btn-rehearse-next").textContent =
        rState.idx === rState.beats.length - 1 ? "Finish Talk" : "Next Beat →";

      document.getElementById("rehearse-beat-pills").innerHTML = rState.beats
        .map((b, i) => {
          const cls = i === rState.idx ? "is-current" : i < rState.idx ? "is-done" : "";
          return `<span class="beat-pill ${cls}">${i + 1}. ${esc(b.label.slice(0, 26))}</span>`;
        })
        .join("");
    }

    function openRehearsal() {
      const outline = store.talkOutline || { title: "", audience: "", beats: [] };
      if (!outline.beats || !outline.beats.length) {
        toast("Add at least 1 beat (or click a Starter template) before rehearsing.");
        return;
      }
      rState.active = true;
      rState.beats = outline.beats.map((b) => ({ ...b }));
      rState.title = outline.title || "Untitled Talk";
      rState.idx = 0;
      rState.beatElapsed = rState.beats.map(() => 0);
      rState.totalElapsed = 0;
      rState.interruptionsHandled = 0;
      rState.inInterruption = false;
      rState.acoustic = null;

      document.getElementById("rehearse-talk-title").textContent = rState.title;
      document.getElementById("rehearse-interruption").hidden = true;
      document.getElementById("rehearse-active-stage").hidden = false;
      document.getElementById("rehearse-summary").hidden = true;
      document.getElementById("rehearse-acoustic-wrap").hidden = true;
      overlay.hidden = false;

      renderRehearseBeat();
      stopTimers();
      rState.tickTimer = setInterval(() => {
        if (!rState.active) return;
        rState.totalElapsed += 1;
        if (!rState.inInterruption) {
          rState.beatElapsed[rState.idx] = (rState.beatElapsed[rState.idx] || 0) + 1;
        }
        renderRehearseBeat();
      }, 1000);
    }

    function finishRehearsal() {
      rState.active = false;
      rState.inInterruption = false;
      stopTimers();
      stopRecordingIfActive();

      document.getElementById("rehearse-interruption").hidden = true;
      document.getElementById("rehearse-active-stage").hidden = true;
      document.getElementById("rehearse-summary").hidden = false;

      document.getElementById("rehearse-summary-stats").innerHTML = `
        <div class="stat-tile">
          <div class="stat-value">${formatSec(rState.totalElapsed)}</div>
          <div class="stat-label">Total talk time</div>
        </div>
        <div class="stat-tile">
          <div class="stat-value">${rState.beats.length}</div>
          <div class="stat-label">Beats completed</div>
        </div>
        <div class="stat-tile">
          <div class="stat-value">${rState.interruptionsHandled}</div>
          <div class="stat-label">Surprise Q&amp;As handled</div>
        </div>
      `;

      document.getElementById("rehearse-beat-breakdown").innerHTML = rState.beats
        .map((b, i) => {
          const actual = rState.beatElapsed[i] || 0;
          const diff = actual - rState.beatTargetSec;
          const status = diff > 15 ? "Over target" : actual < 5 ? "Quick pass" : "On pace";
          return `
            <div class="plan-item" style="display:flex; justify-content:space-between; align-items:center; gap:10px; flex-wrap:wrap">
              <span><strong>Beat ${i + 1}:</strong> ${esc(b.label)}</span>
              <span style="font-family:var(--font-mono); font-size:0.82rem; color:var(--ink-soft)">
                ${formatSec(actual)} / ${formatSec(rState.beatTargetSec)} · <span class="badge badge-neutral">${status}</span>
              </span>
            </div>`;
        })
        .join("");
    }

    function closeRehearsal() {
      rState.active = false;
      stopTimers();
      stopRecordingIfActive();
      overlay.hidden = true;
    }

    function fireSurpriseQuestion() {
      const q =
        surprisePool[rState.interruptionsHandled % Math.max(1, surprisePool.length)] ||
        "Hold on — why should we prioritize this right now over our existing commitments?";
      rState.inInterruption = true;
      rState.interruptionsHandled += 1;
      document.getElementById("rehearse-interrupt-question").textContent = q;
      document.getElementById("rehearse-interruption").hidden = false;

      let silence = 3;
      const clockEl = document.getElementById("rehearse-interrupt-clock");
      clockEl.textContent = `Hold deliberate silence… ${silence}s`;
      clearInterval(rState.interruptTimer);
      rState.interruptTimer = setInterval(() => {
        silence -= 1;
        if (silence > 0) {
          clockEl.textContent = `Hold deliberate silence… ${silence}s`;
        } else {
          clearInterval(rState.interruptTimer);
          clockEl.textContent = "Answer concisely (1–2 sentences), then return to route";
        }
      }, 1000);
    }

    document.getElementById("btn-starter-update")?.addEventListener("click", () => {
      store.talkOutline = JSON.parse(JSON.stringify(STARTER_TEMPLATES.update));
      saveStore();
      renderTalkArchitect();
      toast("Loaded 3-Min Work Update starter outline (4 beats).");
    });

    document.getElementById("btn-starter-keynote")?.addEventListener("click", () => {
      store.talkOutline = JSON.parse(JSON.stringify(STARTER_TEMPLATES.keynote));
      saveStore();
      renderTalkArchitect();
      toast("Loaded 5-Min Structured Talk starter outline (5 beats).");
    });

    document.getElementById("btn-rehearse-talk")?.addEventListener("click", openRehearsal);
    document.getElementById("btn-rehearse-close")?.addEventListener("click", closeRehearsal);
    document.getElementById("btn-rehearse-done-close")?.addEventListener("click", closeRehearsal);
    document.getElementById("btn-rehearse-again")?.addEventListener("click", openRehearsal);

    document.getElementById("btn-rehearse-prev")?.addEventListener("click", () => {
      if (rState.idx > 0) {
        rState.idx -= 1;
        renderRehearseBeat();
      }
    });

    document.getElementById("btn-rehearse-next")?.addEventListener("click", () => {
      if (rState.idx < rState.beats.length - 1) {
        rState.idx += 1;
        renderRehearseBeat();
      } else {
        finishRehearsal();
      }
    });

    document.getElementById("btn-rehearse-finish")?.addEventListener("click", finishRehearsal);
    document.getElementById("btn-fire-interruption")?.addEventListener("click", fireSurpriseQuestion);
    document.getElementById("btn-return-to-route")?.addEventListener("click", () => {
      rState.inInterruption = false;
      clearInterval(rState.interruptTimer);
      document.getElementById("rehearse-interruption").hidden = true;
      toast("Returned cleanly to your route.");
    });

    document.getElementById("btn-rehearse-rec")?.addEventListener("click", async () => {
      const btn = document.getElementById("btn-rehearse-rec");
      if (rState.recorder && rState.recorder.state === "recording") {
        rState.recorder.stop();
        btn.textContent = "Record Full Run";
        return;
      }
      if (!navigator.mediaDevices || !window.MediaRecorder) {
        toast("Live mic unavailable in this browser context.");
        return;
      }
      try {
        const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
        rState.chunks = [];
        rState.recorder = new MediaRecorder(stream);
        rState.recorder.ondataavailable = (e) => {
          if (e.data.size > 0) rState.chunks.push(e.data);
        };
        rState.recorder.onstop = async () => {
          stream.getTracks().forEach((t) => t.stop());
          const blob = new Blob(rState.chunks, { type: "audio/webm" });
          const player = document.getElementById("rehearse-audio-player");
          player.src = URL.createObjectURL(blob);
          document.getElementById("rehearse-acoustic-wrap").hidden = false;
          try {
            const analysis = await window.AcousticMirror.analyzeBlob(blob);
            rState.acoustic = analysis;
            window.AcousticMirror.renderWaveform(document.getElementById("rehearse-acoustic-canvas"), analysis);
            document.getElementById("rehearse-acoustic-metrics").innerHTML = `
              <div class="acoustic-metric"><div class="acoustic-metric-val">${analysis.openingPauseSec.toFixed(2)}s</div><div class="acoustic-metric-lbl">Opening pause</div></div>
              <div class="acoustic-metric"><div class="acoustic-metric-val">${analysis.deliberatePauseCount}</div><div class="acoustic-metric-lbl">Deliberate pauses</div></div>
              <div class="acoustic-metric"><div class="acoustic-metric-val">${analysis.speechRatioPct}%</div><div class="acoustic-metric-lbl">Speech ratio</div></div>
              <div class="acoustic-metric"><div class="acoustic-metric-val">${analysis.dynamicRangeDb.toFixed(1)} dB</div><div class="acoustic-metric-lbl">Dynamic range</div></div>
            `;
          } catch {}
        };
        rState.recorder.start();
        btn.textContent = "Stop Recording";
        toast("Recording full talk locally…");
      } catch {
        toast("Microphone permission declined.");
      }
    });

    document.getElementById("btn-save-talk-rehearsal")?.addEventListener("click", () => {
      const record = {
        schema_version: "1.0",
        record_type: "practice_record",
        record_id: `talk-${Date.now()}`,
        recorded_at: new Date().toISOString(),
        consent_scope: "local_only_not_research_evidence",
        claim_boundary: "Local full-talk rehearsal log; tracks timing and recovery, not validated effectiveness.",
        approach_number: 1,
        approach_title: `Full Talk: ${rState.title}`,
        canonical_job: "transition_or_structure",
        prompt_text: `${rState.beats.length} beats (${formatSec(rState.totalElapsed)} total, ${rState.interruptionsHandled} surprise Q&As)`,
        modality: "full_talk_rehearsal",
        what_worked: `Completed ${rState.beats.length} beats in ${formatSec(rState.totalElapsed)} and handled ${rState.interruptionsHandled} interruption(s).`,
        what_broke_down: "Review per-beat timing deltas above for rushed or stretched transitions.",
        next_revision: "Tighten the longest beat by 15 seconds on the next pass.",
        beat_timings: rState.beats.map((b, i) => ({
          beat: b.label,
          actual_sec: rState.beatElapsed[i] || 0,
          target_sec: rState.beatTargetSec,
        })),
        ...(rState.acoustic
          ? {
              acoustic_observation: {
                duration_sec: rState.acoustic.durationSec,
                opening_pause_sec: rState.acoustic.openingPauseSec,
                deliberate_pause_count: rState.acoustic.deliberatePauseCount,
                speech_ratio_pct: rState.acoustic.speechRatioPct,
                dynamic_range_db: rState.acoustic.dynamicRangeDb,
              },
            }
          : {}),
      };
      store.practiceRecords.unshift(record);
      saveStore();
      renderAdaptiveQueue();
      renderLedger();
      toast("Saved full talk rehearsal to your local ledger.");
    });

    document.addEventListener("keydown", (e) => {
      if (overlay.hidden || !rState.active) return;
      if (e.key === "Escape") closeRehearsal();
      else if (e.key === "ArrowRight") document.getElementById("btn-rehearse-next")?.click();
      else if (e.key === "ArrowLeft") document.getElementById("btn-rehearse-prev")?.click();
    });
  }

  function renderSavedDeconstructions() {
    const el = document.getElementById("saved-deconstructions-list");
    if (!el) return;
    const list = store.deconstructions || [];
    if (!list.length) {
      el.innerHTML = "";
      return;
    }
    el.innerHTML = `
      <span class="step-label" style="margin-bottom:6px">Your Saved 6-Pass Deconstructions (${list.length})</span>
      ${list
        .map(
          (d) => `
          <div class="plan-item" style="padding:8px 0">
            <strong>${esc(d.title)}</strong> <span class="badge badge-neutral">${esc(d.arena.replace(/_/g, " "))}</span>
            <p style="margin:4px 0 0; font-size:0.84rem; color:var(--ink-soft)"><strong>Moves:</strong> ${esc(d.moves)} · <strong>Skeleton:</strong> ${esc(d.skeleton)}</p>
          </div>`
        )
        .join("")}
    `;
  }

  document.getElementById("clip-deconstruct-form")?.addEventListener("submit", (e) => {
    e.preventDefault();
    if (!Array.isArray(store.deconstructions)) store.deconstructions = [];
    const entry = {
      id: `dec-${Date.now()}`,
      recorded_at: new Date().toISOString(),
      title: document.getElementById("dec-title").value.trim(),
      arena: document.getElementById("dec-arena").value,
      moves: document.getElementById("dec-moves").value.trim(),
      turning_point: document.getElementById("dec-turning").value.trim(),
      skeleton: document.getElementById("dec-skeleton").value.trim(),
      non_fit: document.getElementById("dec-nonfit").value.trim(),
    };
    store.deconstructions.unshift(entry);
    saveStore();
    addTalkBeat(entry.title, entry.arena.replace(/_/g, " "), entry.skeleton);
    renderSavedDeconstructions();
    e.target.reset();
  });

  // =========================================================================
  // HORIZON 2: LIVE ADVERSARIAL ARENA SPARRING SIMULATOR (5 PERSONAS x 3 ROUNDS)
  // =========================================================================
  const SPARRING_PERSONAS = {
    congress_chair: {
      label: "Congressional Oversight Chair",
      engine: "Engine 3 · Adversarial Pressure & Two-Track Separation",
      rounds: [
        {
          trap: "Compound Loaded Binary",
          prompt:
            "Yes or no: you knew about the 14% defect rate in March and deliberately kept it from the public to protect your quarterly stock price, didn't you?",
          interruption_prompt:
            "HOLD ON — I'm reclaiming my time! Don't filibuster—answer timing and intent in one crisp sentence!",
          target_play: "Two-Track Separation (split timing from intent; answer both crisply in <45 words).",
          model_response:
            "Senator, that blends two distinct issues: timing and intent. On timing, yes—disclosure went out 18 hours late, and that was unacceptable. On intent, no—there was zero directive to conceal it, as the March 4 engineering logs show.",
          trap_keywords: ["two", "separate", "distinct", "timing", "intent", "first", "second", "premise", "neither"],
        },
        {
          trap: "Clock-Reclaim Interruption",
          prompt:
            "Reclaiming my time! Don't give me corporate talking points—just tell the American people whether you personally signed off on delaying the alert.",
          interruption_prompt:
            "TIME IS EXPIRING — Yes or no: did your signature appear on the delay order on March 4?",
          target_play: "Bounded Honesty + Direct 1-Sentence Record Anchor (zero defensiveness).",
          model_response:
            "No, I did not sign off on delaying it. I authorized the patch at 9:15 AM on March 4, and we have since automated public alerts so no single approval can create a bottleneck.",
          trap_keywords: ["no", "yes", "march", "signed", "authorized", "record", "log", "fact", "specifically"],
        },
        {
          trap: "Final Accountability Close",
          prompt:
            "Why should this committee trust a single promise you make today when your own internal standard failed?",
          interruption_prompt:
            "STOP THERE — We've heard promises before! Name one verifiable external guardrail starting this week.",
          target_play: "Vulnerability-to-Standard Reset (own the miss + cite verifiable external guardrail).",
          model_response:
            "You shouldn't trust a promise—you should trust verifiable proof. Starting this week, our defect telemetry publishes to an independent third-party auditor every 72 hours, and we welcome the committee reviewing that feed directly.",
          trap_keywords: ["audit", "verify", "proof", "independent", "metric", "report", "standard", "guardrail", "data"],
        },
      ],
    },
    scotus_counsel: {
      label: "SCOTUS / Cross-Exam Counsel",
      engine: "Engine 2 & 3 · Hypothetical Stress-Test & Limiting Principle",
      rounds: [
        {
          trap: "Slippery-Slope Hypothetical",
          prompt:
            "Counsel, suppose we adopt your rule today. What stops any single local official from disqualifying a rival under that exact same standard next Tuesday?",
          interruption_prompt:
            "Counsel, pause — you're reciting background. State your exact 1-sentence limiting principle right now.",
          target_play: "State a crisp 1-sentence limiting principle immediately before elaborating.",
          model_response:
            "Your Honor, two statutory guardrails prevent that: first, our rule requires a final adjudicated record under Section 3; second, federal appellate review stays any local order automatically.",
          trap_keywords: ["guardrail", "limit", "two", "distinction", "standard", "only", "requires", "boundary", "narrow"],
        },
        {
          trap: "Own-Words Contradiction Lock",
          prompt:
            "On page 12 of your brief you wrote that notice is mandatory. Now you are telling this Court it is optional. Which is it?",
          interruption_prompt:
            "Counsel, don't hedge — reconcile page 12 with subsection (b) in under 25 words.",
          target_play: "Harmonize or Concede Cleanly Without Hedging (reconcile the scope in one sentence).",
          model_response:
            "Page 12 addresses formal enforcement actions, where notice is strictly mandatory. Today's dispute involves an emergency temporary hold, which subsection (b) explicitly exempts for 48 hours.",
          trap_keywords: ["page", "distinction", "scope", "different", "applies", "exception", "separate", "specifically", "section"],
        },
        {
          trap: "Final Weighing Question",
          prompt:
            "Even if your textual reading is plausible, why shouldn't the practical chaos of implementing it end the case right here?",
          interruption_prompt:
            "Your red light is on, Counsel — compare the practical risk on both sides in one sentence.",
          target_play: "Scoreboard Reframe (compare practical risk on *both* sides of the ledger).",
          model_response:
            "Because the alternative creates larger chaos: leaving the rule undefined invites 50 conflicting interpretations. A bright-line standard today gives every lower court one predictable test tomorrow.",
          trap_keywords: ["alternative", "both", "predictable", "clear", "standard", "chaos", "cost", "risk", "compare"],
        },
      ],
    },
    oxford_debate: {
      label: "Oxford Debate Crossfire Opponent",
      engine: "Engine 2 · Steelman-Then-Break & Frame Lock",
      rounds: [
        {
          trap: "False-Binary Scoreboard Hijack",
          prompt:
            "My opponent wants you to choose safety over innovation—which means surrendering technological leadership for the next decade. Why should this house vote for stagnation?",
          interruption_prompt:
            "Point of Information! You still haven't denied that your rules slow deployment—answer that directly!",
          target_play: "Refuse the false binary + flip the scoreboard in <= 35 words.",
          model_response:
            "That assumes safety and speed are opposites. Aviation didn't slow down because of checklists—it scaled because passengers trusted the planes. Guardrails are what unlock adoption at scale.",
          trap_keywords: ["assumes", "false", "neither", "both", "not", "actually", "trust", "scale", "instead"],
        },
        {
          trap: "Cherry-Picked Anecdote",
          prompt:
            "Tell that to the three startups that shut down last year because of compliance delays—are they just collateral damage to you?",
          interruption_prompt:
            "Point of Order! Don't dodge the three founders—give this house the actual denominator!",
          target_play: "Honor the human case + restore the representative denominator.",
          model_response:
            "Those founders deserve faster review, and I support tiered exemptions for small teams. But three delays cannot override the 400,000 consumers harmed when unverified systems fail in production.",
          trap_keywords: ["fair", "agree", "support", "but", "however", "denominator", "data", "scale", "protect"],
        },
        {
          trap: "Closing Criterion Clash",
          prompt:
            "Give this house one single reason to reject our motion when every trend line favors deregulation.",
          interruption_prompt:
            "Ten seconds left! Land your sharpest antithesis without repeating your opener!",
          target_play: "Sharp Antithesis + Memorable 8-Word Blade.",
          model_response:
            "Because markets price today's quarterly upside, never tomorrow's irreversible tail risk. Smart rules don't kill innovation—they keep the game playable.",
          trap_keywords: ["because", "not", "instead", "risk", "standard", "rule", "future", "trust", "irreversible"],
        },
      ],
    },
    board_cfo: {
      label: "Skeptical Board CFO",
      engine: "Engine 1 & 2 · BLUF Compression & Cost-of-Inaction Flip",
      rounds: [
        {
          trap: "Impatient Upfront-Cost Challenge",
          prompt:
            "Skip the vision slides. You're asking for $1.2M in Q3 when we're tightening burn. Give me the bottom line in 20 seconds.",
          interruption_prompt:
            "Cut the preamble — what is the payback period and what do we lose if we wait until Q4?",
          target_play: "BLUF Headline First + Payback Math + Cost of Inaction.",
          model_response:
            "Bottom line: $1.2M stops $3.4M in annualized churn from checkout latency, paying back in 16 weeks. Waiting until Q4 costs us $850K in lost renewals we cannot recover.",
          trap_keywords: ["bottom line", "recommend", "payback", "churn", "cost", "return", "roi", "weeks", "million", "percent"],
        },
        {
          trap: "Execution-Risk Press",
          prompt:
            "Your team missed the Q1 migration by six weeks. Why should I believe this timeline won't slip too?",
          interruption_prompt:
            "Wait — don't promise effort. What exact spend gate protects the board at week 4?",
          target_play: "Own Q1 plainly + cite the exact structural safeguard changed since Q1.",
          model_response:
            "Fair challenge—we underestimated legacy schema lockups in Q1. For Q3, 70% of the code is already benchmarked in staging, and we've gated spend in two milestones so you can pause at week 4 if latency doesn't drop 30%.",
          trap_keywords: ["fair", "missed", "learned", "milestone", "gate", "staging", "verified", "checkpoint", "proof"],
        },
        {
          trap: "Scope-Cut Tradeoff",
          prompt:
            "If I only approve half the budget today, what do we cut?",
          interruption_prompt:
            "Be decisive — Option A or Option B at $600K, and what percentage of savings do we keep?",
          target_play: "Clean Decision-Criteria Tradeoff (Option A vs Option B, zero whining).",
          model_response:
            "At $600K we ship the checkout latency fix first—capturing 80% of the churn savings—and defer international multi-currency to Q4. I recommend approving phase one today.",
          trap_keywords: ["option", "phase", "first", "cut", "defer", "recommend", "priority", "80%", "save"],
        },
      ],
    },
    hostile_journalist: {
      label: "Hostile Investigative Journalist",
      engine: "Engine 3 & 5 · Premise Refusal & Composure Aikido",
      rounds: [
        {
          trap: "Gotcha Soundbite Bait",
          prompt:
            "Former employees say your culture is toxic and leadership simply doesn't care about burnout. Do you deny that?",
          interruption_prompt:
            "Wait — we're live on air! Are you calling those former employees liars?",
          target_play: "Refuse the caricature calmly + separate real feedback from sweeping label.",
          model_response:
            "I take every former teammate's feedback seriously, and we've had crunch periods we shouldn't have. What I reject is the idea that we don't care—we cut on-call load by 40% over the last two quarters and published the metrics internally.",
          trap_keywords: ["separate", "reject", "feedback", "fact", "data", "cut", "changed", "specifically", "premise"],
        },
        {
          trap: "Uncomfortable Silence Press",
          prompt:
            "You still haven't answered whether you'd resign if the independent review finds policy violations.",
          interruption_prompt:
            "Viewers just heard a non-answer — yes or no, will you commit to publishing the findings?",
          target_play: "Hold Calm Boundary (refuse speculative hypotheticals; anchor to real accountability).",
          model_response:
            "I don't speculate on hypotheticals before seeing evidence. What I will commit to on the record is publishing the full independent findings and implementing every single remediation recommendation within 30 days.",
          trap_keywords: ["hypothetical", "record", "commit", "publish", "evidence", "findings", "accountable", "facts"],
        },
        {
          trap: "Closing Ambush Pivot",
          prompt:
            "One last question—isn't this entire interview just PR damage control?",
          interruption_prompt:
            "We have 15 seconds to commercial — why should anyone watching believe you?",
          target_play: "Elephant-First Dry Reset + Concrete Proof Close.",
          model_response:
            "Fair to be skeptical—anyone in your seat should ask that. Judge us by the public scorecard we release on the first of every month, not by anything I say in a studio today.",
          trap_keywords: ["fair", "skeptical", "judge", "scorecard", "public", "proof", "results", "actions", "data"],
        },
      ],
    },
    deal_negotiator: {
      label: "Tough Deal / Salary Negotiator",
      engine: "Engine 2 & 3 · Value Anchoring, Tactical Labeling & Clean Boundaries",
      rounds: [
        {
          trap: "Lowball Anchor + 'Budget Is Frozen'",
          prompt:
            "We really like you, but our compensation band is locked at $145K—which is $25K below what you asked. Everyone here starts at the midpoint. Can you sign at $145K?",
          interruption_prompt:
            "Don't recite market blogs — our band is fixed. Give me one concrete reason to reopen the numbers.",
          target_play: "Label their constraint calmly + anchor to one verified outcome + ask a 'how' question.",
          model_response:
            "It sounds like base band exceptions are tough to approve right now. Given the $400K in renewal savings I delivered last year, how can we bridge that $25K gap using a sign-on bonus, equity, or a written 6-month milestone review?",
          trap_keywords: ["sounds", "constraint", "bridge", "how", "milestone", "equity", "bonus", "value", "review"],
        },
        {
          trap: "False Urgency / Exploding Offer",
          prompt:
            "Look, we have another finalist ready to accept. If you don't sign this exact package by 5 PM today, we have to move on.",
          interruption_prompt:
            "Yes or no — are you in today or are we calling the second candidate?",
          target_play: "Stay calm, refuse to sign blind under fake rush, and set one short concrete decision gate.",
          model_response:
            "I want this role and I respect your hiring timeline, so I won't drag this out. I cannot sign a multi-year commitment without seeing the written milestone terms—if you send them this afternoon, I will give you a clear answer by 10 AM tomorrow.",
          trap_keywords: ["respect", "timeline", "written", "terms", "clear", "answer", "tomorrow", "commit", "review"],
        },
        {
          trap: "Final Flinch / Walk-Away Test",
          prompt:
            "We bumped it by $5K, and that is truly our final ceiling. If you walk away over $20K, you're leaving a great team on the table.",
          interruption_prompt:
            "Last chance — take the extra $5K right now or we close the req.",
          target_play: "Hold your walk-away boundary calmly with zero guilt or hostility, leaving the door open cleanly.",
          model_response:
            "I appreciate you moving $5K—that shows good faith. My floor for this scope is $165K total cash or a written 6-month trigger to get there. If the budget cannot support that today, I will pass cleanly and stay in touch for future roles.",
          trap_keywords: ["appreciate", "floor", "scope", "written", "trigger", "budget", "pass", "cleanly", "boundary"],
        },
      ],
    },
    angry_stakeholder: {
      label: "Angry Stakeholder / Difficult 1-on-1",
      engine: "Engine 2 & 5 · De-Escalation, Zero-Spin Ownership & Calm Boundaries",
      rounds: [
        {
          trap: "Heat & Blame Explosion",
          prompt:
            "Your team blew the Tuesday release, my clients screamed at me all morning, and nobody even warned us! Are you even paying attention over there?",
          interruption_prompt:
            "Skip the corporate apology — tell me plainly why my clients found out before I did!",
          target_play: "Lower speed, own the miss in one plain sentence with zero spin, and name the exact impact.",
          model_response:
            "You are right to be angry—we broke the Tuesday release and failed to warn you before your clients saw it. That is on me, not on your team. Here is the exact cause and the fix we are pushing by 4 PM today.",
          trap_keywords: ["right", "angry", "broke", "failed", "own", "plainly", "cause", "fix", "today"],
        },
        {
          trap: "Personal Attack / Respect Boundary Test",
          prompt:
            "Honestly, this proves you're incompetent and you don't care about anyone outside your own department.",
          interruption_prompt:
            "Am I wrong? Because it sure looks like you only care about your own dashboard!",
          target_play: "Set a calm, firm boundary against personal insults without raising your voice, then return to facts.",
          model_response:
            "I hear how frustrated you are, and I own the missed handoff. I want to fix this with you, and I can do that best if we stick to the problem rather than personal attacks. Let's look at the two client accounts affected first.",
          trap_keywords: ["frustrated", "own", "problem", "facts", "personal", "boundary", "fix", "accounts", "calm"],
        },
        {
          trap: "Trust-Rebuild Proof Demand",
          prompt:
            "You promised better checks last quarter too. Why should I trust a single word you're saying right now?",
          interruption_prompt:
            "Don't ask me to trust you — what can I verify with my own eyes this Friday?",
          target_play: "Refuse to ask for blind trust; offer a dated, verifiable check-in they control.",
          model_response:
            "You shouldn't take my word on faith after a repeat miss. Judge us on two concrete checks: an automated pre-release alert routed to your Slack by Thursday noon, and a 10-minute Friday review where we inspect the staging logs together.",
          trap_keywords: ["faith", "judge", "verify", "concrete", "alert", "friday", "review", "logs", "proof"],
        },
      ],
    },
    skeptical_vc_bar_raiser: {
      label: "Skeptical VC / Hiring Bar-Raiser",
      engine: "Engine 1 & 3 · 30-Second Proof, Clean Miss Ownership & Risk Defense",
      rounds: [
        {
          trap: "30-Second Positioning Stress Test",
          prompt:
            "I've heard ten pitches and interviewed ten candidates this week who all sound identical. In 20 seconds, what do you actually do better than everyone else—with zero buzzwords?",
          interruption_prompt:
            "Stop using vague adjectives — give me one concrete before-and-after number!",
          target_play: "1-sentence plain positioning + 1 verified number with baseline and timeframe.",
          model_response:
            "We cut hospital billing denials before claims are submitted. Across 14 clinics over six months, we dropped first-pass rejection rates from 18% to 6%, recovering $1.1M in cash flow without adding staff.",
          trap_keywords: ["cut", "baseline", "months", "percent", "from", "clinics", "recovered", "measured", "concrete"],
        },
        {
          trap: "Owning a Past Miss Cleanly",
          prompt:
            "Walk me through the biggest target you missed in the last two years—and don't give me a disguised humblebrag.",
          interruption_prompt:
            "Wait — was that really your teammates' fault, or what exact call did YOU get wrong?",
          target_play: "Own the real mistake in sentence one, skip excuses, and state the exact system change you kept.",
          model_response:
            "Last year I shipped our self-serve tier six weeks late and 40% under adoption target because I skipped customer onboarding tests to hit an arbitrary date. Since then, I gate every launch on five live user walkthroughs before code freeze.",
          trap_keywords: ["missed", "because", "skipped", "my", "wrong", "changed", "gate", "walkthroughs", "lesson"],
        },
        {
          trap: "The 'Why Won't BigCo Kill You?' Moat Test",
          prompt:
            "If a major incumbent copies your core feature next quarter and bundles it for free, why doesn't your entire plan collapse?",
          interruption_prompt:
            "Don't tell me they're 'too slow' — name the exact structural edge that survives a free clone.",
          target_play: "Concede features are copyable + pin one structural edge (workflow, data, distribution) + name the 90-day proof test.",
          model_response:
            "Fair question—a single feature is never a moat. Our edge is deep integration into 14 clinics' nightly billing rules, where switching breaks compliance audits; 92% of cohorts stayed after month six, and our next 90-day test is repeating that across 20 new sites.",
          trap_keywords: ["fair", "feature", "moat", "edge", "integration", "retention", "switching", "test", "cohorts"],
        },
      ],
    },
    panel_moderator: {
      label: "Fast-Moving Panel Moderator",
      engine: "Engine 1 & 4 · Floor Claiming, 3-Beat Impromptu Bridge & Clean Handoff",
      rounds: [
        {
          trap: "Claiming the Floor Without Hogging Airtime",
          prompt:
            "Two other panelists just argued back and forth for three minutes while you sat silent. You have a 2-second breath to jump in—claim the floor cleanly without sounding pushy.",
          interruption_prompt:
            "Jump in now or I'm moving to the next topic — give me your sharp contrast in 20 seconds!",
          target_play: "Echo one phrase from the last speaker + deliver a 1-sentence contrast + stop cleanly.",
          model_response:
            "To build on Priya's point about speed—speed only helps if teams know what to stop doing. At our company, cutting three weekly status meetings saved six hours per engineer, which mattered more than any new tool.",
          trap_keywords: ["build", "point", "contrast", "only", "example", "saved", "hours", "clean", "short"],
        },
        {
          trap: "Cold-Call / Mind-Goes-Blank Recovery",
          prompt:
            "Surprise pivot straight to you: a live audience member asks how small teams should govern AI tools with zero dedicated security staff. Go—right now!",
          interruption_prompt:
            "Don't stall with 'umm' — give us a 3-beat answer: one point, one example, one takeaway!",
          target_play: "1-second breath + framing stem + 3-beat bridge (Point → Example → Takeaway).",
          model_response:
            "That comes down to one simple rule: block sensitive customer data before picking tools. For example, a 12-person team I advised wrote a one-page red-line list—no client PII in public prompts—and reviewed it in 15 minutes. Start with clear red lines, not heavy software.",
          trap_keywords: ["rule", "example", "first", "one", "start", "clear", "point", "takeaway", "simple"],
        },
        {
          trap: "15-Second Hard Time-Cut",
          prompt:
            "We have 15 seconds left before the session ends! Give this room the single takeaway they should actually use on Monday morning.",
          interruption_prompt:
            "Ten seconds! Land one plain sentence and hand the mic back!",
          target_play: "Drop extra bullets immediately, land one 12-word action line, and hand back the floor cleanly.",
          model_response:
            "Monday morning, pick one recurring meeting, cut it in half, and open with the decision in sentence one. Back to you.",
          trap_keywords: ["monday", "one", "decision", "sentence", "cut", "action", "back", "clear", "short"],
        },
      ],
    },
    skeptical_enterprise_buyer: {
      label: "Skeptical Enterprise Buyer",
      engine: "Engine 1 & 2 · Pain-Before-Pitch Discovery, Objection Disarming & Co-Created Urgency",
      rounds: [
        {
          trap: "The 'Just Send Me an Email' Brush-Off",
          prompt:
            "Look, I have five minutes before my next call. We already have a vendor for this—just email me your deck and I'll reach out if we ever need anything.",
          interruption_prompt:
            "Seriously, don't pitch me right now — either tell me why this matters in one line or send the email!",
          target_play: "Agree cleanly to send a short note, make saying no safe, and ask one plain diagnostic question.",
          model_response:
            "Happy to send a two-line note—and if this isn't a priority this quarter, tell me and I will close the loop. Before I hit send, where does your current setup still force your team into manual work every week?",
          trap_keywords: ["note", "priority", "close", "current", "manual", "where", "question", "loop", "safe"],
        },
        {
          trap: "Sticker-Price Shock ('You're Double Our Current Vendor')",
          prompt:
            "I glanced at your pricing sheet—you're nearly twice what we pay today. Unless you can cut 40% off the top, there's nothing to talk about.",
          interruption_prompt:
            "Can you match their price or not? Yes or no!",
          target_play: "Refuse to discount reflexively; label the sticker shock and compare price to the measurable cost of inaction.",
          model_response:
            "It sounds like the upfront fee looks steep next to your current contract, and I can't cut 40% off the license. You told me manual invoice rework costs your team 18 hours a week—should we test whether we cut that in half on a 2-week pilot before talking full price?",
          trap_keywords: ["sounds", "steep", "rework", "cost", "hours", "pilot", "test", "value", "inaction"],
        },
        {
          trap: "Stalled Urgency ('Call Me Back Next Year')",
          prompt:
            "This actually looks useful, but Q4 is packed and legal is slow. Let's circle back in six months when things calm down.",
          interruption_prompt:
            "Don't pressure me with your quarter-end quota — why does waiting six months actually hurt US?",
          target_play: "Drop artificial sales pressure; mirror their own stated cost of waiting and offer a small, buyer-controlled step.",
          model_response:
            "No pressure from my calendar—if waiting six months is the right call, we should wait. The only reason I ask is you mentioned peak billing starts in February; if we wait until spring, you carry another full peak of manual errors. Want to run a zero-migration shadow check this month, or park it until May?",
          trap_keywords: ["pressure", "wait", "peak", "cost", "february", "shadow", "park", "choice", "your"],
        },
      ],
    },
    nontechnical_ceo_review: {
      label: "Non-Technical CEO in Tech Review",
      engine: "Engine 1 & 2 · Plain-Language Business Translation, Honest Risk & 3-Option Tradeoffs",
      rounds: [
        {
          trap: "Impatient Jargon Cut-Off",
          prompt:
            "Hold on—you've said 'eventual consistency', 'sharding', and 'p99 tail latency' three times. Pretend I don't care how the servers work: what breaks for customers if I say no today?",
          interruption_prompt:
            "Zero acronyms! Give me the customer and dollar impact in one plain sentence!",
          target_play: "Drop all technical jargon immediately; state the customer/revenue impact of waiting in one everyday sentence.",
          model_response:
            "In plain words: when traffic doubles during November sales, one in ten checkout orders will time out and fail. Fixing the bottleneck now takes three weeks of engineering time and delays two minor dashboard features.",
          trap_keywords: ["plain", "customers", "checkout", "fail", "weeks", "delays", "impact", "sales", "simple"],
        },
        {
          trap: "False Zero-Risk Demand",
          prompt:
            "If I give you those three weeks and delay the dashboard features, can you guarantee me 100% that checkout won't go down in November?",
          interruption_prompt:
            "Don't hedge with math — yes or no, is checkout 100% safe if we fund this?",
          target_play: "Refuse to promise fake zero-risk; state the honest risk reduction plus the exact automatic guardrail.",
          model_response:
            "I can't promise 100% zero risk on any live system, and I won't mislead you. What this fix does is move our failure threshold from 2x traffic to 6x traffic, paired with an automatic queue fallback so even a spike slows checkout by two seconds instead of dropping orders.",
          trap_keywords: ["promise", "risk", "threshold", "fallback", "guardrail", "honest", "spike", "orders", "safe"],
        },
        {
          trap: "Scope-Creep Squeeze ('Do Both!')",
          prompt:
            "Sales already promised those dashboard features to two big accounts. Why can't your team just ship the features AND fix checkout in the same three weeks?",
          interruption_prompt:
            "Give me a real tradeoff menu — don't just tell me it's impossible!",
          target_play: "Avoid defensive pushback; lay out three clear options (A/B/C) with explicit costs and ask the CEO to pick.",
          model_response:
            "Both matter, and we have six engineers for three weeks. Option A: ship the features first and accept checkout timeout risk in November. Option B: run a 10-day targeted checkout patch that handles 4x load, then ship one feature before Thanksgiving. Option C: full 3-week fix and move both features to December. I recommend Option B—which risk do you want us to carry?",
          trap_keywords: ["option", "tradeoff", "engineers", "recommend", "risk", "patch", "choose", "carry", "menu"],
        },
      ],
    },
    defensive_direct_report: {
      label: "Defensive Direct Report",
      engine: "Engine 2 & 4 · High-Candor Care, Camera-Ready Behavior & Socratic Coaching",
      rounds: [
        {
          trap: "Instant Defensiveness & Blame Deflection",
          prompt:
            "Wait—are you seriously saying I dropped the ball on the release? Product changed the spec twice, QA was backed up, and I worked until 9pm. It feels like you're blaming me for everyone else's mess.",
          interruption_prompt:
            "Stop generalizing! Tell me one exact thing I actually did wrong instead of attacking my work ethic!",
          target_play: "Acknowledge their effort, drop any blanket label, and name one specific observable moment and its impact.",
          model_response:
            "I'm not questioning your effort—I know you put in late nights and the spec churn was real. I'm raising one specific moment: on Tuesday when the API slipped two days, QA didn't hear until Thursday afternoon, which stalled their whole test window. I want you leading these launches, so let's fix the handoff signal.",
          trap_keywords: ["effort", "specific", "tuesday", "moment", "impact", "handoff", "leading", "not", "blame"],
        },
        {
          trap: "Silent Shutdown ('Fine, Just Tell Me What You Want')",
          prompt:
            "Fine. Whatever process you want me to follow, just write it down and I'll do it. Are we done?",
          interruption_prompt:
            "I already said I'll do it — why are you still pushing?",
          target_play: "Name the tension calmly without lecturing; ask one genuine Socratic question so they co-own the habit.",
          model_response:
            "I hear you saying fine, and it sounds like that landed hard—I don't want to hand you a checklist you hate. Help me see what made flagging the slip on Tuesday feel risky or pointless from your side, so we build a check that actually helps you.",
          trap_keywords: ["sounds", "hard", "help", "see", "side", "build", "check", "together", "perspective"],
        },
        {
          trap: "Vague Agreement That Won't Stick",
          prompt:
            "Okay, yeah, I'll communicate better next sprint and try to keep everyone updated more often.",
          interruption_prompt:
            "'Communicate better' is too vague — lock in one concrete observable habit we can check next Wednesday!",
          target_play: "Turn vague goodwill into one tiny, observable, dated habit and verify with a quick teach-back.",
          model_response:
            "I appreciate that—let's make it concrete so neither of us has to guess. How about a two-line Slack note in the launch channel every Wednesday by 2pm listing green, yellow, or red on the API handoff? Does that fit your week, or would a different day work better?",
          trap_keywords: ["concrete", "wednesday", "two-line", "channel", "red", "habit", "fit", "observable", "check"],
        },
      ],
    },
    emotional_tribute_room: {
      label: "Emotional Tribute / Town-Hall Room",
      engine: "Engine 1 & 4 · Camera-Ready Human Scenes, Grounded Pauses & Cliché-Free Closure",
      rounds: [
        {
          trap: "The Hallmark Cliché Trap",
          prompt:
            "You're about to toast a retiring mentor in front of 120 colleagues and family. The last two speakers already said 'she was an inspiration' and 'words cannot express.' How do you open so the room actually leans in?",
          interruption_prompt:
            "Cut every greeting-card adjective! Put us inside one real moment only she lived!",
          target_play: "Open with one specific time, place, and small human detail—zero generic superlatives.",
          model_response:
            "Three winters ago, our main lab lost power at 6:30 in the morning. When I walked in expecting panic, Maya was sitting on an upside-down milk crate with a thermos of coffee and a yellow legal pad, calmly mapping the day's schedule by flashlight.",
          trap_keywords: ["morning", "detail", "scene", "coffee", "flashlight", "moment", "specific", "place", "concrete"],
        },
        {
          trap: "Throat Tightening / Emotion Rising Mid-Speech",
          prompt:
            "Halfway through the story, you look at her family in the front row and your voice catches. The room goes completely quiet. What do you do right now?",
          interruption_prompt:
            "Don't rush past it or apologize ten times — how do you steady yourself and keep the room with you?",
          target_play: "Hold a calm 2-second breath without apologizing, ground your feet, and resume on one short concrete line.",
          model_response:
            "[Pause two full seconds, slow breath.] That flashlight moment is who Maya is when the room gets dark. She never raised her voice; she just pulled up a second crate and asked what you needed first.",
          trap_keywords: ["pause", "breath", "moment", "short", "calm", "ground", "voice", "steady", "concrete"],
        },
        {
          trap: "The Rambling Ending Trap",
          prompt:
            "You've hit the 2-minute-45-second mark and the room is warm and smiling—you're tempted to add two more inside jokes from 2019. Land the speech cleanly right now.",
          interruption_prompt:
            "Skip the extra inside jokes — give everyone in this room one simple line they'll remember and raise their glass to!",
          target_play: "Cut extra anecdotes immediately, connect the scene to one shared habit, and close with a 12-word toast.",
          model_response:
            "We can't keep Maya in the office, but we can keep her habit: when things break, bring a flashlight and pull up a crate. To Maya—thank you.",
          trap_keywords: ["habit", "flashlight", "keep", "toast", "thank", "short", "simple", "shared", "clean"],
        },
      ],
    },
  };

  const GATE_PRIORITY = ["premise_trap", "hedge_discipline", "evidence_anchor", "bluf_compression"];

  const ADAPTIVE_GATE_ESCALATIONS = {
    premise_trap: {
      gateLabel: "Premise-Trap / Frame Control",
      r2: {
        badge: "Adaptive Round 2 Escalation · Premise-Trap Defense",
        reason: "Round 1 accepted or missed the attacker's hidden premise. Round 2 doubles down with a sharper compound lock.",
        prompt_addon: "Don't dance around it — you didn't break my premise last round. Answer under MY framing right now!",
        interruption_prompt: "STOP — You still haven't separated the two premises! Name the split in one clean clause!",
        target_play: "Explicit Premise Split ('That combines two distinct questions: [A] and [B]') before answering.",
        extra_keywords: ["separate", "distinct", "premise", "two", "split", "frame", "reframe"],
      },
      r3: {
        badge: "Adaptive Round 3 Escalation · Premise-Trap Lockout",
        reason: "Final-round stress test on frame control: refuse the false binary and install your own decision criterion.",
        prompt_addon: "Final chance: accept my yes-or-no label on the record, or admit you have no standard.",
        interruption_prompt: "Ten seconds — refuse the false binary cleanly and state your governing standard!",
        target_play: "Premise Refusal + Governing Criterion + Verifiable Proof.",
        extra_keywords: ["separate", "standard", "criterion", "distinct", "premise", "reframe", "neither"],
      },
    },
    bluf_compression: {
      gateLabel: "BLUF Compression Discipline",
      r2: {
        badge: "Adaptive Round 2 Escalation · BLUF Compression Press",
        reason: "Round 1 fell outside the 15–65 word compression band. Round 2 cuts your runway in half.",
        prompt_addon: "You're either dodging with a one-liner or filibustering. Give me the bottom line in 20–55 crisp words — go!",
        interruption_prompt: "CUT THE PREAMBLE — Headline first, 20 to 55 words total, right now!",
        target_play: "BLUF Headline First (15–65 words total; 1 sentence verdict + 1 sentence proof).",
        extra_keywords: ["bottom line", "first", "summary", "directly", "recommend", "point"],
      },
      r3: {
        badge: "Adaptive Round 3 Escalation · 20-Second Gavel Compression",
        reason: "Final-round compression drill: land verdict + anchor inside 15–65 words before the gavel drops.",
        prompt_addon: "Clock is at zero. One tight 2–3 sentence answer (15–65 words) with zero throat-clearing.",
        interruption_prompt: "Five seconds left — land your bottom line in one crisp sentence!",
        target_play: "Ultra-Compact BLUF (20–55 words) + Concrete Record Anchor.",
        extra_keywords: ["bottom line", "recommend", "first", "clearly", "directly"],
      },
    },
    hedge_discipline: {
      gateLabel: "Hedge & Filler Discipline",
      r2: {
        badge: "Adaptive Round 2 Escalation · Zero-Hedge Interrogation",
        reason: "Round 1 contained verbal hedges/fillers ('um', 'basically', 'sort of', 'honestly'). Round 2 exploits hesitation.",
        prompt_addon: "You sounded unsure last round — 'basically' and 'sort of' won't survive this room. State your position declaratively with zero hedges.",
        interruption_prompt: "Drop the hedging! State a plain declarative verb — yes, no, or exact number!",
        target_play: "Zero-Hedge Declarative Opener (ban 'um', 'uh', 'basically', 'sort of', 'kind of', 'honestly').",
        extra_keywords: ["clearly", "specifically", "directly", "confirm", "fact", "committed"],
      },
      r3: {
        badge: "Adaptive Round 3 Escalation · Declarative Composure Test",
        reason: "Final-round anti-hedge check: deliver a calm, declarative closing line with zero softeners.",
        prompt_addon: "No qualifiers, no filler, no 'to be honest.' Give the room one clean declarative commitment.",
        interruption_prompt: "Zero filler words — give me a crisp declarative commitment on the record!",
        target_play: "Declarative Verdict + Concrete Anchor (0 hedges/fillers).",
        extra_keywords: ["confirm", "commit", "fact", "record", "recommend", "clearly"],
      },
    },
    evidence_anchor: {
      gateLabel: "Concrete Evidence / Record Anchor",
      r2: {
        badge: "Adaptive Round 2 Escalation · Record-Anchor Demand",
        reason: "Round 1 lacked a verifiable number, date, log, or milestone. Round 2 demands hard receipts.",
        prompt_addon: "That was pure abstraction — you gave me zero numbers or dates. Cite one verifiable metric, log, date, or milestone right now.",
        interruption_prompt: "HOLD ON — Give me an exact number, date, or document page — no slogans!",
        target_play: "Hard Record Anchor (cite a specific date, %, $, log, audit, or milestone).",
        extra_keywords: ["record", "audit", "log", "metric", "milestone", "data", "verified", "checkpoint"],
      },
      r3: {
        badge: "Adaptive Round 3 Escalation · Receipt-or-Retract Finale",
        reason: "Final-round proof pressure: every claim must close on a verifiable receipt.",
        prompt_addon: "Put a verifiable number, date, or public checkpoint on the record right now so we can audit it.",
        interruption_prompt: "Receipts only — cite the exact metric or date before your time expires!",
        target_play: "Verifiable Receipt Close (number + date/checkpoint + owner).",
        extra_keywords: ["audit", "record", "metric", "milestone", "scorecard", "data", "verified"],
      },
    },
    all_passed: {
      gateLabel: "All-4 Mastery Stress-Test",
      r2: {
        badge: "Adaptive Round 2 · All-4 Mastery Stress-Test",
        reason: "Round 1 cleared 4/4 gates. Round 2 raises adversarial tempo and demands you hold all 4 gates under escalation.",
        prompt_addon: "Clean opening — now let's see if you hold frame, compression, zero hedges, and hard receipts under a sharper follow-up.",
        interruption_prompt: "Impressive opener, but I'm cutting in early — hold all four gates in one tight recovery!",
        target_play: "Hold 4/4 Mastery Under Faster Tempo (frame split + 15–65w + 0 hedges + hard anchor).",
        extra_keywords: ["separate", "record", "metric", "first", "recommend"],
      },
      r3: {
        badge: "Adaptive Round 3 · Championship Closing Stress-Test",
        reason: "Prior round cleared 4/4 gates. Round 3 tests whether you can close cleanly at 4/4 without drifting.",
        prompt_addon: "Final gavel stress-test: keep your frame tight, stay inside 15–65 words, zero hedges, and lock in one verifiable receipt.",
        interruption_prompt: "Final 10 seconds — hold 4/4 precision right through the closing gavel!",
        target_play: "Championship 4/4 Close (frame + BLUF + 0 hedges + verifiable receipt).",
        extra_keywords: ["recommend", "record", "metric", "first", "standard", "checkpoint"],
      },
    },
  };

  function initSparringArena() {
    const panel = document.getElementById("sparring-arena-panel");
    if (!panel) return;

    const SpeechRecCtor = window.SpeechRecognition || window.webkitSpeechRecognition || null;

    const spState = {
      personaId: "congress_chair",
      roundIdx: 0,
      lastGrade: null,
      roundHistory: [],
      adaptiveTargetGate: null,
      voiceStartMs: null,
      voiceEndMs: null,
      sparringAcoustic: null,
      sparringAcousticLabel: "",
      fuseLabAcoustic: false,
      interruption: {
        triggered: false,
        triggeredAtSec: null,
        recovered: false,
        recoveryDelaySec: null,
        promptText: "",
        triggeredAtMs: null,
      },
    };

    let recognition = null;
    let isDictating = false;
    let spMediaRecorder = null;
    let spAudioChunks = [];
    let clockInterval = null;
    let clockStartMs = 0;
    let recoveryInterval = null;

    const personaBar = document.getElementById("sparring-persona-bar");
    const responseInput = document.getElementById("sparring-response-input");
    const sttStatusEl = document.getElementById("sparring-stt-status");
    const interimEl = document.getElementById("sparring-interim-transcript");
    const btnVoiceStart = document.getElementById("btn-sparring-voice-start");
    const btnVoiceStop = document.getElementById("btn-sparring-voice-stop");
    const btnAttachAcoustic = document.getElementById("btn-sparring-attach-acoustic");
    const acousticBadge = document.getElementById("sparring-acoustic-badge");
    const acousticBadgeText = document.getElementById("sparring-acoustic-badge-text");
    const btnClearAcoustic = document.getElementById("btn-sparring-clear-acoustic");
    const buzzerSelect = document.getElementById("sparring-buzzer-select");
    const buzzerMute = document.getElementById("sparring-buzzer-mute");
    const btnTimerStart = document.getElementById("btn-sparring-timer-start");
    const btnTriggerInterrupt = document.getElementById("btn-sparring-trigger-interrupt");
    const clockBar = document.getElementById("sparring-clock-bar");
    const clockDisplay = document.getElementById("sparring-clock-display");
    const clockProgress = document.getElementById("sparring-clock-progress");
    const interruptAlert = document.getElementById("sparring-interruption-alert");
    const interruptTextEl = document.getElementById("sparring-interruption-text");
    const recoveryClockEl = document.getElementById("sparring-recovery-clock");
    const btnRecovered = document.getElementById("btn-sparring-recovered");
    const btnCsDelete = document.getElementById("btn-cs-delete");
    const customForm = document.getElementById("custom-scenario-form");
    const customDetails = document.getElementById("custom-scenario-details");
    const csSavedList = document.getElementById("cs-saved-list");
    const deltaReplayEl = document.getElementById("sparring-delta-replay");

    function getAllPersonas() {
      const merged = { ...SPARRING_PERSONAS };
      for (const cs of store.customSparringScenarios || []) {
        if (cs && cs.id && Array.isArray(cs.rounds) && cs.rounds.length) {
          merged[cs.id] = cs;
        }
      }
      return merged;
    }

    function getActivePersonaAndRound() {
      const all = getAllPersonas();
      if (!all[spState.personaId]) {
        spState.personaId = "congress_chair";
        spState.roundIdx = 0;
      }
      const p = all[spState.personaId];
      if (spState.roundIdx >= p.rounds.length) spState.roundIdx = 0;
      return { p, r: p.rounds[spState.roundIdx] };
    }

    function getEffectiveRound(p, roundIdx) {
      const baseRound = p.rounds[roundIdx] || p.rounds[0];
      const baseKeywords =
        Array.isArray(baseRound.trap_keywords) && baseRound.trap_keywords.length
          ? baseRound.trap_keywords
          : ["separate", "first", "second", "fact", "record"];

      if (roundIdx === 0 || !spState.adaptiveTargetGate) {
        return {
          baseRound,
          escalation: null,
          gateId: null,
          gateLabel: null,
          sourceRound: null,
          effectivePrompt: baseRound.prompt,
          effectiveInterruption: baseRound.interruption_prompt,
          effectiveTargetPlay: baseRound.target_play,
          effectiveKeywords: baseKeywords,
        };
      }

      const gateId = spState.adaptiveTargetGate.gateId;
      const spec = ADAPTIVE_GATE_ESCALATIONS[gateId];
      const tier = roundIdx >= 2 ? spec?.r3 : spec?.r2;
      if (!spec || !tier) {
        return {
          baseRound,
          escalation: null,
          gateId: null,
          gateLabel: null,
          sourceRound: null,
          effectivePrompt: baseRound.prompt,
          effectiveInterruption: baseRound.interruption_prompt,
          effectiveTargetPlay: baseRound.target_play,
          effectiveKeywords: baseKeywords,
        };
      }

      const mergedKeywords = Array.from(new Set([...baseKeywords, ...(tier.extra_keywords || [])]));
      return {
        baseRound,
        escalation: tier,
        gateId,
        gateLabel: spec.gateLabel,
        sourceRound: spState.adaptiveTargetGate.sourceRound || 1,
        effectivePrompt: `${baseRound.prompt} ${tier.prompt_addon}`,
        effectiveInterruption: tier.interruption_prompt || baseRound.interruption_prompt,
        effectiveTargetPlay: `${baseRound.target_play} · Adaptive Focus: ${tier.target_play}`,
        effectiveKeywords: mergedKeywords,
      };
    }

    function resetGauntletState() {
      spState.roundIdx = 0;
      spState.lastGrade = null;
      spState.roundHistory = [];
      spState.adaptiveTargetGate = null;
      if (responseInput) responseInput.value = "";
      stopAnswerClock();
      resetInterruptionState();
      const fb = document.getElementById("sparring-feedback");
      if (fb) fb.hidden = true;
      const mb = document.getElementById("sparring-model-box");
      if (mb) mb.hidden = true;
      if (deltaReplayEl) {
        deltaReplayEl.hidden = true;
        deltaReplayEl.innerHTML = "";
      }
    }

    function resetInterruptionState() {
      spState.interruption = {
        triggered: false,
        triggeredAtSec: null,
        recovered: false,
        recoveryDelaySec: null,
        promptText: "",
        triggeredAtMs: null,
      };
      if (recoveryInterval) {
        clearInterval(recoveryInterval);
        recoveryInterval = null;
      }
      if (interruptAlert) interruptAlert.hidden = true;
    }

    function stopAnswerClock() {
      if (clockInterval) {
        clearInterval(clockInterval);
        clockInterval = null;
      }
      if (btnTimerStart) btnTimerStart.textContent = "Start Answer Clock";
    }

    function formatClock(sec) {
      const s = Math.max(0, Math.floor(sec));
      const mm = String(Math.floor(s / 60)).padStart(2, "0");
      const ss = String(s % 60).padStart(2, "0");
      return `${mm}:${ss}`;
    }

    function playInterruptionBuzzer() {
      if (buzzerMute && buzzerMute.checked) return;
      try {
        const AudioCtx = window.AudioContext || window.webkitAudioContext;
        if (!AudioCtx) return;
        const ctx = new AudioCtx();
        if (typeof ctx.resume === "function") {
          ctx.resume().catch(() => {});
        }
        const now = ctx.currentTime;
        const gain = ctx.createGain();
        gain.gain.setValueAtTime(0.14, now);
        gain.gain.exponentialRampToValueAtTime(0.001, now + 0.28);
        gain.connect(ctx.destination);

        const osc1 = ctx.createOscillator();
        osc1.type = "sawtooth";
        osc1.frequency.setValueAtTime(440, now);
        osc1.connect(gain);

        const osc2 = ctx.createOscillator();
        osc2.type = "square";
        osc2.frequency.setValueAtTime(554, now);
        osc2.connect(gain);

        osc1.start(now);
        osc2.start(now);
        osc1.stop(now + 0.29);
        osc2.stop(now + 0.29);

        setTimeout(() => {
          if (ctx.state !== "closed") ctx.close().catch(() => {});
        }, 360);
      } catch {
        // Headless or restricted audio contexts degrade silently
      }
    }

    function triggerInterruption(atSec) {
      const { p } = getActivePersonaAndRound();
      const eff = getEffectiveRound(p, spState.roundIdx);
      const promptText =
        eff.effectiveInterruption ||
        "HOLD ON — I'm reclaiming my time! Answer the core question in one crisp sentence!";
      const elapsedSec = Number((Number.isFinite(atSec) ? atSec : 0).toFixed(1));
      spState.interruption = {
        triggered: true,
        triggeredAtSec: elapsedSec,
        recovered: false,
        recoveryDelaySec: null,
        promptText,
        triggeredAtMs: Date.now(),
      };
      playInterruptionBuzzer();
      if (interruptTextEl) interruptTextEl.textContent = `“${promptText}”`;
      if (interruptAlert) interruptAlert.hidden = false;

      let remaining = 3;
      if (recoveryClockEl) recoveryClockEl.textContent = `Hold ${remaining}s deliberate silence…`;
      if (recoveryInterval) clearInterval(recoveryInterval);
      recoveryInterval = setInterval(() => {
        remaining -= 1;
        if (remaining > 0) {
          if (recoveryClockEl) recoveryClockEl.textContent = `Hold ${remaining}s deliberate silence…`;
        } else {
          clearInterval(recoveryInterval);
          recoveryInterval = null;
          if (recoveryClockEl) recoveryClockEl.textContent = "3s composure window complete — reclaim cleanly";
        }
      }, 1000);
    }

    function startAnswerClock() {
      stopAnswerClock();
      resetInterruptionState();
      clockStartMs = Date.now();
      if (clockBar) clockBar.hidden = false;
      if (clockDisplay) clockDisplay.textContent = "00:00";
      if (clockProgress) clockProgress.style.width = "0%";
      if (btnTimerStart) btnTimerStart.textContent = "Stop Answer Clock";

      const thresholdVal = buzzerSelect ? buzzerSelect.value : "20";
      const thresholdSec = thresholdVal === "off" ? 0 : Number(thresholdVal) || 20;
      const barTargetSec = thresholdSec > 0 ? thresholdSec : 60;

      clockInterval = setInterval(() => {
        const elapsed = (Date.now() - clockStartMs) / 1000;
        if (clockDisplay) clockDisplay.textContent = formatClock(elapsed);
        if (clockProgress) {
          const pct = Math.min(100, (elapsed / barTargetSec) * 100);
          clockProgress.style.width = `${pct.toFixed(1)}%`;
        }
        if (thresholdSec > 0 && elapsed >= thresholdSec && !spState.interruption.triggered) {
          triggerInterruption(elapsed);
        }
      }, 200);
    }

    function updateAcousticBadge() {
      const acoustic = spState.sparringAcoustic || (spState.fuseLabAcoustic ? latestAcoustic : null);
      if (!acousticBadge || !acousticBadgeText) return;
      if (!acoustic) {
        acousticBadge.hidden = true;
        return;
      }
      acousticBadge.hidden = false;
      const label = spState.sparringAcousticLabel || "Acoustic Mirror take";
      acousticBadgeText.textContent = `Fused audio attached (${label}): ${acoustic.durationSec.toFixed(1)}s · opening pause ${acoustic.openingPauseSec.toFixed(2)}s · ${acoustic.deliberatePauseCount} deliberate pauses · ${acoustic.dynamicRangeDb.toFixed(1)} dB`;
    }

    function updateInitialSttStatus() {
      if (!sttStatusEl) return;
      if (SpeechRecCtor) {
        sttStatusEl.textContent = "Voice STT Ready (Web Speech API)";
        sttStatusEl.className = "badge badge-sage sparring-stt-status";
      } else {
        sttStatusEl.textContent = "Text Fallback Active (SpeechRecognition unavailable)";
        sttStatusEl.className = "badge badge-neutral sparring-stt-status";
      }
    }

    function stopSparringVoice() {
      isDictating = false;
      spState.voiceEndMs = Date.now();
      if (recognition) {
        try {
          recognition.stop();
        } catch {
          // Ignore already-stopped recognition
        }
      }
      if (spMediaRecorder && spMediaRecorder.state !== "inactive") {
        try {
          spMediaRecorder.stop();
        } catch {
          // Ignore recorder stop errors
        }
      }
      if (btnVoiceStart) btnVoiceStart.disabled = false;
      if (btnVoiceStop) btnVoiceStop.disabled = true;
      if (interimEl) {
        interimEl.hidden = true;
        interimEl.textContent = "";
      }
      stopAnswerClock();
    }

    function startSparringVoice() {
      if (!SpeechRecCtor) {
        if (sttStatusEl) {
          sttStatusEl.textContent = "Text Fallback Active — Voice STT unavailable in this browser; type below.";
          sttStatusEl.className = "badge badge-provisional sparring-stt-status";
        }
        responseInput?.focus();
        toast("Voice STT unavailable in this browser — Text Fallback active.");
        return;
      }

      try {
        recognition = new SpeechRecCtor();
        recognition.continuous = true;
        recognition.interimResults = true;
        recognition.lang = "en-US";
        isDictating = true;
        spState.voiceStartMs = Date.now();
        spState.voiceEndMs = null;

        if (btnVoiceStart) btnVoiceStart.disabled = true;
        if (btnVoiceStop) btnVoiceStop.disabled = false;
        if (sttStatusEl) {
          sttStatusEl.textContent = "Listening… speak your response";
          sttStatusEl.className = "badge badge-sage sparring-stt-status";
        }

        recognition.onresult = (event) => {
          let finalChunk = "";
          let interimChunk = "";
          for (let i = event.resultIndex; i < event.results.length; i++) {
            const res = event.results[i];
            const transcript = res[0]?.transcript || "";
            if (res.isFinal) finalChunk += transcript;
            else interimChunk += transcript;
          }
          if (finalChunk.trim() && responseInput) {
            const prefix = responseInput.value.trim();
            responseInput.value = prefix ? `${prefix} ${finalChunk.trim()}` : finalChunk.trim();
          }
          if (interimEl) {
            if (interimChunk.trim()) {
              interimEl.hidden = false;
              interimEl.textContent = `Interim: ${interimChunk.trim()}`;
            } else {
              interimEl.hidden = true;
              interimEl.textContent = "";
            }
          }
        };

        recognition.onerror = (event) => {
          isDictating = false;
          if (btnVoiceStart) btnVoiceStart.disabled = false;
          if (btnVoiceStop) btnVoiceStop.disabled = true;
          if (interimEl) {
            interimEl.hidden = true;
            interimEl.textContent = "";
          }
          const reason = event?.error || "unavailable";
          if (sttStatusEl) {
            sttStatusEl.textContent = `Text Fallback Active (${reason}) — type or paste below.`;
            sttStatusEl.className = "badge badge-provisional sparring-stt-status";
          }
          responseInput?.focus();
        };

        recognition.onend = () => {
          isDictating = false;
          if (btnVoiceStart) btnVoiceStart.disabled = false;
          if (btnVoiceStop) btnVoiceStop.disabled = true;
          if (interimEl) {
            interimEl.hidden = true;
            interimEl.textContent = "";
          }
          if (sttStatusEl && sttStatusEl.textContent.startsWith("Listening")) {
            sttStatusEl.textContent = "Voice capture complete — ready to grade.";
          }
        };

        recognition.start();
      } catch {
        isDictating = false;
        if (btnVoiceStart) btnVoiceStart.disabled = false;
        if (btnVoiceStop) btnVoiceStop.disabled = true;
        if (sttStatusEl) {
          sttStatusEl.textContent = "Text Fallback Active — could not start Voice STT; type below.";
          sttStatusEl.className = "badge badge-provisional sparring-stt-status";
        }
        responseInput?.focus();
        return;
      }

      // Start answer clock if buzzer is enabled and clock isn't already running
      if (buzzerSelect && buzzerSelect.value !== "off" && !clockInterval) {
        startAnswerClock();
      }

      // Simultaneously capture local audio via MediaRecorder for Acoustic Mirror fusion
      if (navigator.mediaDevices?.getUserMedia && typeof window.MediaRecorder !== "undefined") {
        navigator.mediaDevices
          .getUserMedia({ audio: true })
          .then((stream) => {
            if (!isDictating) {
              stream.getTracks().forEach((t) => t.stop());
              return;
            }
            spAudioChunks = [];
            spMediaRecorder = new MediaRecorder(stream);
            spMediaRecorder.ondataavailable = (e) => {
              if (e.data && e.data.size > 0) spAudioChunks.push(e.data);
            };
            spMediaRecorder.onstop = async () => {
              stream.getTracks().forEach((t) => t.stop());
              if (!spAudioChunks.length || !window.AcousticMirror?.analyzeBlob) return;
              try {
                const blob = new Blob(spAudioChunks, { type: spMediaRecorder.mimeType || "audio/webm" });
                const analysis = await window.AcousticMirror.analyzeBlob(blob);
                spState.sparringAcoustic = analysis;
                spState.sparringAcousticLabel = "Live Sparring Voice Take";
                spState.fuseLabAcoustic = false;
                updateAcousticBadge();
              } catch {
                // Local audio decode failure degrades cleanly to text-only grading
              }
            };
            spMediaRecorder.start();
          })
          .catch(() => {
            // Mic permission denied or absent — STT/Text Fallback continues cleanly
          });
      }
    }

    function renderPersonaBar() {
      if (!personaBar) return;
      const all = getAllPersonas();
      personaBar.innerHTML = Object.entries(all)
        .map(([id, p]) => {
          const isCurrent = id === spState.personaId;
          const prefix = p.isCustom ? "★ " : "";
          return `<button class="btn btn-sm ${isCurrent ? "btn-dark" : ""}" data-persona="${esc(id)}" type="button">${prefix}${esc(p.label)}</button>`;
        })
        .join("");
      personaBar.querySelectorAll("[data-persona]").forEach((btn) =>
        btn.addEventListener("click", () => {
          spState.personaId = btn.dataset.persona;
          resetGauntletState();
          renderSparringPrompt();
        })
      );
    }

    function deleteCustomScenario(id) {
      store.customSparringScenarios = (store.customSparringScenarios || []).filter((cs) => cs.id !== id);
      if (spState.personaId === id) {
        spState.personaId = "congress_chair";
        resetGauntletState();
      }
      saveStore();
      renderPersonaBar();
      renderSavedCustomScenarios();
      renderSparringPrompt();
      toast("Deleted custom sparring scenario.");
    }

    function renderSavedCustomScenarios() {
      if (!csSavedList) return;
      const saved = store.customSparringScenarios || [];
      if (!saved.length) {
        csSavedList.innerHTML = "";
        return;
      }
      csSavedList.innerHTML = `
        <div class="sparring-cs-header">Saved Custom Scenarios (${saved.length})</div>
        ${saved
          .map(
            (cs) => `
            <div class="sparring-cs-row">
              <div>
                <strong>${esc(cs.label)}</strong>
                <span style="font-size:0.8rem; color:var(--ink-muted)"> · ${esc(cs.engine)} · ${cs.rounds.length} round${cs.rounds.length === 1 ? "" : "s"}</span>
              </div>
              <div class="btn-row" style="margin:0">
                <button class="btn btn-sm" data-launch-cs="${esc(cs.id)}" type="button">Launch</button>
                <button class="btn btn-sm" data-delete-cs="${esc(cs.id)}" type="button">Delete</button>
              </div>
            </div>`
          )
          .join("")}
      `;
      csSavedList.querySelectorAll("[data-launch-cs]").forEach((btn) =>
        btn.addEventListener("click", () => {
          spState.personaId = btn.dataset.launchCs;
          resetGauntletState();
          renderSparringPrompt();
        })
      );
      csSavedList.querySelectorAll("[data-delete-cs]").forEach((btn) =>
        btn.addEventListener("click", () => deleteCustomScenario(btn.dataset.deleteCs))
      );
    }

    function renderSparringDeltaReplay() {
      if (!deltaReplayEl) return;
      const { p } = getActivePersonaAndRound();
      const lastIdx = p.rounds.length - 1;
      const r1 = spState.roundHistory[0];
      const rLast = lastIdx >= 1 ? spState.roundHistory[lastIdx] : null;
      if (!r1 || !rLast) {
        deltaReplayEl.hidden = true;
        deltaReplayEl.innerHTML = "";
        return;
      }

      const lastRoundNum = lastIdx + 1;
      const gateDelta = rLast.passed - r1.passed;
      const wcDelta = rLast.wc - r1.wc;
      const fillerDelta = rLast.fillers - r1.fillers;
      const fmtSigned = (n) => (n > 0 ? `+${n}` : `${n}`);

      const r1Map = new Map((r1.checks || []).map((c) => [c.id, c]));
      const gatePillsHtml = (rLast.checks || [])
        .map((c) => {
          const prev = r1Map.get(c.id);
          const before = prev?.pass ? "PASS" : "FAIL";
          const after = c.pass ? "PASS" : "FAIL";
          const cls = c.pass ? "badge-sage" : "badge-warn";
          return `<span class="badge ${cls}">${esc(c.label)}: ${before} → ${after}</span>`;
        })
        .join("");

      const hasAcoustic = Boolean(r1.acoustic || rLast.acoustic);
      const r1Wpm = r1.cadence?.estimatedWpm;
      const rLastWpm = rLast.cadence?.estimatedWpm;
      const r1Pause = r1.acoustic?.openingPauseSec;
      const rLastPause = rLast.acoustic?.openingPauseSec;
      const acousticTileHtml = hasAcoustic
        ? `
          <div class="delta-stat-tile">
            <div class="delta-stat-val">${r1Wpm != null ? `${r1Wpm}` : "—"} → ${rLastWpm != null ? `${rLastWpm}` : "—"} WPM</div>
            <div class="delta-stat-lbl">Opening pause: ${r1Pause != null ? `${r1Pause.toFixed(2)}s` : "—"} → ${rLastPause != null ? `${rLastPause.toFixed(2)}s` : "—"}</div>
          </div>`
        : "";

      deltaReplayEl.hidden = false;
      deltaReplayEl.innerHTML = `
        <div class="delta-replay-card">
          <div style="display:flex; justify-content:space-between; align-items:center; gap:8px; flex-wrap:wrap">
            <div>
              <p class="eyebrow" style="margin:0 0 2px">Gauntlet Delta Replay</p>
              <h4 style="margin:0">Round 1 vs. Round ${lastRoundNum} Delta Replay (${esc(p.label)})</h4>
            </div>
            <span class="badge ${gateDelta > 0 || rLast.passed === rLast.total ? "badge-sage" : "badge-provisional"}">
              R1 ${r1.passed}/${r1.total} → R${lastRoundNum} ${rLast.passed}/${rLast.total} (${fmtSigned(gateDelta)})
            </span>
          </div>

          <div class="delta-stats-grid">
            <div class="delta-stat-tile">
              <div class="delta-stat-val">R1 ${r1.passed}/${r1.total} → R${lastRoundNum} ${rLast.passed}/${rLast.total}</div>
              <div class="delta-stat-lbl">Gate Score Delta (${fmtSigned(gateDelta)})</div>
            </div>
            <div class="delta-stat-tile">
              <div class="delta-stat-val">${r1.wc}w → ${rLast.wc}w (${fmtSigned(wcDelta)}w)</div>
              <div class="delta-stat-lbl">Word Count Delta (target 15–65w)</div>
            </div>
            <div class="delta-stat-tile">
              <div class="delta-stat-val">${r1.fillers} → ${rLast.fillers} (${fmtSigned(fillerDelta)})</div>
              <div class="delta-stat-lbl">Hedge &amp; Filler Delta</div>
            </div>
            ${acousticTileHtml}
          </div>

          <div class="delta-gate-row">${gatePillsHtml}</div>

          <div class="delta-snippets-grid">
            <div class="delta-snippet">
              <div style="font-size:0.76rem; font-weight:700; text-transform:uppercase; color:var(--ink-muted); margin-bottom:4px">Round 1 Verbatim (${r1.passed}/${r1.total} · ${r1.wc}w · ${r1.fillers} hedges)</div>
              “${esc(r1.responseText)}”
            </div>
            <div class="delta-snippet">
              <div style="font-size:0.76rem; font-weight:700; text-transform:uppercase; color:var(--ink-muted); margin-bottom:4px">Round ${lastRoundNum} Verbatim (${rLast.passed}/${rLast.total} · ${rLast.wc}w · ${rLast.fillers} hedges)</div>
              “${esc(rLast.responseText)}”
            </div>
          </div>

          <div style="display:flex; justify-content:space-between; align-items:center; gap:10px; flex-wrap:wrap; margin-top:8px">
            <div class="btn-row" style="margin-top:0">
              <button class="btn btn-sm btn-primary" id="btn-sparring-restart" type="button">Restart ${p.rounds.length}-Round Gauntlet</button>
              <button class="btn btn-sm" id="btn-sparring-export-md" type="button">Download Replay .md</button>
              <button class="btn btn-sm" id="btn-sparring-copy-md" type="button">Copy Markdown</button>
              <button class="btn btn-sm" id="btn-sparring-print" type="button">Print / PDF</button>
            </div>
            <span style="font-size:0.78rem; color:var(--ink-muted)">
              <strong>Provisional epistemic boundary:</strong> Local deterministic self-practice delta only; 0/18 communication jobs promoted until real human pilot gates close.
            </span>
          </div>
        </div>
      `;

      const replayPayload = {
        persona: p,
        r1,
        rLast,
        lastRoundNum,
        gateDelta,
        wcDelta,
        fillerDelta,
      };

      document.getElementById("btn-sparring-export-md")?.addEventListener("click", () => {
        const exp = window.StudioExportEngine;
        if (!exp) return;
        const md = exp.formatSparringReplayMarkdown(replayPayload);
        exp.downloadMarkdown(`sparring-replay-${p.id || "gauntlet"}.md`, md);
        toast("Downloaded Sparring Replay Markdown (.md).");
      });
      document.getElementById("btn-sparring-copy-md")?.addEventListener("click", async () => {
        const exp = window.StudioExportEngine;
        if (!exp) return;
        const ok = await exp.copyMarkdown(exp.formatSparringReplayMarkdown(replayPayload));
        toast(ok ? "Copied Sparring Replay Markdown." : "Clipboard unavailable.");
      });
      document.getElementById("btn-sparring-print")?.addEventListener("click", () => {
        const exp = window.StudioExportEngine;
        if (!exp) return;
        exp.printReport(exp.formatSparringReplayPrintHtml(replayPayload));
      });

      document.getElementById("btn-sparring-restart")?.addEventListener("click", () => {
        resetGauntletState();
        renderSparringPrompt();
        toast(`Restarted ${p.rounds.length}-round gauntlet at Round 1.`);
      });
    }

    function renderSparringPrompt() {
      const { p, r } = getActivePersonaAndRound();
      const eff = getEffectiveRound(p, spState.roundIdx);
      document.getElementById("sparring-round-badge").textContent = `Round ${spState.roundIdx + 1} of ${p.rounds.length}`;
      panel.querySelectorAll("[data-persona]").forEach((btn) => {
        btn.classList.toggle("btn-dark", btn.dataset.persona === spState.personaId);
      });
      if (btnCsDelete) {
        btnCsDelete.hidden = !p.isCustom;
      }

      const adaptiveBannerHtml = eff.escalation
        ? `
          <div id="sparring-adaptive-banner" class="nonfit-box" style="margin:10px 0 8px">
            <div style="display:flex; justify-content:space-between; align-items:center; gap:8px; flex-wrap:wrap; margin-bottom:4px">
              <strong>${esc(eff.escalation.badge)}</strong>
              <span class="badge ${eff.gateId === "all_passed" ? "badge-sage" : "badge-warn"}">
                ${eff.gateId === "all_passed" ? "All-4 Mastery Stress-Test" : `Escalating Round ${eff.sourceRound} Gate: ${esc(eff.gateLabel)}`}
              </span>
            </div>
            <p style="margin:0; font-size:0.83rem">${esc(eff.escalation.reason)}</p>
          </div>`
        : "";

      document.getElementById("sparring-prompt-box").innerHTML = `
        <div style="display:flex; justify-content:space-between; gap:8px; flex-wrap:wrap; margin-bottom:6px">
          <span class="step-label" style="margin:0">${esc(p.label)} · ${esc(r.trap)}</span>
          <span class="badge badge-neutral">${esc(p.engine)}</span>
        </div>
        ${adaptiveBannerHtml}
        <p class="prompt-text" style="margin:0 0 8px">“${esc(eff.effectivePrompt)}”</p>
        <p style="margin:0; font-size:0.83rem; color:var(--sage)"><strong>Target Playbook Move:</strong> ${esc(eff.effectiveTargetPlay)}</p>
      `;
      document.getElementById("sparring-feedback").hidden = true;
      document.getElementById("sparring-model-box").hidden = true;
      renderSparringDeltaReplay();
      updateAcousticBadge();
    }

    function evaluateResponse() {
      const text = (responseInput?.value || "").trim();
      const fb = document.getElementById("sparring-feedback");
      if (!text) {
        toast("Draft or transcribe your response first before grading.");
        return;
      }
      const { p } = getActivePersonaAndRound();
      const eff = getEffectiveRound(p, spState.roundIdx);
      const words = text.split(/\s+/).filter(Boolean);
      const wc = words.length;
      const lower = text.toLowerCase();

      const fillers = (lower.match(/\b(?:um|uh|basically|sort of|kind of|honestly|to be honest|like,)\b/g) || []).length;
      const keywords = eff.effectiveKeywords;
      const hasTrapDefense = keywords.some((kw) => lower.includes(kw.toLowerCase()));
      const hasSpecificAnchor = /\b(?:\d+|march|april|q[1-4]|page|section|log|metric|audit|record|week|day|percent|%|\$)\b/i.test(text);
      const goodCompression = wc >= 15 && wc <= 65;

      const checks = [
        {
          id: "premise_trap",
          label: "Premise-Trap / Frame Control",
          pass: hasTrapDefense,
          detail: hasTrapDefense
            ? "Detected explicit structural pivot, separation, or frame-control language."
            : `No clear trap-breaking pivot detected. Try explicitly naming the split or frame (${eff.effectiveTargetPlay}).`,
        },
        {
          id: "bluf_compression",
          label: "BLUF Compression Discipline",
          pass: goodCompression,
          detail: goodCompression
            ? `Crisp ${wc}-word response (target 15–65 words so it cannot be clipped or interrupted).`
            : wc < 15
            ? `Too brief (${wc} words)—add one concrete anchor so you don't sound evasive.`
            : `Too long (${wc} words)—trim to <= 65 words (aim 20–55) so an adversarial chair can't cut you off mid-thought.`,
        },
        {
          id: "hedge_discipline",
          label: "Hedge & Filler Discipline",
          pass: fillers === 0,
          detail:
            fillers === 0
              ? "Zero weak verbal hedges ('basically', 'sort of', 'honestly') detected."
              : `Found ${fillers} soft hedge(s)—cut them so your opening sentence sounds declarative.`,
        },
        {
          id: "evidence_anchor",
          label: "Concrete Evidence / Record Anchor",
          pass: hasSpecificAnchor,
          detail: hasSpecificAnchor
            ? "Anchored to a specific number, date, document, or verifiable commitment."
            : "Add one verifiable anchor (date, metric, log, or concrete milestone) to close the follow-up escape valve.",
        },
      ];

      const passed = checks.filter((c) => c.pass).length;
      const failedGateIds = checks.filter((c) => !c.pass).map((c) => c.id);
      const acoustic = spState.sparringAcoustic || (spState.fuseLabAcoustic ? latestAcoustic : null);
      const cadence = acoustic && window.AcousticMirror?.computeFusedCadence
        ? window.AcousticMirror.computeFusedCadence(acoustic, wc)
        : null;

      spState.lastGrade = {
        persona: p.label,
        round: spState.roundIdx + 1,
        passed,
        total: checks.length,
        wc,
        cadence,
      };

      spState.roundHistory[spState.roundIdx] = {
        round: spState.roundIdx + 1,
        passed,
        total: checks.length,
        checks: checks.map((c) => ({ id: c.id, label: c.label, pass: c.pass, detail: c.detail })),
        failedGateIds,
        wc,
        fillers,
        responseText: text,
        cadence,
        acoustic: acoustic
          ? {
              openingPauseSec: acoustic.openingPauseSec,
              deliberatePauseCount: acoustic.deliberatePauseCount,
              dynamicRangeDb: acoustic.dynamicRangeDb,
              speechRatioPct: acoustic.speechRatioPct,
            }
          : null,
        interruption: { ...spState.interruption },
      };

      const interruptionBadgeHtml = spState.interruption.triggered
        ? `<div style="margin-top:8px; font-size:0.84rem">
            <span class="badge ${spState.interruption.recovered ? "badge-sage" : "badge-provisional"}" style="margin-right:6px">
              ${spState.interruption.recovered ? "INTERRUPTION RECOVERED" : "INTERRUPTION TRIGGERED"}
            </span>
            Triggered at ${spState.interruption.triggeredAtSec}s${
              spState.interruption.recovered && spState.interruption.recoveryDelaySec != null
                ? ` · recovered after ${spState.interruption.recoveryDelaySec}s composure pause`
                : " · click 'Recovered' after holding 3s silence to log recovery"
            }
          </div>`
        : "";

      const sparringBands = window.AcousticMirror?.getArenaTargetBands
        ? window.AcousticMirror.getArenaTargetBands(DATA)
        : [];
      const personaArenaId =
        spState.personaId === "scotus_counsel"
          ? "courtroom_cross_exam"
          : getSelectedArenaBand()?.arena_id || "executive_qa";
      const matchedBand =
        sparringBands.find((b) => b.arena_id === personaArenaId) || sparringBands[0] || null;
      const arenaEval =
        acoustic && matchedBand && window.AcousticMirror?.evaluateAgainstArenaBand
          ? window.AcousticMirror.evaluateAgainstArenaBand(acoustic, wc, matchedBand)
          : null;

      const acousticFusionHtml = acoustic
        ? `
          <div class="sparring-acoustic-fusion" id="sparring-acoustic-fusion">
            <div style="display:flex; justify-content:space-between; align-items:center; gap:8px; flex-wrap:wrap; margin-bottom:8px">
              <strong>Fused Acoustic Mirror + Delivery Readout</strong>
              <span class="badge badge-neutral">${esc(cadence ? cadence.paceBand : "Acoustic attached")}</span>
            </div>
            <div class="acoustic-metrics" style="margin-top:0">
              <div class="acoustic-metric">
                <div class="acoustic-metric-val">${acoustic.openingPauseSec.toFixed(2)}s</div>
                <div class="acoustic-metric-lbl">Opening pause (${acoustic.openingPauseSec >= 0.8 ? "Composed" : "Rushed"})</div>
              </div>
              <div class="acoustic-metric">
                <div class="acoustic-metric-val">${acoustic.deliberatePauseCount}</div>
                <div class="acoustic-metric-lbl">Deliberate pauses (&ge;0.6s)</div>
              </div>
              <div class="acoustic-metric">
                <div class="acoustic-metric-val">${cadence ? cadence.estimatedWpm : 0} WPM</div>
                <div class="acoustic-metric-lbl">Estimated pace (${esc(cadence ? cadence.paceBand : "—")})</div>
              </div>
              <div class="acoustic-metric">
                <div class="acoustic-metric-val">${acoustic.dynamicRangeDb.toFixed(1)} dB</div>
                <div class="acoustic-metric-lbl">Dynamic range (${acoustic.dynamicRangeDb >= 6 ? "Varied" : "Narrow"})</div>
              </div>
              <div class="acoustic-metric">
                <div class="acoustic-metric-val">${acoustic.speechRatioPct}%</div>
                <div class="acoustic-metric-lbl">Speech ratio</div>
              </div>
            </div>
            ${
              arenaEval
                ? `<div style="margin-top:8px; font-size:0.82rem; color:var(--ink-soft)">
                    <strong>Arena IQR (${esc(arenaEval.arena_label)}, provisional):</strong>
                    WPM target ${arenaEval.wpm.iqr_p25 ?? "—"}–${arenaEval.wpm.iqr_p75 ?? "—"} (${esc(arenaEval.wpm.status)})
                    · Pause rate ${
                      arenaEval.pause_rate.iqr_p25 != null
                        ? `${arenaEval.pause_rate.iqr_p25}–${arenaEval.pause_rate.iqr_p75}/min (${esc(arenaEval.pause_rate.status)})`
                        : "Not measured (contiguous Oyez turns)"
                    }
                  </div>`
                : ""
            }
            ${interruptionBadgeHtml}
            <p style="margin:8px 0 0; font-size:0.78rem; color:var(--ink-muted)">
              <strong>Epistemic boundary:</strong> Acoustic metrics measure timing, silence, and amplitude spread only — not charisma, confidence, or persuasion proof.
            </p>
          </div>`
        : interruptionBadgeHtml;

      fb.hidden = false;
      fb.innerHTML = `
        <div style="padding:14px; border:1px solid var(--border); border-radius:10px; background:var(--surface-soft)">
          <div style="display:flex; justify-content:space-between; align-items:center; gap:8px; margin-bottom:10px; flex-wrap:wrap">
            <strong>5-Engine Diagnostic Scorecard: ${passed} / ${checks.length} Gates Passed</strong>
            <span class="badge ${passed >= 3 ? "badge-sage" : "badge-provisional"}">${passed >= 3 ? "Strong Command" : "Tighten & Retry Beat"}</span>
          </div>
          ${checks
            .map(
              (c) => `
              <div style="margin-bottom:6px; font-size:0.86rem">
                <span class="badge ${c.pass ? "badge-sage" : "badge-warn"}" style="margin-right:6px">${c.pass ? "PASS" : "FIX"}</span>
                <strong>${esc(c.label)}:</strong> ${esc(c.detail)}
              </div>`
            )
            .join("")}
          ${acousticFusionHtml}
        </div>
      `;

      renderSparringDeltaReplay();
    }

    // Wire C1 controls
    btnVoiceStart?.addEventListener("click", startSparringVoice);
    btnVoiceStop?.addEventListener("click", stopSparringVoice);
    btnAttachAcoustic?.addEventListener("click", async () => {
      if (latestAcoustic) {
        spState.sparringAcoustic = latestAcoustic;
        spState.sparringAcousticLabel = "Latest Acoustic Mirror Take";
        spState.fuseLabAcoustic = true;
        updateAcousticBadge();
        toast("Fused latest Acoustic Mirror take into Sparring Grader.");
        return;
      }
      if (window.AcousticMirror?.createSampleWavBlob && window.AcousticMirror?.analyzeBlob) {
        try {
          const blob = window.AcousticMirror.createSampleWavBlob("after");
          const analysis = await window.AcousticMirror.analyzeBlob(blob);
          spState.sparringAcoustic = analysis;
          spState.sparringAcousticLabel = "Sample Take (Paused & Varied)";
          spState.fuseLabAcoustic = false;
          updateAcousticBadge();
          toast("Attached sample Acoustic Mirror take for fused grading.");
        } catch {
          toast("Unable to analyze sample acoustic clip in this browser.");
        }
      }
    });
    btnClearAcoustic?.addEventListener("click", () => {
      spState.sparringAcoustic = null;
      spState.sparringAcousticLabel = "";
      spState.fuseLabAcoustic = false;
      updateAcousticBadge();
      toast("Cleared fused acoustic take.");
    });

    // Wire C2 controls
    btnTimerStart?.addEventListener("click", () => {
      if (clockInterval) stopAnswerClock();
      else startAnswerClock();
    });
    btnTriggerInterrupt?.addEventListener("click", () => {
      const elapsed = clockInterval ? (Date.now() - clockStartMs) / 1000 : 0;
      triggerInterruption(elapsed);
    });
    btnRecovered?.addEventListener("click", () => {
      const delay = spState.interruption.triggeredAtMs
        ? Number(((Date.now() - spState.interruption.triggeredAtMs) / 1000).toFixed(1))
        : 0;
      spState.interruption.recovered = true;
      spState.interruption.recoveryDelaySec = delay;
      if (recoveryInterval) {
        clearInterval(recoveryInterval);
        recoveryInterval = null;
      }
      if (interruptAlert) interruptAlert.hidden = true;
      responseInput?.focus();
      toast(`Interruption recovery logged (${delay}s composure pause).`);
    });

    // Wire existing + standardized C3 controls
    document.getElementById("btn-sparring-grade").addEventListener("click", evaluateResponse);
    document.getElementById("btn-sparring-model").addEventListener("click", () => {
      const { p, r } = getActivePersonaAndRound();
      const box = document.getElementById("sparring-model-box");
      box.hidden = false;
      box.innerHTML = `
        <div class="quote-box" style="margin:0">
          <div class="quote-meta" style="margin-bottom:4px"><strong>Model Master Response (${esc(p.label)} · Round ${spState.roundIdx + 1})</strong></div>
          <p class="quote-text" style="font-size:0.94rem">“${esc(r.model_response)}”</p>
        </div>
      `;
    });
    document.getElementById("btn-sparring-next").addEventListener("click", () => {
      const { p } = getActivePersonaAndRound();
      const nextIdx = spState.roundIdx + 1;
      if (nextIdx >= p.rounds.length) {
        resetGauntletState();
        renderSparringPrompt();
        return;
      }

      const priorSnap = spState.roundHistory[spState.roundIdx] || spState.roundHistory[0];
      if (priorSnap) {
        const failed = priorSnap.failedGateIds || [];
        if (failed.length > 0) {
          const targetId = GATE_PRIORITY.find((g) => failed.includes(g)) || failed[0];
          spState.adaptiveTargetGate = { gateId: targetId, sourceRound: priorSnap.round };
        } else {
          spState.adaptiveTargetGate = { gateId: "all_passed", sourceRound: priorSnap.round };
        }
      } else {
        spState.adaptiveTargetGate = null;
      }

      spState.roundIdx = nextIdx;
      if (responseInput) responseInput.value = "";
      stopAnswerClock();
      resetInterruptionState();
      renderSparringPrompt();
    });
    document.getElementById("btn-sparring-log").addEventListener("click", () => {
      const { p, r } = getActivePersonaAndRound();
      const text = (responseInput?.value || "").trim();
      const words = text.split(/\s+/).filter(Boolean);
      const acoustic = spState.sparringAcoustic || (spState.fuseLabAcoustic ? latestAcoustic : null);
      const cadence = acoustic && window.AcousticMirror?.computeFusedCadence
        ? window.AcousticMirror.computeFusedCadence(acoustic, words.length)
        : null;
      const scoreText = spState.lastGrade
        ? `${spState.lastGrade.passed}/${spState.lastGrade.total} gates passed (${spState.lastGrade.wc}w)${
            cadence ? ` · ${cadence.estimatedWpm} WPM (${cadence.paceBand})` : ""
          }`
        : "completed sparring round";

      store.practiceRecords.unshift({
        schema_version: "1.0",
        record_type: "practice_record",
        record_id: `spar-${Date.now()}`,
        recorded_at: new Date().toISOString(),
        approach_number: 12,
        approach_title: `Sparring: ${p.label} (R${spState.roundIdx + 1})`,
        canonical_job: "answer_or_response",
        modality: "adversarial_sparring",
        what_worked: scoreText,
        what_broke_down: text ? text.slice(0, 140) : "Spoken sparring rep",
        next_revision: r.target_play,
        consent_scope: "local_only_not_research_evidence",
        claim_boundary:
          "Local self-logged adversarial sparring observation; does not validate or promote any speaking move.",
        acoustic_observation: acoustic
          ? {
              duration_sec: acoustic.durationSec,
              opening_pause_sec: acoustic.openingPauseSec,
              deliberate_pause_count: acoustic.deliberatePauseCount,
              speech_ratio_pct: acoustic.speechRatioPct,
              dynamic_range_db: acoustic.dynamicRangeDb,
              estimated_wpm: cadence ? cadence.estimatedWpm : null,
              pace_band: cadence ? cadence.paceBand : null,
            }
          : null,
        interruption_recovery: spState.interruption.triggered
          ? {
              triggered: true,
              triggered_at_sec: spState.interruption.triggeredAtSec,
              recovered: spState.interruption.recovered,
              recovery_delay_sec: spState.interruption.recoveryDelaySec,
            }
          : null,
        status: "provisional_self_logged",
      });
      saveStore();
      renderLedger();
      toast(`Logged ${p.label} Round ${spState.roundIdx + 1} to Progress Ledger.`);
    });

    // Wire C4 Custom Scenario Builder
    btnCsDelete?.addEventListener("click", () => {
      const { p } = getActivePersonaAndRound();
      if (p.isCustom) deleteCustomScenario(spState.personaId);
    });

    customForm?.addEventListener("submit", (e) => {
      e.preventDefault();
      const label = (document.getElementById("cs-label")?.value || "").trim();
      const engine = (document.getElementById("cs-engine")?.value || "Engine 3 · Adversarial Pressure & Defense").trim();
      const trap = (document.getElementById("cs-opening-trap")?.value || "Custom Trap").trim();
      const openingPrompt = (document.getElementById("cs-opening-prompt")?.value || "").trim();
      const followupPrompt = (document.getElementById("cs-followup-prompt")?.value || "").trim();
      const interruptPrompt = (document.getElementById("cs-interruption-prompt")?.value || "").trim();
      const targetPlay = (document.getElementById("cs-target-play")?.value || "BLUF + Premise Control + Concrete Anchor").trim();
      const rawKeywords = (document.getElementById("cs-keywords")?.value || "").trim();

      if (!label || !openingPrompt) {
        toast("Enter a scenario name and opening attack first.");
        return;
      }

      const keywords = rawKeywords
        .split(",")
        .map((k) => k.trim().toLowerCase())
        .filter(Boolean);
      const finalKeywords = keywords.length ? keywords : ["separate", "first", "second", "record", "metric", "fact"];

      const rounds = [
        {
          trap,
          prompt: openingPrompt,
          interruption_prompt:
            interruptPrompt || "HOLD ON — Answer the core question directly in one crisp sentence!",
          target_play: targetPlay,
          model_response: `Custom scenario (${label}): Lead with a 1-sentence BLUF, deploy ${targetPlay}, and close on one verifiable number or milestone.`,
          trap_keywords: finalKeywords,
        },
      ];

      if (followupPrompt) {
        rounds.push({
          trap: `${trap} · Escalation`,
          prompt: followupPrompt,
          interruption_prompt:
            interruptPrompt || "Time is running out — anchor your answer to a verifiable metric right now!",
          target_play: `${targetPlay} (hold composure under follow-up press)`,
          model_response: `Custom escalation (${label}): Re-anchor calmly without repeating the attacker's frame, then cite your concrete proof point.`,
          trap_keywords: finalKeywords,
        });
      }

      const newScenario = {
        id: `custom_${Date.now()}`,
        isCustom: true,
        label,
        engine,
        rounds,
      };

      store.customSparringScenarios.push(newScenario);
      saveStore();
      spState.personaId = newScenario.id;
      resetGauntletState();
      renderPersonaBar();
      renderSavedCustomScenarios();
      renderSparringPrompt();
      customForm.reset();
      if (customDetails) customDetails.open = false;
      toast(`Saved & launched custom scenario "${label}".`);
    });

    launchSparringPersona = (personaId, scrollToArena = false) => {
      const all = getAllPersonas();
      if (all[personaId]) {
        spState.personaId = personaId;
      }
      resetGauntletState();
      renderPersonaBar();
      renderSparringPrompt();
      if (scrollToArena) {
        panel.scrollIntoView({ behavior: "smooth", block: "start" });
      }
      toast(`Loaded ${getAllPersonas()[spState.personaId]?.label || "Sparring Persona"} at Round 1.`);
    };

    refreshSparringUI = () => {
      renderPersonaBar();
      renderSavedCustomScenarios();
      renderSparringPrompt();
    };

    updateInitialSttStatus();
    renderPersonaBar();
    renderSavedCustomScenarios();
    renderSparringPrompt();
  }

  // =========================================================================
  // TRACK 1: PERSONAL SPEECH DIAGNOSTIC WORKBENCH (100% CLIENT-SIDE)
  // =========================================================================
  function initSpeechDiagnosticWorkbench() {
    const engine = window.SpeechDiagnosticEngine;
    const panel = document.getElementById("speech-diagnostic-panel");
    if (!panel || !engine) return;

    const arenaSel = document.getElementById("diag-arena-select");
    const inputEl = document.getElementById("diag-transcript-input");
    const runBtn = document.getElementById("btn-run-speech-diagnostic");
    const sampleQaBtn = document.getElementById("btn-diag-sample-qa");
    const sampleKeynoteBtn = document.getElementById("btn-diag-sample-keynote");
    const clearBtn = document.getElementById("btn-diag-clear");

    const resultsEl = document.getElementById("speech-diagnostic-results");
    const bannerEl = document.getElementById("diag-epistemic-banner");
    const benchGridEl = document.getElementById("diag-benchmark-grid");
    const archEl = document.getElementById("diag-archetype-match");
    const pbEl = document.getElementById("diag-playbook-recs");
    const weakEl = document.getElementById("diag-weakest-section");

    let lastResult = null;

    sampleQaBtn?.addEventListener("click", () => {
      const sample = engine.SAMPLE_SPEECHES?.executive_qa;
      if (!sample) return;
      if (inputEl) inputEl.value = sample.text;
      if (arenaSel) arenaSel.value = sample.arena_id || "executive_qa";
      toast("Loaded sample: Rushed Executive Q&A.");
    });

    sampleKeynoteBtn?.addEventListener("click", () => {
      const sample = engine.SAMPLE_SPEECHES?.motivational_keynote;
      if (!sample) return;
      if (inputEl) inputEl.value = sample.text;
      if (arenaSel) arenaSel.value = sample.arena_id || "motivational_keynote";
      toast("Loaded sample: Rambling Keynote Draft.");
    });

    clearBtn?.addEventListener("click", () => {
      if (inputEl) inputEl.value = "";
      if (resultsEl) resultsEl.hidden = true;
      lastResult = null;
    });

    function renderDiagnosticResult(res) {
      if (!resultsEl) return;
      resultsEl.hidden = false;
      if (!res.ok) {
        if (bannerEl) {
          bannerEl.innerHTML = `
            <strong>Input needed:</strong> ${esc(res.error)}
            <div style="margin-top:4px; font-size:0.82rem; color:var(--ink-muted)">
              <span class="badge badge-provisional">Provisional · 0/18 Promoted</span> ${esc(res.claim_boundary)}
            </div>`;
        }
        if (benchGridEl) benchGridEl.innerHTML = "";
        if (archEl) archEl.innerHTML = "";
        if (pbEl) pbEl.innerHTML = "";
        if (weakEl) weakEl.innerHTML = "";
        toast(res.error);
        return;
      }

      lastResult = res;

      if (bannerEl) {
        bannerEl.innerHTML = `
          <div style="display:flex; gap:8px; align-items:center; flex-wrap:wrap; margin-bottom:6px">
            <span class="badge badge-provisional">Provisional · ${res.promoted_jobs}/${res.total_jobs} Promoted</span>
            <span class="badge badge-sage">${esc(res.arena.label)}</span>
            <span class="badge badge-neutral">${res.metrics.word_count} words · ${res.metrics.sentence_count} sentences · BLUF Opening ${res.metrics.bluf_opening_score}/100</span>
          </div>
          <p style="margin:0; font-size:0.84rem; color:var(--ink-soft)">${esc(res.claim_boundary)}</p>
        `;
      }

      if (benchGridEl) {
        benchGridEl.innerHTML = (res.benchmarks || [])
          .map((b) => {
            const statusLabel = b.status === "strong" ? "On Target" : b.status === "watch" ? "Watch" : "Gap";
            const badgeCls = b.status === "strong" ? "badge-sage" : b.status === "watch" ? "badge-provisional" : "badge-neutral";
            return `
              <div class="diag-metric-tile is-${esc(b.status)}" data-diag-metric="${esc(b.metric)}">
                <div style="display:flex; justify-content:space-between; align-items:center; gap:6px">
                  <span style="font-size:0.8rem; font-weight:600; color:var(--ink-soft)">${esc(b.label)}</span>
                  <span class="badge ${badgeCls}">${esc(statusLabel)}</span>
                </div>
                <div class="diag-metric-val">${esc(b.userValue)} <span style="font-size:0.78rem; font-weight:500; color:var(--ink-muted)">${esc(b.unit)}</span></div>
                <div style="font-size:0.78rem; color:var(--ink-muted)">585-transcript median: <strong>${esc(b.benchmarkValue)}</strong> (${esc(b.deltaText)})</div>
              </div>`;
          })
          .join("");
      }

      if (archEl && res.topArchetype) {
        const top = res.topArchetype;
        const runner = res.runnerUpArchetype;
        archEl.innerHTML = `
          <div class="plan-item" style="padding:14px 16px">
            <div style="display:flex; gap:8px; align-items:center; flex-wrap:wrap; margin-bottom:6px">
              <span class="eyebrow" style="margin:0">Closest Master Speaker Archetype</span>
              <span class="badge badge-provisional">Provisional</span>
              <span class="badge badge-sage">${top.matchScore}% structural match</span>
              <span class="badge badge-neutral">${esc(top.arena_label || top.arena_fit)}</span>
            </div>
            <h4 style="margin:0 0 4px">${esc(top.name)}</h4>
            <p style="margin:0 0 6px; font-size:0.88rem; color:var(--ink-soft)">${esc(top.matchReason)} ${esc(top.core_mechanism || "")}</p>
            ${runner ? `<p style="margin:0 0 8px; font-size:0.82rem; color:var(--ink-muted)"><strong>Runner-up:</strong> ${esc(runner.name)} (${runner.matchScore}% match)</p>` : ""}
            <div class="btn-row" style="margin-top:8px">
              <button class="btn btn-sm btn-primary" data-diag-inspect-archetype="${esc(top.id)}" type="button">Inspect Archetype</button>
              <button class="btn btn-sm" data-diag-spar-persona="${esc(top.persona_id || "board_cfo")}" type="button">Spar This Arena</button>
            </div>
          </div>`;

        archEl.querySelector("[data-diag-inspect-archetype]")?.addEventListener("click", (ev) => {
          const aid = ev.currentTarget.dataset.diagInspectArchetype;
          switchView("library");
          libState.subtab = "archetypes";
          renderLibraryControls();
          openArchetypeDrawer(aid);
        });
        archEl.querySelector("[data-diag-spar-persona]")?.addEventListener("click", (ev) => {
          const pid = ev.currentTarget.dataset.diagSparPersona;
          switchView("practice");
          if (typeof launchSparringPersona === "function") {
            launchSparringPersona(pid, true);
          }
        });
      }

      if (pbEl) {
        const recs = res.topPlaybooks || [];
        pbEl.innerHTML = `
          <h4 style="margin:0 0 6px">Top ${recs.length} Playbook Rewrites</h4>
          <div class="diag-playbook-grid">
            ${recs
              .map(
                (item, idx) => `
              <article class="item-card" data-diag-playbook-rec="${esc(item.playbook.id)}">
                <div class="item-meta">
                  <span>Rewrite #${idx + 1}</span>
                  <span class="badge badge-provisional">Provisional</span>
                </div>
                <h4 style="margin:0 0 4px">${esc(item.playbook.name)}</h4>
                <p style="margin:0 0 6px; font-size:0.86rem; color:var(--ink-soft)">${esc(item.reason)}</p>
                <p style="margin:0 0 10px; font-size:0.8rem; color:var(--ink-muted)"><strong>Beat Sequence:</strong> ${esc(item.rewriteTemplate)}</p>
                <div class="btn-row" style="margin-top:auto">
                  <button class="btn btn-sm btn-primary" data-diag-inspect-playbook="${esc(item.playbook.id)}" type="button">Inspect Playbook</button>
                  <button class="btn btn-sm" data-diag-add-playbook="${esc(item.playbook.id)}" type="button">+ Add to Talk</button>
                </div>
              </article>`
              )
              .join("")}
          </div>`;

        pbEl.querySelectorAll("[data-diag-inspect-playbook]").forEach((btn) =>
          btn.addEventListener("click", () => {
            const pbid = btn.dataset.diagInspectPlaybook;
            switchView("library");
            libState.subtab = "master";
            renderLibraryControls();
            openMasterPlaybookDrawer(pbid);
          })
        );
        pbEl.querySelectorAll("[data-diag-add-playbook]").forEach((btn) =>
          btn.addEventListener("click", () => {
            const pbid = btn.dataset.diagAddPlaybook;
            const pb = (DATA.master_architecture?.playbooks || []).find((p) => p.id === pbid);
            if (!pb) return;
            (pb.beats || []).forEach((b) =>
              addTalkBeat(`${pb.name} — ${b.beat_label}`, "diagnostic rewrite", `${b.action} | Cue: ${b.prosody_cue}`)
            );
          })
        );
      }

      if (weakEl && res.weakestSection) {
        const w = res.weakestSection;
        weakEl.innerHTML = `
          <div class="diag-weakest-box">
            <div style="display:flex; gap:8px; align-items:center; flex-wrap:wrap; margin-bottom:6px">
              <span class="eyebrow" style="margin:0">Highest-Friction Section for Live Drill</span>
              <span class="badge badge-provisional">Section ${w.index} of ${w.totalSections} · ${w.wordCount} words</span>
            </div>
            <div class="quote-box" style="margin:8px 0">
              <p class="quote-text" style="font-size:0.92rem">“${esc(w.excerpt)}”</p>
            </div>
            <div class="tag-row" style="margin-bottom:8px">
              ${(w.issues || []).map((iss) => `<span class="badge badge-neutral">${esc(iss)}</span>`).join("")}
            </div>
            <p style="margin:0 0 10px; font-size:0.86rem; color:var(--ink-soft)"><strong>Drill Target:</strong> ${esc(w.drillPrompt)}</p>
            <div class="btn-row" style="margin-top:0">
              <button class="btn btn-primary" id="btn-diag-launch-drill" type="button">Turn Weakest Section Into Live Drill →</button>
              <button class="btn btn-sm" id="btn-diag-save-snapshot" type="button">Save Diagnostic to Local History</button>
              <button class="btn btn-sm" id="btn-diag-export-md" type="button">Download .md</button>
              <button class="btn btn-sm" id="btn-diag-copy-md" type="button">Copy Markdown</button>
              <button class="btn btn-sm" id="btn-diag-print" type="button">Print / PDF</button>
            </div>
          </div>`;

        document.getElementById("btn-diag-export-md")?.addEventListener("click", () => {
          const exp = window.StudioExportEngine;
          if (!exp || !lastResult) return;
          const md = exp.formatSpeechDiagnosticMarkdown(lastResult);
          exp.downloadMarkdown(`speech-diagnostic-${lastResult.arena?.id || "report"}.md`, md);
          toast("Downloaded Speech Diagnostic Markdown (.md).");
        });
        document.getElementById("btn-diag-copy-md")?.addEventListener("click", async () => {
          const exp = window.StudioExportEngine;
          if (!exp || !lastResult) return;
          const ok = await exp.copyMarkdown(exp.formatSpeechDiagnosticMarkdown(lastResult));
          toast(ok ? "Copied Speech Diagnostic Markdown." : "Clipboard unavailable.");
        });
        document.getElementById("btn-diag-print")?.addEventListener("click", () => {
          const exp = window.StudioExportEngine;
          if (!exp || !lastResult) return;
          exp.printReport(exp.formatSpeechDiagnosticPrintHtml(lastResult));
        });

        document.getElementById("btn-diag-launch-drill")?.addEventListener("click", () => {
          loadLabPreset(w.recommendedMoveNum || 1);
          const drillBanner = document.getElementById("lab-diagnostic-drill-banner");
          if (drillBanner) {
            drillBanner.hidden = false;
            drillBanner.innerHTML = `
              <div style="display:flex; justify-content:space-between; align-items:center; gap:8px; flex-wrap:wrap; margin-bottom:6px">
                <span class="badge badge-provisional">Live Diagnostic Rewrite Drill · Provisional · 0/18 Promoted</span>
                <button class="btn btn-sm" id="btn-clear-diag-drill" type="button">Clear Custom Drill</button>
              </div>
              <p style="margin:0 0 6px; font-size:0.88rem"><strong>Target Playbook:</strong> ${esc(w.targetPlaybookName)} — ${esc(w.drillPrompt)}</p>
              <p style="margin:0; font-size:0.86rem; color:var(--ink-soft)"><strong>Weakest Section Excerpt:</strong> “${esc(w.excerpt)}”</p>
            `;
            document.getElementById("btn-clear-diag-drill")?.addEventListener("click", () => {
              drillBanner.hidden = true;
              drillBanner.innerHTML = "";
            });
          }
          switchView("practice");
          document.getElementById("lab-diagnostic-drill-banner")?.scrollIntoView({ behavior: "smooth", block: "start" });
          toast(`Loaded Move #${w.recommendedMoveNum || 1} drill for your weakest section.`);
        });

        document.getElementById("btn-diag-save-snapshot")?.addEventListener("click", () => {
          if (!lastResult) return;
          if (!Array.isArray(store.speechDiagnostics)) store.speechDiagnostics = [];
          store.speechDiagnostics.unshift({
            id: `diag-${Date.now()}`,
            created_at: new Date().toISOString(),
            arena: lastResult.arena.id,
            word_count: lastResult.metrics.word_count,
            bluf_opening_score: lastResult.metrics.bluf_opening_score,
            hedge_rate_per_1k: lastResult.metrics.hedge_rate_per_1k,
            anchor_rate_per_1k: lastResult.metrics.anchor_rate_per_1k,
            top_archetype: lastResult.topArchetype?.id || null,
            top_playbook: lastResult.topPlaybooks?.[0]?.playbook?.id || null,
            epistemic_status: "provisional",
          });
          if (store.speechDiagnostics.length > 30) store.speechDiagnostics = store.speechDiagnostics.slice(0, 30);
          saveStore();
          toast("Saved speech diagnostic snapshot to local Studio history.");
        });
      }
    }

    runBtn?.addEventListener("click", () => {
      const text = inputEl ? inputEl.value : "";
      const arenaId = arenaSel ? arenaSel.value : "auto";
      const res = engine.analyzeSpeech(text, arenaId, DATA);
      renderDiagnosticResult(res);
    });
  }

  function initWarRoomBriefGenerator() {
    const engine = window.WarRoomBriefEngine;
    if (!engine) return;
    const eventSel = document.getElementById("wr-event-type");
    const jobSel = document.getElementById("wr-job-select");
    const audienceInput = document.getElementById("wr-audience-input");
    const topicInput = document.getElementById("wr-topic-input");
    const outputEl = document.getElementById("war-room-brief-output");
    const bannerEl = document.getElementById("wr-brief-banner");
    const beatsEl = document.getElementById("wr-opening-beats");
    const trapsEl = document.getElementById("wr-traps-list");
    const cadenceEl = document.getElementById("wr-cadence-grid");
    const nonfitEl = document.getElementById("wr-nonfit-box");
    if (!eventSel || !jobSel || !outputEl) return;

    // Populate 18 provisional communication jobs
    jobSel.innerHTML = (DATA.communication_jobs || [])
      .map((j) => `<option value="${esc(j.canonical_job)}">${esc(j.label)} (Provisional)</option>`)
      .join("");

    let lastBrief = null;

    function loadSample(sampleKey) {
      const sample = engine.SAMPLE_BRIEFS && engine.SAMPLE_BRIEFS[sampleKey];
      if (!sample) return;
      eventSel.value = sample.eventType;
      if (jobSel.querySelector(`option[value="${sample.canonicalJob}"]`)) {
        jobSel.value = sample.canonicalJob;
      }
      if (audienceInput) audienceInput.value = sample.audience;
      if (topicInput) topicInput.value = sample.topicStakes;
      toast(`Loaded sample: ${sample.label}`);
    }

    function renderBrief(brief) {
      if (!brief) return;
      lastBrief = brief;
      activeWarRoomBrief = brief;
      outputEl.hidden = false;

      if (bannerEl) {
        bannerEl.innerHTML = `
          <div style="display:flex; gap:8px; align-items:center; flex-wrap:wrap; margin-bottom:6px">
            <span class="badge badge-provisional">Provisional · 0/18 Promoted</span>
            <span class="badge badge-sage">${esc(brief.event_label)}</span>
            <span class="badge badge-neutral">Job: ${esc(brief.job_label)}</span>
          </div>
          <p style="margin:0 0 4px; font-size:0.9rem"><strong>Audience:</strong> ${esc(brief.audience)}</p>
          <p style="margin:0 0 4px; font-size:0.9rem"><strong>Topic &amp; Stakes:</strong> ${esc(brief.topic_stakes)}</p>
          <p style="margin:0; font-size:0.8rem; color:var(--ink-muted)">${esc(brief.claim_boundary)}</p>
        `;
      }

      if (beatsEl) {
        beatsEl.innerHTML = (brief.opening_beats || [])
          .map(
            (b) => `
            <div class="wr-beat-card" data-wr-beat="${esc(b.beat_number)}">
              <div style="font-size:0.78rem; font-weight:700; text-transform:uppercase; color:var(--sage); margin-bottom:4px">
                Beat ${esc(b.beat_number)} · ${esc(b.beat_name)}
              </div>
              <p style="margin:0 0 6px; font-size:0.86rem">${esc(b.script_cue)}</p>
              <p style="margin:0; font-size:0.8rem; color:var(--ink-muted)"><strong>Delivery:</strong> ${esc(b.delivery_cue)}</p>
            </div>`
          )
          .join("");
      }

      if (trapsEl) {
        trapsEl.innerHTML = (brief.expected_traps || [])
          .map(
            (t) => `
            <div class="wr-trap-card" data-wr-trap="${esc(t.trap_number)}">
              <div style="display:flex; justify-content:space-between; align-items:center; gap:6px; flex-wrap:wrap; margin-bottom:6px">
                <strong style="font-size:0.88rem">Trap ${esc(t.trap_number)}: ${esc(t.trap_name)}</strong>
                <span class="badge badge-neutral">Move #${esc(t.linked_approach_num)}</span>
              </div>
              <p style="margin:0 0 6px; font-size:0.82rem; color:var(--ink-muted)"><strong>Pattern:</strong> ${esc(t.attacker_pattern)}</p>
              <p style="margin:0 0 4px; font-size:0.84rem"><strong>${esc(t.track_a_label)}:</strong> ${esc(t.track_a_script)}</p>
              <p style="margin:0; font-size:0.84rem"><strong>${esc(t.track_b_label)}:</strong> ${esc(t.track_b_script)}</p>
            </div>`
          )
          .join("");
      }

      if (cadenceEl) {
        const c = brief.cadence_guidance || {};
        const tiles = [
          { label: "Target WPM Band", value: c.wpm_band },
          { label: "Opening Pause", value: c.opening_pause },
          { label: "Deliberate Pause Cadence", value: c.pause_cadence },
          { label: "Arena Sentence & Anchor Target", value: `${c.sentence_target} · ${c.anchor_target}` },
        ];
        cadenceEl.innerHTML = tiles
          .map(
            (tile) => `
            <div class="wr-cadence-tile">
              <div style="font-size:0.76rem; font-weight:700; text-transform:uppercase; color:var(--ink-muted); margin-bottom:4px">${esc(tile.label)}</div>
              <div style="font-size:0.85rem; font-weight:600">${esc(tile.value || "—")}</div>
            </div>`
          )
          .join("");
      }

      if (nonfitEl) {
        nonfitEl.innerHTML = `<p style="margin:0; font-size:0.84rem; color:var(--ink-soft)"><strong>Non-Fit Warning:</strong> ${esc(brief.non_fit_warning)}</p>`;
      }
    }

    document.getElementById("btn-wr-sample")?.addEventListener("click", () => loadSample("board_qa"));
    document.getElementById("btn-wr-sample-hearing")?.addEventListener("click", () => loadSample("oversight_hearing"));
    document.getElementById("btn-wr-clear")?.addEventListener("click", () => {
      if (audienceInput) audienceInput.value = "";
      if (topicInput) topicInput.value = "";
      outputEl.hidden = true;
      lastBrief = null;
      activeWarRoomBrief = null;
    });
    document.getElementById("btn-wr-generate")?.addEventListener("click", () => {
      const brief = engine.generateBrief(
        {
          eventType: eventSel.value,
          canonicalJob: jobSel.value,
          audience: audienceInput ? audienceInput.value : "",
          topicStakes: topicInput ? topicInput.value : "",
        },
        DATA
      );
      renderBrief(brief);
      toast(`Generated 1-Page War-Room Brief (${brief.event_label}).`);
    });

    document.getElementById("btn-wr-save")?.addEventListener("click", () => {
      if (!lastBrief) return;
      if (!Array.isArray(store.warRoomBriefs)) store.warRoomBriefs = [];
      store.warRoomBriefs.unshift(lastBrief);
      if (store.warRoomBriefs.length > 20) store.warRoomBriefs = store.warRoomBriefs.slice(0, 20);
      saveStore();
      toast("Saved 1-Page War-Room Brief to local Studio history.");
    });

    document.getElementById("btn-wr-add-to-talk")?.addEventListener("click", () => {
      if (!lastBrief) return;
      (lastBrief.opening_beats || []).forEach((b) => {
        addTalkBeat(`War-Room Beat ${b.beat_number}: ${b.beat_name}`, lastBrief.event_label, `${b.script_cue} | ${b.delivery_cue}`);
      });
    });

    document.getElementById("btn-wr-launch-teleprompter")?.addEventListener("click", () => {
      const briefToLoad = activeWarRoomBrief || lastBrief || (store.warRoomBriefs && store.warRoomBriefs[0]) || null;
      if (!briefToLoad) {
        toast("Generate a War-Room Brief first.");
        return;
      }
      if (teleprompterController && typeof teleprompterController.loadExternalScript === "function") {
        teleprompterController.loadExternalScript("war_room", briefToLoad, {
          label: briefToLoad.event_label ? `War-Room: ${briefToLoad.event_label}` : "War-Room Brief",
          arenaId: briefToLoad.arena_id,
        });
      }
      switchView("practice");
      document.getElementById("teleprompter-coach-panel")?.scrollIntoView({ behavior: "smooth" });
    });

    document.getElementById("btn-wr-export-md")?.addEventListener("click", () => {
      const exp = window.StudioExportEngine;
      if (!exp || !lastBrief) return;
      const md = exp.formatWarRoomBriefMarkdown(lastBrief);
      exp.downloadMarkdown(`war-room-brief-${lastBrief.event_type || "prep"}.md`, md);
      toast("Downloaded War-Room Brief Markdown (.md).");
    });

    document.getElementById("btn-wr-copy-md")?.addEventListener("click", async () => {
      const exp = window.StudioExportEngine;
      if (!exp || !lastBrief) return;
      const ok = await exp.copyMarkdown(exp.formatWarRoomBriefMarkdown(lastBrief));
      toast(ok ? "Copied War-Room Brief Markdown." : "Clipboard unavailable.");
    });

    document.getElementById("btn-wr-print")?.addEventListener("click", () => {
      const exp = window.StudioExportEngine;
      if (!exp || !lastBrief) return;
      exp.printReport(exp.formatWarRoomBriefPrintHtml(lastBrief));
    });
  }

  // =========================================================================
  // CAMPAIGN 5 TRACK 1: RED-TEAM MY TALK (100% CLIENT-SIDE)
  // =========================================================================
  function initRedTeamCoach() {
    const coach = window.RedTeamCoach;
    if (!coach) return;

    const inputEl = document.getElementById("rt-input");
    const domainSel = document.getElementById("rt-domain-select");
    const sampleSel = document.getElementById("rt-sample-select");
    const resultsEl = document.getElementById("red-team-results");
    const bannerEl = document.getElementById("rt-epistemic-banner");
    const vulnEl = document.getElementById("rt-vuln-summary");
    const attacksEl = document.getElementById("rt-attacks-list");
    let lastResult = null;

    const SAMPLE_TO_DOMAIN = {
      salary_negotiation: "negotiation_deal_closing",
      crisis_1on1: "crisis_conflict_1on1",
      investor_interview_pitch: "interview_fundraising_qa",
      panel_impromptu: "panel_facilitation_impromptu",
    };

    function runScan() {
      const text = (inputEl?.value || "").trim();
      if (!text) {
        toast("Paste a talk, pitch, or claim first (or load a sample).");
        return;
      }
      const selectedDomain = domainSel ? domainSel.value : "";
      const res = coach.generateRedTeam(
        text,
        { title: text.slice(0, 40), domain: selectedDomain },
        DATA
      );
      lastResult = res;

      if (resultsEl) resultsEl.hidden = false;
      if (bannerEl) {
        bannerEl.innerHTML = `
          <div style="display:flex; justify-content:space-between; align-items:center; gap:8px; flex-wrap:wrap; margin-bottom:4px">
            <strong>Red-Team Scan Complete (${res.word_count} words · ${res.counts.total_flags} flags detected)</strong>
            <span class="badge badge-provisional">Provisional · 0/18 Jobs Promoted</span>
          </div>
          <p style="margin:0; font-size:0.84rem; color:var(--ink-soft)">${esc(res.claim_boundary)}</p>
        `;
      }

      if (vulnEl) {
        const categories = [
          {
            key: "absolutes",
            label: "Absolutes / Overclaims",
            items: res.vulnerabilities.absolutes,
            hint: "Universal quantifiers vulnerable to a single counterexample.",
          },
          {
            key: "missing_denominators",
            label: "Missing Denominators",
            items: res.vulnerabilities.missing_denominators,
            hint: "Bare percentages, multipliers, or comparisons without baseline/n-size.",
          },
          {
            key: "hidden_premises",
            label: "Hidden Premises",
            items: res.vulnerabilities.hidden_premises,
            hint: "Causal leaps, false binaries, or smuggled assumptions.",
          },
        ];
        vulnEl.innerHTML = categories
          .map((cat) => {
            const sampleTerms = cat.items
              .slice(0, 3)
              .map((it) => `“${esc(it.phrase)}”`)
              .join(", ");
            return `
              <div class="rt-vuln-tile" data-vuln-kind="${esc(cat.key)}">
                <div class="rt-vuln-count">${cat.items.length}</div>
                <div style="font-weight:600; font-size:0.88rem; margin-top:2px">${esc(cat.label)}</div>
                <div style="font-size:0.78rem; color:var(--ink-muted); margin-top:4px">${
                  sampleTerms ? `Flagged: ${sampleTerms}` : esc(cat.hint)
                }</div>
              </div>
            `;
          })
          .join("");
      }

      if (attacksEl) {
        attacksEl.innerHTML = res.attacks
          .map(
            (atk, idx) => `
              <article class="rt-attack-card" data-persona="${esc(atk.persona_id)}">
                <div style="display:flex; justify-content:space-between; align-items:center; gap:8px; flex-wrap:wrap">
                  <strong>Round ${idx + 1} · ${esc(atk.persona_label)}</strong>
                  <span class="badge badge-provisional">${esc(atk.vulnerability_label)} · Provisional</span>
                </div>
                <div style="font-size:0.82rem; color:var(--ink-muted)">
                  Target phrase: <code>${esc(atk.flagged_phrase)}</code>
                </div>
                <p style="margin:0; font-size:0.9rem"><strong>Attack:</strong> ${esc(atk.attack_prompt)}</p>
                <div class="rt-track-box">
                  <strong>${esc(atk.track_a_label)}:</strong> ${esc(atk.track_a_counter)}
                </div>
                <div class="rt-track-box">
                  <strong>${esc(atk.track_b_label)}:</strong> ${esc(atk.track_b_counter)}
                </div>
              </article>
            `
          )
          .join("");
      }

      store.redTeamRuns.unshift({
        id: `rt_run_${Date.now()}`,
        recorded_at: res.generated_at,
        word_count: res.word_count,
        counts: res.counts,
        epistemic_status: "provisional",
      });
      if (store.redTeamRuns.length > 20) store.redTeamRuns.length = 20;
      saveStore();
      renderMasteryTracker();
      toast(`Generated 5 red-team attacks (${res.counts.total_flags} vulnerabilities flagged).`);
    }

    document.getElementById("btn-rt-sample-pitch")?.addEventListener("click", () => {
      if (inputEl) inputEl.value = coach.SAMPLE_TALKS.product_launch.text;
      if (domainSel) domainSel.value = "";
      if (sampleSel) sampleSel.value = "product_launch";
      toast("Loaded sample product launch pitch.");
    });

    document.getElementById("btn-rt-sample-policy")?.addEventListener("click", () => {
      if (inputEl) inputEl.value = coach.SAMPLE_TALKS.policy_pitch.text;
      if (domainSel) domainSel.value = "";
      if (sampleSel) sampleSel.value = "policy_pitch";
      toast("Loaded sample executive policy pitch.");
    });

    sampleSel?.addEventListener("change", () => {
      const key = sampleSel.value;
      const sample = key && coach.SAMPLE_TALKS ? coach.SAMPLE_TALKS[key] : null;
      if (!sample) return;
      if (inputEl) inputEl.value = sample.text;
      if (domainSel) domainSel.value = SAMPLE_TO_DOMAIN[key] || "";
      toast(`Loaded ${sample.label}.`);
    });

    document.getElementById("btn-rt-clear")?.addEventListener("click", () => {
      if (inputEl) inputEl.value = "";
      if (resultsEl) resultsEl.hidden = true;
      lastResult = null;
    });

    document.getElementById("btn-rt-scan")?.addEventListener("click", runScan);

    document.getElementById("btn-rt-load-sparring")?.addEventListener("click", () => {
      if (!lastResult) {
        toast("Run a Red-Team scan first.");
        return;
      }
      const scenario = coach.buildSparringScenario(lastResult);
      if (!scenario) return;
      store.customSparringScenarios.push(scenario);
      saveStore();
      switchView("practice");
      if (typeof refreshSparringUI === "function") refreshSparringUI();
      if (typeof launchSparringPersona === "function") launchSparringPersona(scenario.id, true);
      renderMasteryTracker();
    });
  }

  // =========================================================================
  // CAMPAIGN 5 TRACK 3: 5-ENGINE SKILL RADAR & 14-DAY ADAPTIVE MASTERY PLAN
  // =========================================================================
  function renderMasteryTracker() {
    const tracker = window.MasteryTracker;
    const svgWrap = document.getElementById("mt-radar-svg-wrap");
    const breakdownEl = document.getElementById("mt-engine-breakdown");
    const planGridEl = document.getElementById("mt-plan-grid");
    const progressEl = document.getElementById("mt-plan-progress");
    const focusEl = document.getElementById("mt-focus-summary");
    if (!tracker || !svgWrap || !breakdownEl || !planGridEl) return;

    const profile = tracker.computeMasteryProfile(store, DATA);
    const plan = tracker.build14DayPlan(profile, store, DATA);

    svgWrap.innerHTML = tracker.renderRadarSvg(profile);

    breakdownEl.innerHTML = profile.engines
      .map(
        (eng) => `
          <div class="mt-engine-row" data-engine-id="${esc(eng.id)}">
            <div style="display:flex; justify-content:space-between; align-items:center; gap:8px; flex-wrap:wrap">
              <strong style="font-size:0.9rem">${esc(eng.label)}</strong>
              <span class="badge ${eng.score >= 35 ? "badge-sage" : "badge-neutral"}">${eng.score}/100 · ${esc(eng.band)}</span>
            </div>
            <div class="mt-engine-bar-track">
              <div class="mt-engine-bar-fill" style="width:${eng.score}%"></div>
            </div>
            <div style="font-size:0.78rem; color:var(--ink-muted); margin-top:4px">
              ${eng.totalSignals} local signal(s) · Next drill: ${esc(eng.actionHint)}
            </div>
          </div>
        `
      )
      .join("");

    if (progressEl) {
      progressEl.textContent = `${plan.completed_days} / ${plan.total_days} days checked`;
    }
    if (focusEl) {
      focusEl.textContent = `Adaptive priority (lowest local readiness): ${plan.focus_engines.join(" + ")} · Overall local readiness: ${profile.overall_readiness}/100 (provisional, 0/18 jobs promoted).`;
    }

    planGridEl.innerHTML = plan.days
      .map(
        (d) => `
          <div class="mt-day-card ${d.priority === "focus" ? "is-focus" : ""} ${d.checked ? "is-done" : ""}" data-day-id="${esc(d.id)}">
            <div style="display:flex; justify-content:space-between; align-items:center; gap:6px">
              <label style="display:flex; align-items:center; gap:6px; font-weight:600; font-size:0.86rem; cursor:pointer">
                <input type="checkbox" data-mt-day="${esc(d.id)}" ${d.checked ? "checked" : ""} />
                <span>Day ${d.day} · ${esc(d.engine_short)}</span>
              </label>
              <span class="badge ${d.priority === "focus" ? "badge-provisional" : "badge-neutral"}">${d.duration_min}m</span>
            </div>
            <div style="font-weight:600; font-size:0.86rem">${esc(d.title)}</div>
            <p style="margin:0; font-size:0.8rem; color:var(--ink-soft)">${esc(d.description)}</p>
            <div style="margin-top:auto; padding-top:4px">
              <button class="btn btn-sm" type="button" data-mt-tab="${esc(d.studio_tab)}">Open ${esc(d.action_type)} &rarr;</button>
            </div>
          </div>
        `
      )
      .join("");

    planGridEl.querySelectorAll("input[data-mt-day]").forEach((cb) => {
      cb.addEventListener("change", () => {
        const dayId = cb.getAttribute("data-mt-day");
        if (!dayId) return;
        store.masteryPlanChecks[dayId] = Boolean(cb.checked);
        saveStore();
        renderMasteryTracker();
      });
    });

    planGridEl.querySelectorAll("button[data-mt-tab]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const tab = btn.getAttribute("data-mt-tab");
        if (tab) switchView(tab);
      });
    });
  }

  // =========================================================================
  // CAMPAIGN 6 TRACK 1: LIVE TELEPROMPTER & STAGE COACH
  // =========================================================================
  function initTeleprompterCoach() {
    const panel = document.getElementById("teleprompter-coach-panel");
    if (!panel || !window.TeleprompterCoach) return;
    teleprompterController = window.TeleprompterCoach.mount(panel, {
      studioData: DATA,
      getTalkOutline: () => store.talkOutline,
      getWarRoomBrief: () => activeWarRoomBrief || (store.warRoomBriefs && store.warRoomBriefs[0]) || null,
      onStatus: (msg) => toast(msg),
    });
  }

  // =========================================================================
  // CAMPAIGN 8 TRACK 2: 10-ARENA FLIGHT SIMULATOR LAUNCHER
  // =========================================================================
  const FLIGHT_SIM_ARENAS = [
    {
      id: "congressional_hearing",
      label: "Congressional Hearing",
      summary: "Oversight Q&A, record-safe two-track answers, and hostile yes/no interruptions.",
      is_everyday: false,
      playbook_arena: "congressional_hearing",
      sparring_persona_id: "congress_chair",
      war_room_event_type: "congressional_hearing",
      war_room_sample_id: "oversight_hearing",
      red_team_sample_id: "policy_pitch",
      red_team_domain: "",
      teleprompter_preset: "congressional_hearing",
    },
    {
      id: "courtroom_cross_exam",
      label: "Courtroom Cross-Exam",
      summary: "Direct word-one answers, limiting principles, and extreme hypothetical defense.",
      is_everyday: false,
      playbook_arena: "courtroom_cross_exam",
      sparring_persona_id: "scotus_counsel",
      war_room_event_type: "courtroom_cross_exam",
      war_room_sample_id: "",
      red_team_sample_id: "policy_pitch",
      red_team_domain: "",
      teleprompter_preset: "courtroom_cross_exam",
    },
    {
      id: "formal_debate",
      label: "Formal Debate",
      summary: "Crisp frame contrast, Gish-gallop filtering, and audience-stakes closing.",
      is_everyday: false,
      playbook_arena: "formal_debate",
      sparring_persona_id: "oxford_debate",
      war_room_event_type: "formal_debate",
      war_room_sample_id: "",
      red_team_sample_id: "policy_pitch",
      red_team_domain: "",
      teleprompter_preset: "formal_debate",
    },
    {
      id: "motivational_keynote",
      label: "Keynote & Speech",
      summary: "Concrete opening scenes, rhythmic contrast, and resonant stage pacing.",
      is_everyday: false,
      playbook_arena: "motivational_keynote",
      sparring_persona_id: "hostile_journalist",
      war_room_event_type: "motivational_keynote",
      war_room_sample_id: "",
      red_team_sample_id: "product_launch",
      red_team_domain: "",
      teleprompter_preset: "motivational_keynote",
    },
    {
      id: "executive_qa",
      label: "Executive & Board Q&A",
      summary: "Bottom-line headlines first, payback math, and calm tradeoff framing.",
      is_everyday: false,
      playbook_arena: "executive_qa",
      sparring_persona_id: "board_cfo",
      war_room_event_type: "executive_qa",
      war_room_sample_id: "board_qa",
      red_team_sample_id: "product_launch",
      red_team_domain: "",
      teleprompter_preset: "executive_qa",
    },
    {
      id: "standup_storytelling",
      label: "Stand-up & Story",
      summary: "Tight setup-to-turn timing, lived detail, and clean recovery pauses.",
      is_everyday: false,
      playbook_arena: "standup_storytelling",
      sparring_persona_id: "hostile_journalist",
      war_room_event_type: "interview_panel",
      war_room_sample_id: "",
      red_team_sample_id: "product_launch",
      red_team_domain: "",
      teleprompter_preset: "standup_storytelling",
    },
    {
      id: "negotiation_deal_closing",
      label: "Negotiation & Deal Closing",
      summary: "Value-backed anchoring, silence after an offer, labeling, and turning 'no' into 'how'.",
      is_everyday: true,
      playbook_arena: "executive_qa",
      sparring_persona_id: "deal_negotiator",
      war_room_event_type: "negotiation_deal_closing",
      war_room_sample_id: "negotiation_deal_closing",
      red_team_sample_id: "salary_negotiation",
      red_team_domain: "negotiation_deal_closing",
      teleprompter_preset: "executive_qa",
    },
    {
      id: "crisis_conflict_1on1",
      label: "Crisis, Conflict & Hard 1-on-1",
      summary: "Low-heat de-escalation, hard news without spin, firm boundaries, and verifiable resets.",
      is_everyday: true,
      playbook_arena: "congressional_hearing",
      sparring_persona_id: "angry_stakeholder",
      war_room_event_type: "crisis_conflict_1on1",
      war_room_sample_id: "crisis_conflict_1on1",
      red_team_sample_id: "crisis_1on1",
      red_team_domain: "crisis_conflict_1on1",
      teleprompter_preset: "congressional_hearing",
    },
    {
      id: "interview_fundraising_qa",
      label: "Interviews & Investor Q&A",
      summary: "30-second plain positioning, owning a past miss cleanly, and surviving moat stress tests.",
      is_everyday: true,
      playbook_arena: "executive_qa",
      sparring_persona_id: "skeptical_vc_bar_raiser",
      war_room_event_type: "interview_fundraising_qa",
      war_room_sample_id: "interview_fundraising_qa",
      red_team_sample_id: "investor_interview_pitch",
      red_team_domain: "interview_fundraising_qa",
      teleprompter_preset: "executive_qa",
    },
    {
      id: "panel_facilitation_impromptu",
      label: "Panels & Impromptu Speaking",
      summary: "Claiming the floor cleanly, 3-beat thinking on your feet, and recovering when your mind goes blank.",
      is_everyday: true,
      playbook_arena: "formal_debate",
      sparring_persona_id: "panel_moderator",
      war_room_event_type: "panel_facilitation_impromptu",
      war_room_sample_id: "panel_facilitation_impromptu",
      red_team_sample_id: "panel_impromptu",
      red_team_domain: "panel_facilitation_impromptu",
      teleprompter_preset: "formal_debate",
    },
    {
      id: "sales_discovery_objections",
      label: "Sales Discovery & Objection Handling",
      summary: "Diagnosing real pain before pitching, disarming price and vendor brush-offs, and co-creating urgency without pressure.",
      is_everyday: false,
      is_applied: true,
      domains_anchor: "#domain-sales",
      playbook_arena: "executive_qa",
      sparring_persona_id: "skeptical_enterprise_buyer",
      war_room_event_type: "sales_discovery_objections",
      war_room_sample_id: "sales_discovery_objections",
      red_team_sample_id: "sales_discovery_pitch",
      red_team_domain: "sales_discovery_objections",
      teleprompter_preset: "executive_qa",
    },
    {
      id: "tech_to_exec_translation",
      label: "Tech-to-Exec & Data Reviews",
      summary: "Translating engineering, AI, or data risk into plain business impact and 3-option executive tradeoffs with zero jargon.",
      is_everyday: false,
      is_applied: true,
      domains_anchor: "#domain-tech-exec",
      playbook_arena: "executive_qa",
      sparring_persona_id: "nontechnical_ceo_review",
      war_room_event_type: "tech_to_exec_translation",
      war_room_sample_id: "tech_to_exec_translation",
      red_team_sample_id: "tech_exec_review",
      red_team_domain: "tech_to_exec_translation",
      teleprompter_preset: "executive_qa",
    },
    {
      id: "teaching_mentoring_feedback",
      label: "Teaching, Mentoring & Hard Feedback",
      summary: "Giving direct, camera-ready feedback without triggering defensiveness, using Socratic questions and clear next habits.",
      is_everyday: false,
      is_applied: true,
      domains_anchor: "#domain-feedback",
      playbook_arena: "congressional_hearing",
      sparring_persona_id: "defensive_direct_report",
      war_room_event_type: "teaching_mentoring_feedback",
      war_room_sample_id: "teaching_mentoring_feedback",
      red_team_sample_id: "hard_feedback_1on1",
      red_team_domain: "teaching_mentoring_feedback",
      teleprompter_preset: "congressional_hearing",
    },
    {
      id: "ceremonial_tribute_speeches",
      label: "Ceremonial, Tribute & Life Speeches",
      summary: "Replacing Hallmark clichés with one vivid human scene, steady pauses when emotion rises, and a warm shared close.",
      is_everyday: false,
      is_applied: true,
      domains_anchor: "#domain-ceremonial",
      playbook_arena: "motivational_keynote",
      sparring_persona_id: "emotional_tribute_room",
      war_room_event_type: "ceremonial_tribute_speeches",
      war_room_sample_id: "ceremonial_tribute_speeches",
      red_team_sample_id: "ceremonial_tribute_speech",
      red_team_domain: "ceremonial_tribute_speeches",
      teleprompter_preset: "motivational_keynote",
    },
  ];

  const FLIGHT_SIM_MAP = Object.fromEntries(FLIGHT_SIM_ARENAS.map((a) => [a.id, a]));
  let activeFlightArenaId = "executive_qa";

  function applyWarRoomSelection(eventType, sampleId) {
    const eventSel = document.getElementById("wr-event-type");
    if (eventSel && eventType && [...eventSel.options].some((opt) => opt.value === eventType)) {
      eventSel.value = eventType;
    }
    const engine = window.WarRoomBriefEngine;
    const sample =
      engine && engine.SAMPLE_BRIEFS
        ? engine.SAMPLE_BRIEFS[sampleId || eventType] || null
        : null;
    if (sample) {
      const jobSel = document.getElementById("wr-job-select");
      const audEl = document.getElementById("wr-audience-input");
      const topEl = document.getElementById("wr-topic-input");
      if (jobSel && sample.canonicalJob) jobSel.value = sample.canonicalJob;
      if (audEl) audEl.value = sample.audience || "";
      if (topEl) topEl.value = sample.topicStakes || "";
    }
  }

  function applyRedTeamSelection(sampleId, domainId) {
    const coach = window.RedTeamCoach;
    const inputEl = document.getElementById("rt-input");
    const domainSel = document.getElementById("rt-domain-select");
    const sampleSel = document.getElementById("rt-sample-select");
    const sampleToDomain = {
      salary_negotiation: "negotiation_deal_closing",
      crisis_1on1: "crisis_conflict_1on1",
      investor_interview_pitch: "interview_fundraising_qa",
      panel_impromptu: "panel_facilitation_impromptu",
      sales_discovery_pitch: "sales_discovery_objections",
      tech_exec_review: "tech_to_exec_translation",
      hard_feedback_1on1: "teaching_mentoring_feedback",
      ceremonial_tribute_speech: "ceremonial_tribute_speeches",
    };
    const resolvedDomain =
      domainId !== undefined && domainId !== null && domainId !== ""
        ? domainId
        : sampleToDomain[sampleId] || "";
    if (domainSel && [...domainSel.options].some((o) => o.value === resolvedDomain)) {
      domainSel.value = resolvedDomain;
    }
    const sample =
      coach && coach.SAMPLE_TALKS && sampleId ? coach.SAMPLE_TALKS[sampleId] : null;
    if (sample && inputEl) {
      inputEl.value = sample.text;
      if (sampleSel) sampleSel.value = sampleId;
    }
  }

  function renderFlightSimulatorDock() {
    const arena = FLIGHT_SIM_MAP[activeFlightArenaId] || FLIGHT_SIM_MAP.executive_qa;
    const labelEl = document.getElementById("flight-dock-label");
    const summaryEl = document.getElementById("flight-dock-summary");
    const sparringBtn = document.getElementById("btn-flight-sparring");
    const playbookBtn = document.getElementById("btn-flight-playbook");
    const roleplayBtn = document.getElementById("btn-flight-roleplay");

    if (labelEl) {
      labelEl.textContent = arena.label;
    }
    if (summaryEl) {
      const personaObj = SPARRING_PERSONAS[arena.sparring_persona_id];
      const personaLabel = personaObj ? personaObj.label : arena.sparring_persona_id;
      summaryEl.textContent = `${arena.summary} Matched Sparring Persona: ${personaLabel}.`;
    }
    if (sparringBtn) {
      const personaObj = SPARRING_PERSONAS[arena.sparring_persona_id];
      sparringBtn.textContent = `2. Spar: ${personaObj ? personaObj.label : "Persona"}`;
    }
    if (playbookBtn) {
      playbookBtn.textContent =
        arena.is_everyday || arena.is_applied ? "1. Domain Playbook" : "1. Arena Playbook";
    }
    if (roleplayBtn) {
      roleplayBtn.setAttribute("href", `./roleplay.html?arena=${encodeURIComponent(arena.id)}`);
    }

    document.querySelectorAll("#flight-arena-grid [data-flight-arena]").forEach((btn) => {
      const isActive = btn.getAttribute("data-flight-arena") === arena.id;
      btn.classList.toggle("is-active", isActive);
      btn.setAttribute("aria-pressed", isActive ? "true" : "false");
    });
  }

  function selectFlightArena(arenaId) {
    if (!FLIGHT_SIM_MAP[arenaId]) return false;
    activeFlightArenaId = arenaId;
    renderFlightSimulatorDock();
    return true;
  }

  function initFlightSimulator() {
    const bar = document.getElementById("flight-simulator-bar");
    if (!bar) return;

    bar.querySelectorAll("[data-flight-arena]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const arenaId = btn.getAttribute("data-flight-arena");
        if (arenaId && selectFlightArena(arenaId)) {
          toast(`Flight Simulator locked on: ${FLIGHT_SIM_MAP[arenaId].label}`);
        }
      });
    });

    document.getElementById("btn-flight-playbook")?.addEventListener("click", () => {
      const arena = FLIGHT_SIM_MAP[activeFlightArenaId] || FLIGHT_SIM_MAP.executive_qa;
      switchView("library");
      libState.subtab = "master";
      libState.masterArena = arena.playbook_arena || "all";
      renderLibraryControls();
      scrollPanelIntoView("view-library");
      toast(`Opened Playbooks for ${arena.label}.`);
    });

    document.getElementById("btn-flight-sparring")?.addEventListener("click", () => {
      const arena = FLIGHT_SIM_MAP[activeFlightArenaId] || FLIGHT_SIM_MAP.executive_qa;
      switchView("practice");
      if (typeof launchSparringPersona === "function") {
        launchSparringPersona(arena.sparring_persona_id, true);
      } else {
        scrollPanelIntoView("sparring-arena-panel");
      }
    });

    document.getElementById("btn-flight-redteam")?.addEventListener("click", () => {
      const arena = FLIGHT_SIM_MAP[activeFlightArenaId] || FLIGHT_SIM_MAP.executive_qa;
      switchView("diagnose");
      applyRedTeamSelection(arena.red_team_sample_id, arena.red_team_domain);
      scrollPanelIntoView("red-team-coach-panel");
      toast(`Loaded Red-Team profile for ${arena.label}.`);
    });

    document.getElementById("btn-flight-warroom")?.addEventListener("click", () => {
      const arena = FLIGHT_SIM_MAP[activeFlightArenaId] || FLIGHT_SIM_MAP.executive_qa;
      switchView("diagnose");
      applyWarRoomSelection(arena.war_room_event_type, arena.war_room_sample_id);
      scrollPanelIntoView("war-room-brief-panel");
      toast(`Selected War-Room Brief profile: ${arena.label}.`);
    });

    document.getElementById("btn-flight-teleprompter")?.addEventListener("click", () => {
      const arena = FLIGHT_SIM_MAP[activeFlightArenaId] || FLIGHT_SIM_MAP.executive_qa;
      switchView("practice");
      if (
        teleprompterController &&
        typeof teleprompterController.selectArenaPreset === "function"
      ) {
        teleprompterController.selectArenaPreset(arena.teleprompter_preset);
      }
      scrollPanelIntoView("teleprompter-coach-panel");
      toast(`Selected Teleprompter preset for ${arena.label}.`);
    });

    renderFlightSimulatorDock();
  }

  // =========================================================================
  // CAMPAIGN 7 TRACK 3: URL & HASH DEEP-LINK ROUTER
  // =========================================================================
  const VALID_STUDIO_VIEWS = new Set([
    "diagnose",
    "library",
    "practice",
    "missions",
    "ledger",
    "validation",
  ]);
  const VALID_LIBRARY_SUBTABS = new Set([
    "approaches",
    "master",
    "patterns",
    "triads",
    "concepts",
    "rhetoric",
    "arenas",
    "synthesis",
    "archetypes",
    "proofs",
    "masterclasses",
    "jobs",
    "curricula",
  ]);
  const DIAGNOSE_PANEL_IDS = {
    "red-team": "red-team-coach-panel",
    diagnostic: "speech-diagnostic-panel",
    "war-room": "war-room-brief-panel",
  };

  function parseDeepLinkParams() {
    const searchParams = new URLSearchParams(window.location.search || "");
    if ([...searchParams.keys()].length > 0) {
      return searchParams;
    }
    const rawHash = (window.location.hash || "").replace(/^#/, "");
    if (!rawHash) return null;
    const queryPart = rawHash.includes("?")
      ? rawHash.slice(rawHash.indexOf("?") + 1)
      : rawHash;
    if (!/(?:^|&)(?:view|subtab|panel|playbook|mc|flight|arena|persona|preset)=/.test(queryPart)) {
      return null;
    }
    const hashParams = new URLSearchParams(queryPart);
    return [...hashParams.keys()].length > 0 ? hashParams : null;
  }

  function scrollPanelIntoView(elementId) {
    const el = document.getElementById(elementId);
    if (!el) return;
    requestAnimationFrame(() => {
      el.scrollIntoView({ behavior: "smooth", block: "start" });
    });
  }

  function applyDeepLinkFromUrl() {
    const params = parseDeepLinkParams();
    if (!params) return;

    const rawFlight = (params.get("flight") || "").trim();
    const rawView = (params.get("view") || "").trim().toLowerCase();
    const rawSubtab = (params.get("subtab") || "").trim().toLowerCase();
    const rawPanel = (params.get("panel") || "").trim().toLowerCase();
    const rawEngine = (params.get("engine") || "").trim();
    const rawPlaybook = (params.get("playbook") || "").trim();
    const rawMc = (params.get("mc") || "").trim();
    const rawArena = (params.get("arena") || "").trim();
    const rawFamily = (params.get("family") || "").trim();
    const rawQuery = params.get("q");
    const rawPersona = (params.get("persona") || "").trim();
    const rawPreset = (params.get("preset") || "").trim();

    if (rawFlight && selectFlightArena(rawFlight)) {
      if (!rawView && !rawPanel && !rawSubtab && !rawPlaybook && !rawMc) {
        scrollPanelIntoView("flight-simulator-bar");
      }
    }

    let targetView = VALID_STUDIO_VIEWS.has(rawView) ? rawView : "";
    if (!targetView) {
      if (rawSubtab || rawPlaybook || rawMc) {
        targetView = "library";
      } else if (rawPanel && DIAGNOSE_PANEL_IDS[rawPanel]) {
        targetView = "diagnose";
      } else if (rawPanel === "sparring" || rawPanel === "teleprompter") {
        targetView = "practice";
      }
    }
    if (!targetView) return;

    switchView(targetView);

    if (targetView === "diagnose") {
      if (rawPanel === "war-room" && rawArena) {
        applyWarRoomSelection(rawArena, rawArena);
      } else if (rawPanel === "red-team" && rawArena) {
        applyRedTeamSelection(rawArena);
      }
      const panelId = DIAGNOSE_PANEL_IDS[rawPanel];
      if (panelId) scrollPanelIntoView(panelId);
      return;
    }

    if (targetView === "library") {
      if (VALID_LIBRARY_SUBTABS.has(rawSubtab)) {
        libState.subtab = rawSubtab;
      }

      const playbooks = (DATA.master_architecture && DATA.master_architecture.playbooks) || [];
      const validPlaybook = rawPlaybook && playbooks.some((p) => p.id === rawPlaybook);
      if (validPlaybook && !VALID_LIBRARY_SUBTABS.has(rawSubtab)) {
        libState.subtab = "master";
      }

      const masterclasses =
        (DATA.masterclass_case_studies && DATA.masterclass_case_studies.masterclasses) || [];
      const validMc = rawMc && masterclasses.some((m) => m.id === rawMc);
      if (validMc) {
        libState.subtab = "masterclasses";
        libState.activeMasterclassId = rawMc;
        libState.mcBeatIdx = 0;
      }

      if (rawEngine) {
        libState.masterEngine = rawEngine;
      }
      if (rawArena) {
        if (libState.subtab === "proofs") {
          libState.proofArena = rawArena;
          const arenaSel = document.getElementById("proof-arena-select");
          if (arenaSel) arenaSel.value = rawArena;
        } else {
          libState.masterArena = rawArena;
        }
      }
      if (rawFamily) {
        libState.proofFamily = rawFamily;
        const familySel = document.getElementById("proof-family-select");
        if (familySel) familySel.value = rawFamily;
      }
      if (rawQuery !== null) {
        const trimmed = rawQuery.trim();
        libState.query = trimmed.toLowerCase();
        const searchInput = document.getElementById("library-search");
        if (searchInput) searchInput.value = trimmed;
      }

      renderLibraryControls();

      if (validPlaybook) {
        openMasterPlaybookDrawer(rawPlaybook);
      }
      return;
    }

    if (targetView === "practice") {
      if (rawPanel === "sparring") {
        const persona = rawPersona || "congress_chair";
        if (typeof launchSparringPersona === "function") {
          launchSparringPersona(persona, true);
        } else {
          scrollPanelIntoView("sparring-arena-panel");
        }
      } else if (rawPanel === "teleprompter") {
        if (
          rawPreset &&
          teleprompterController &&
          typeof teleprompterController.selectArenaPreset === "function"
        ) {
          teleprompterController.selectArenaPreset(rawPreset);
        }
        scrollPanelIntoView("teleprompter-coach-panel");
      }
    }
  }

  // Boot
  renderDiagnosticControls();
  renderDiagnosticPlan();
  initProofFinderControls();
  initMasterclassControls();
  initSpeechDiagnosticWorkbench();
  initWarRoomBriefGenerator();
  initRedTeamCoach();
  renderLibraryControls();
  initPracticeLab();
  initSparringArena();
  initTeleprompterCoach();
  initFlightSimulator();
  initListenerCheck();
  initFullTalkRehearsal();
  renderMissionsAndSprint();
  renderAdaptiveQueue();
  renderValidationWorkbench();
  renderLedger();
  applyDeepLinkFromUrl();
  window.addEventListener("hashchange", applyDeepLinkFromUrl);
  window.addEventListener("popstate", applyDeepLinkFromUrl);
  registerServiceWorker();
})();
