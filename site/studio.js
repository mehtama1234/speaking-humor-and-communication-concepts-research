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
  });

  function loadStore() {
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      if (!raw) return defaultStore();
      const merged = { ...defaultStore(), ...JSON.parse(raw) };
      if (!Array.isArray(merged.customSparringScenarios)) merged.customSparringScenarios = [];
      return merged;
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

  // Epistemic header summary
  const epistemicSummary = document.getElementById("epistemic-summary");
  if (epistemicSummary) {
    epistemicSummary.textContent =
      `${DATA.counts.approaches} moves · ${DATA.counts.presentation_patterns} themes/subthemes · ` +
      `${DATA.counts.compound_triads} sequences · ${DATA.counts.style_concepts} style concepts · ` +
      `${DATA.counts.communication_jobs} jobs · ${DATA.counts.curricula} curricula.`;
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
  const libState = {
    subtab: "approaches",
    patternCategory: "all",
    rhetoricFamily: "all",
    arenaFilter: "all",
    masterEngine: "all",
    masterArena: "congressional_hearing",
    query: "",
  };

  function addTalkBeat(label, kind, promptHint) {
    if (!store.talkOutline) store.talkOutline = { title: "", audience: "", beats: [] };
    store.talkOutline.beats.push({
      id: `beat-${Date.now()}-${Math.random().toString(36).slice(2, 6)}`,
      label,
      kind,
      promptHint: promptHint || "",
      note: "",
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
      list.innerHTML = `<p style="margin:0; font-size:0.88rem; color:var(--ink-muted)">Click <strong>+ Add to Talk</strong> on any Move, Theme/Subtheme, or Compound Sequence below to assemble your speech outline.</p>`;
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
  }

  document.getElementById("talk-title-input")?.addEventListener("input", (e) => {
    store.talkOutline.title = e.target.value;
    saveStore();
  });
  document.getElementById("talk-audience-input")?.addEventListener("input", (e) => {
    store.talkOutline.audience = e.target.value;
    saveStore();
  });
  document.getElementById("btn-clear-talk")?.addEventListener("click", () => {
    store.talkOutline = { title: "", audience: "", beats: [] };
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
    renderLibraryGrid();
    renderTalkArchitect();
  }

  document.querySelectorAll(".subtab-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      libState.subtab = btn.dataset.subtab;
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

  document.getElementById("btn-export-backup").addEventListener("click", () => {
    downloadFile("speaking-studio-backup.json", JSON.stringify(store, null, 2), "application/json");
    toast("Exported full local backup JSON.");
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
      const parsed = JSON.parse(await file.text());
      store = { ...defaultStore(), ...parsed };
      saveStore();
      renderLedger();
      renderAdaptiveQueue();
      toast("Imported backup successfully.");
    } catch {
      toast("Invalid JSON backup file.");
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
  };

  function initSparringArena() {
    const panel = document.getElementById("sparring-arena-panel");
    if (!panel) return;

    const SpeechRecCtor = window.SpeechRecognition || window.webkitSpeechRecognition || null;

    const spState = {
      personaId: "congress_chair",
      roundIdx: 0,
      lastGrade: null,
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
      const { r } = getActivePersonaAndRound();
      const promptText =
        r.interruption_prompt ||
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
          spState.roundIdx = 0;
          if (responseInput) responseInput.value = "";
          stopAnswerClock();
          resetInterruptionState();
          renderSparringPrompt();
        })
      );
    }

    function deleteCustomScenario(id) {
      store.customSparringScenarios = (store.customSparringScenarios || []).filter((cs) => cs.id !== id);
      if (spState.personaId === id) {
        spState.personaId = "congress_chair";
        spState.roundIdx = 0;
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
          spState.roundIdx = 0;
          if (responseInput) responseInput.value = "";
          stopAnswerClock();
          resetInterruptionState();
          renderSparringPrompt();
        })
      );
      csSavedList.querySelectorAll("[data-delete-cs]").forEach((btn) =>
        btn.addEventListener("click", () => deleteCustomScenario(btn.dataset.deleteCs))
      );
    }

    function renderSparringPrompt() {
      const { p, r } = getActivePersonaAndRound();
      document.getElementById("sparring-round-badge").textContent = `Round ${spState.roundIdx + 1} of ${p.rounds.length}`;
      panel.querySelectorAll("[data-persona]").forEach((btn) => {
        btn.classList.toggle("btn-dark", btn.dataset.persona === spState.personaId);
      });
      if (btnCsDelete) {
        btnCsDelete.hidden = !p.isCustom;
      }
      document.getElementById("sparring-prompt-box").innerHTML = `
        <div style="display:flex; justify-content:space-between; gap:8px; flex-wrap:wrap; margin-bottom:6px">
          <span class="step-label" style="margin:0">${esc(p.label)} · ${esc(r.trap)}</span>
          <span class="badge badge-neutral">${esc(p.engine)}</span>
        </div>
        <p class="prompt-text" style="margin:0 0 8px">“${esc(r.prompt)}”</p>
        <p style="margin:0; font-size:0.83rem; color:var(--sage)"><strong>Target Playbook Move:</strong> ${esc(r.target_play)}</p>
      `;
      document.getElementById("sparring-feedback").hidden = true;
      document.getElementById("sparring-model-box").hidden = true;
      updateAcousticBadge();
    }

    function evaluateResponse() {
      const text = (responseInput?.value || "").trim();
      const fb = document.getElementById("sparring-feedback");
      if (!text) {
        toast("Draft or transcribe your response first before grading.");
        return;
      }
      const { p, r } = getActivePersonaAndRound();
      const words = text.split(/\s+/).filter(Boolean);
      const wc = words.length;
      const lower = text.toLowerCase();

      const fillers = (lower.match(/\b(?:um|uh|basically|sort of|kind of|honestly|to be honest|like,)\b/g) || []).length;
      const keywords = Array.isArray(r.trap_keywords) && r.trap_keywords.length ? r.trap_keywords : ["separate", "first", "second", "fact", "record"];
      const hasTrapDefense = keywords.some((kw) => lower.includes(kw.toLowerCase()));
      const hasSpecificAnchor = /\b(?:\d+|march|april|q[1-4]|page|section|log|metric|audit|record|week|day|percent|%|\$)\b/i.test(text);
      const goodCompression = wc >= 15 && wc <= 65;

      const checks = [
        {
          label: "Premise-Trap / Frame Control",
          pass: hasTrapDefense,
          detail: hasTrapDefense
            ? "Detected explicit structural pivot, separation, or frame-control language."
            : `No clear trap-breaking pivot detected. Try explicitly naming the split or frame (${r.target_play}).`,
        },
        {
          label: "BLUF Compression Discipline",
          pass: goodCompression,
          detail: goodCompression
            ? `Crisp ${wc}-word response (target 15–65 words so it cannot be clipped or interrupted).`
            : wc < 15
            ? `Too brief (${wc} words)—add one concrete anchor so you don't sound evasive.`
            : `Too long (${wc} words)—trim to <= 55 words so an adversarial chair can't cut you off mid-thought.`,
        },
        {
          label: "Hedge & Filler Discipline",
          pass: fillers === 0,
          detail:
            fillers === 0
              ? "Zero weak verbal hedges ('basically', 'sort of', 'honestly') detected."
              : `Found ${fillers} soft hedge(s)—cut them so your opening sentence sounds declarative.`,
        },
        {
          label: "Concrete Evidence / Record Anchor",
          pass: hasSpecificAnchor,
          detail: hasSpecificAnchor
            ? "Anchored to a specific number, date, document, or verifiable commitment."
            : "Add one verifiable anchor (date, metric, log, or concrete milestone) to close the follow-up escape valve.",
        },
      ];

      const passed = checks.filter((c) => c.pass).length;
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
      spState.roundIdx = (spState.roundIdx + 1) % p.rounds.length;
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
      spState.roundIdx = 0;
      if (responseInput) responseInput.value = "";
      stopAnswerClock();
      resetInterruptionState();
      renderPersonaBar();
      renderSavedCustomScenarios();
      renderSparringPrompt();
      customForm.reset();
      if (customDetails) customDetails.open = false;
      toast(`Saved & launched custom scenario "${label}".`);
    });

    updateInitialSttStatus();
    renderPersonaBar();
    renderSavedCustomScenarios();
    renderSparringPrompt();
  }

  // Boot
  renderDiagnosticControls();
  renderDiagnosticPlan();
  renderLibraryControls();
  initPracticeLab();
  initSparringArena();
  initListenerCheck();
  initFullTalkRehearsal();
  renderMissionsAndSprint();
  renderAdaptiveQueue();
  renderValidationWorkbench();
  renderLedger();
  registerServiceWorker();
})();
