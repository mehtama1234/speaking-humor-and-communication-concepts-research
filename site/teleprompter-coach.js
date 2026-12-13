(function (root, factory) {
  const api = factory();
  if (typeof window !== "undefined") {
    window.TeleprompterCoach = api;
    window.TeleprompterCoachEngine = api;
  }
  if (typeof module !== "undefined" && module.exports) {
    module.exports = api;
  }
})(typeof globalThis !== "undefined" ? globalThis : this, function () {
  "use strict";

  const EPISTEMIC_STATUS = "provisional";
  const PROMOTED_JOBS = 0;
  const TOTAL_JOBS = 18;

  const CLAIM_BOUNDARY =
    "Provisional 100% client-side teleprompter & stage coach (0/18 communication jobs promoted). Arena WPM target bands are provisional descriptive corpus IQR ranges measuring pacing and cadence only — never validated confidence, charisma, or persuasion scores.";

  const WPM_MIN = 80;
  const WPM_MAX = 240;
  const WPM_DEFAULT = 148;
  const WPM_STEP = 5;

  const FONT_SIZE_MIN = 18;
  const FONT_SIZE_MAX = 56;
  const FONT_SIZE_DEFAULT = 28;

  const DEFAULT_PAUSE_SEC = 1.5;
  const EYE_CONTACT_BEAT_SEC = 0.5;

  const CANONICAL_ARENA_ORDER = [
    "courtroom_cross_exam",
    "motivational_keynote",
    "executive_qa",
    "standup_storytelling",
  ];

  const CUE_DEFINITIONS = {
    pause: {
      id: "pause",
      token: "[PAUSE]",
      label: "PAUSE",
      className: "tp-cue tp-cue-pause",
      description: "Deliberate silent beat (default 1.5s, or [PAUSE 2s] for explicit seconds).",
      defaultPauseSec: DEFAULT_PAUSE_SEC,
    },
    volume: {
      id: "volume",
      token: "[DROP VOLUME]",
      label: "DROP VOLUME",
      className: "tp-cue tp-cue-volume",
      description: "Lower vocal intensity to pull the room in on a pivotal point.",
      defaultPauseSec: 0,
    },
    slow: {
      id: "slow",
      token: "[SLOW DOWN]",
      label: "SLOW DOWN",
      className: "tp-cue tp-cue-slow",
      description: "Reduce pacing deliberately for a key number, boundary, or transition.",
      defaultPauseSec: 0,
    },
    eye: {
      id: "eye",
      token: "[HOLD EYE CONTACT]",
      label: "HOLD EYE CONTACT",
      className: "tp-cue tp-cue-eye",
      description: "Hold gaze with a single listener before advancing to the next beat.",
      defaultPauseSec: EYE_CONTACT_BEAT_SEC,
    },
  };

  const SAMPLE_SCRIPT = [
    "[HOLD EYE CONTACT] Three minutes ago, you asked whether this plan survives a real delay. Here is the direct answer first: yes, if we cut scope by 20% in week one instead of week six.",
    "[PAUSE 2s]",
    "[SLOW DOWN] Across our last four releases, 78% of late slips came from two unbudgeted handoffs — not from engineering speed.",
    "[DROP VOLUME] If we keep both handoffs hidden inside the same milestone, we will repeat the exact same slip in Q3.",
    "[PAUSE]",
    "So here is the boundary I am asking you to approve today: lock the core three deliverables now, review the dependency ledger on Friday at 2:00 PM, and hold every secondary feature until the core clears its gate.",
    "[HOLD EYE CONTACT] [PAUSE 2s] What is the single risk in that sequence you want to test first?",
  ].join("\n\n");

  function clamp(num, minVal, maxVal) {
    const n = Number(num);
    if (!Number.isFinite(n)) return minVal;
    return Math.min(maxVal, Math.max(minVal, n));
  }

  function escapeHtml(text) {
    return String(text == null ? "" : text)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function getSampleScript() {
    return SAMPLE_SCRIPT;
  }

  function extractCues(rawText) {
    const text = String(rawText || "");
    const cues = [];
    const cueRegex =
      /\[(PAUSE(?:\s+(\d+(?:\.\d+)?)\s*s?)?|DROP\s+VOLUME|SLOW\s+DOWN|HOLD\s+EYE\s+CONTACT)\]/gi;
    let match;
    while ((match = cueRegex.exec(text)) !== null) {
      const inner = match[1].trim();
      const upper = inner.toUpperCase();
      if (upper.startsWith("PAUSE")) {
        const parsedSec = match[2] != null ? clamp(parseFloat(match[2]), 0.2, 15) : DEFAULT_PAUSE_SEC;
        cues.push({
          type: "pause",
          raw: match[0],
          seconds: parsedSec,
          index: match.index,
        });
      } else if (upper.startsWith("DROP")) {
        cues.push({
          type: "volume",
          raw: match[0],
          seconds: 0,
          index: match.index,
        });
      } else if (upper.startsWith("SLOW")) {
        cues.push({
          type: "slow",
          raw: match[0],
          seconds: 0,
          index: match.index,
        });
      } else if (upper.startsWith("HOLD")) {
        cues.push({
          type: "eye",
          raw: match[0],
          seconds: EYE_CONTACT_BEAT_SEC,
          index: match.index,
        });
      }
    }
    return cues;
  }

  function countWords(rawText) {
    const text = String(rawText || "");
    if (!text.trim()) return 0;
    const withoutCues = text
      .replace(
        /\[(PAUSE(?:\s+\d+(?:\.\d+)?\s*s?)?|DROP\s+VOLUME|SLOW\s+DOWN|HOLD\s+EYE\s+CONTACT)\]/gi,
        " "
      )
      .replace(/\[[^\]]{1,40}\]/g, " ");
    const tokens = withoutCues.trim().split(/\s+/).filter(Boolean);
    return tokens.length;
  }

  function estimateDurationSeconds(rawText, wpm) {
    const words = countWords(rawText);
    const cues = extractCues(rawText);
    if (words === 0 && cues.length === 0) return 0;
    const safeWpm = clamp(wpm == null ? WPM_DEFAULT : wpm, WPM_MIN, WPM_MAX);
    const spokenSec = (words / safeWpm) * 60;
    const pauseSec = cues.reduce((sum, cue) => sum + (Number(cue.seconds) || 0), 0);
    return Number((spokenSec + pauseSec).toFixed(1));
  }

  function formatTime(seconds) {
    const total = Math.max(0, Math.round(Number(seconds) || 0));
    const mins = Math.floor(total / 60);
    const secs = total % 60;
    return `${mins}:${secs < 10 ? "0" : ""}${secs}`;
  }

  function renderHighlightedScriptHtml(rawText) {
    const raw = String(rawText || "").trim();
    if (!raw) {
      return '<p class="tp-empty-hint">Load your Talk Outline, War-Room Brief, sample script, or paste text to begin pacing rehearsal.</p>';
    }

    // XSS safety: escape ALL HTML special characters BEFORE replacing cue tokens.
    const escaped = escapeHtml(raw);
    const paragraphs = escaped
      .split(/\r?\n\s*\r?\n/)
      .map((p) => p.trim())
      .filter(Boolean);

    const htmlParagraphs = paragraphs.map((para) => {
      let highlighted = para.replace(/\r?\n/g, "<br>");

      highlighted = highlighted.replace(
        /\[PAUSE(?:\s+(\d+(?:\.\d+)?)\s*s?)?\]/gi,
        function (_, sec) {
          const label = sec ? `PAUSE ${sec}s` : "PAUSE";
          return `<mark class="tp-cue tp-cue-pause" data-cue="pause">${label}</mark>`;
        }
      );

      highlighted = highlighted.replace(/\[DROP\s+VOLUME\]/gi, function () {
        return '<mark class="tp-cue tp-cue-volume" data-cue="volume">DROP VOLUME</mark>';
      });

      highlighted = highlighted.replace(/\[SLOW\s+DOWN\]/gi, function () {
        return '<mark class="tp-cue tp-cue-slow" data-cue="slow">SLOW DOWN</mark>';
      });

      highlighted = highlighted.replace(/\[HOLD\s+EYE\s+CONTACT\]/gi, function () {
        return '<mark class="tp-cue tp-cue-eye" data-cue="eye">HOLD EYE CONTACT</mark>';
      });

      return `<p class="tp-paragraph">${highlighted}</p>`;
    });

    return htmlParagraphs.join("\n");
  }

  function formatTalkOutline(talkOutline) {
    if (!talkOutline || typeof talkOutline !== "object") return "";
    const title = String(talkOutline.title || "").trim();
    const audience = String(talkOutline.audience || "").trim();
    const beats = Array.isArray(talkOutline.beats) ? talkOutline.beats : [];

    if (!title && !audience && beats.length === 0) return "";

    const blocks = [];
    if (title || audience) {
      const headerParts = [];
      if (title) headerParts.push(title);
      if (audience) headerParts.push(`Room: ${audience}`);
      blocks.push(`[HOLD EYE CONTACT] ${headerParts.join(" — ")}\n[PAUSE]`);
    }

    beats.forEach((beat, idx) => {
      if (!beat || typeof beat !== "object") return;
      const label = String(beat.label || `Beat ${idx + 1}`).trim();
      const note = String(beat.note || "").trim();
      const hint = String(beat.promptHint || "").trim();
      const body = note || hint;

      const lines = [];
      if (body) {
        lines.push(`${label}: ${body}`);
      } else {
        lines.push(`${label}.`);
      }

      if (idx < beats.length - 1) {
        lines.push("[PAUSE]");
      } else {
        lines.push("[HOLD EYE CONTACT] [PAUSE]");
      }
      blocks.push(lines.join("\n"));
    });

    return blocks.join("\n\n").trim();
  }

  function formatWarRoomBrief(brief) {
    if (!brief || typeof brief !== "object") return "";
    const eventLabel = String(brief.event_label || brief.arena_label || "").trim();
    const audience = String(brief.audience || "").trim();
    const topicStakes = String(brief.topic_stakes || "").trim();
    const openingBeats = Array.isArray(brief.opening_beats) ? brief.opening_beats : [];
    const expectedTraps = Array.isArray(brief.expected_traps) ? brief.expected_traps : [];
    const cadence = brief.cadence_guidance && typeof brief.cadence_guidance === "object"
      ? brief.cadence_guidance
      : null;

    if (!eventLabel && openingBeats.length === 0 && expectedTraps.length === 0) return "";

    const blocks = [];

    if (eventLabel || audience || topicStakes) {
      const introBits = [];
      if (eventLabel) introBits.push(eventLabel);
      if (audience) introBits.push(`Audience: ${audience}`);
      if (topicStakes) introBits.push(`Stakes: ${topicStakes}`);
      blocks.push(`[HOLD EYE CONTACT] ${introBits.join(" — ")}\n[PAUSE]`);
    }

    if (cadence && (cadence.wpm_band || cadence.pause_cadence)) {
      const cadenceBits = [];
      if (cadence.wpm_band) cadenceBits.push(`Target pace: ${cadence.wpm_band}`);
      if (cadence.pause_cadence) cadenceBits.push(cadence.pause_cadence);
      blocks.push(`[SLOW DOWN] ${cadenceBits.join(" · ")}\n[PAUSE]`);
    }

    openingBeats.forEach((beat, idx) => {
      if (!beat || typeof beat !== "object") return;
      const beatName = String(beat.beat_name || `Opening Beat ${beat.beat_number || idx + 1}`).trim();
      const scriptCue = String(beat.script_cue || "").trim();
      const deliveryCue = String(beat.delivery_cue || "").trim();

      const lines = [];
      if (scriptCue) {
        lines.push(`${beatName}: ${scriptCue}`);
      } else {
        lines.push(`${beatName}.`);
      }

      const needsVolumeDrop = /drop|lower|quiet|soft|calm/i.test(deliveryCue);
      const needsSlow = /slow|deliberate|measured/i.test(deliveryCue);
      const cueLine = [];
      if (needsVolumeDrop) cueLine.push("[DROP VOLUME]");
      if (needsSlow) cueLine.push("[SLOW DOWN]");
      cueLine.push("[PAUSE]");
      lines.push(cueLine.join(" "));
      blocks.push(lines.join("\n"));
    });

    expectedTraps.forEach((trap, idx) => {
      if (!trap || typeof trap !== "object") return;
      const trapName = String(trap.trap_name || `Expected Trap ${idx + 1}`).trim();
      const prompt = String(trap.attacker_pattern || trap.prompt || "").trim();
      const trackA = String(trap.track_a_script || trap.track_a_counter || "").trim();
      const trackB = String(trap.track_b_script || trap.track_b_counter || "").trim();
      const twoTrack = String(trap.two_track_counter || "").trim();

      const lines = [];
      lines.push(`[DROP VOLUME] Pivot for ${trapName}${prompt ? ` (${prompt})` : ""}:`);
      if (twoTrack) {
        lines.push(twoTrack);
      } else {
        if (trackA) lines.push(trackA);
        if (trackB) lines.push(trackB);
      }
      lines.push("[PAUSE]");
      blocks.push(lines.join("\n"));
    });

    return blocks.join("\n\n").trim();
  }

  function getWpmPresets(studioData) {
    let rawBands =
      studioData &&
      studioData.prosody_timing_atlas &&
      Array.isArray(studioData.prosody_timing_atlas.arena_target_bands)
        ? studioData.prosody_timing_atlas.arena_target_bands
        : null;

    if (
      (!rawBands || rawBands.length === 0) &&
      typeof window !== "undefined" &&
      window.AcousticMirror &&
      typeof window.AcousticMirror.getArenaTargetBands === "function"
    ) {
      rawBands = window.AcousticMirror.getArenaTargetBands(studioData);
    }

    if (
      (!rawBands || rawBands.length === 0) &&
      typeof window !== "undefined" &&
      window.SPEAKING_STUDIO_DATA &&
      window.SPEAKING_STUDIO_DATA.prosody_timing_atlas &&
      Array.isArray(window.SPEAKING_STUDIO_DATA.prosody_timing_atlas.arena_target_bands)
    ) {
      rawBands = window.SPEAKING_STUDIO_DATA.prosody_timing_atlas.arena_target_bands;
    }

    if (!Array.isArray(rawBands)) return [];

    const byId = new Map();
    rawBands.forEach((band) => {
      if (!band || !band.arena_id || !band.wpm_band) return;
      const p25 = Number(band.wpm_band.p25);
      const p50 = Number(band.wpm_band.p50);
      const p75 = Number(band.wpm_band.p75);
      if (!Number.isFinite(p25) || !Number.isFinite(p50) || !Number.isFinite(p75)) return;

      byId.set(band.arena_id, {
        arena_id: String(band.arena_id),
        label: String(band.label || band.arena_id),
        source_summary: String(band.source_summary || ""),
        transcript_count: Number(band.transcript_count) || 0,
        p25: p25,
        p50: p50,
        p75: p75,
        default_wpm: clamp(Math.round(p50), WPM_MIN, WPM_MAX),
        wpm_band: {
          n: band.wpm_band.n != null ? Number(band.wpm_band.n) : null,
          p25: p25,
          p50: p50,
          p75: p75,
          unit: band.wpm_band.unit || "WPM",
        },
        epistemic_status: EPISTEMIC_STATUS,
        promoted_jobs: PROMOTED_JOBS,
        total_jobs: TOTAL_JOBS,
        iqr_pill: `${Math.round(p25)}–${Math.round(p75)} WPM · Provisional · ${PROMOTED_JOBS}/${TOTAL_JOBS} promoted`,
      });
    });

    const ordered = [];
    CANONICAL_ARENA_ORDER.forEach((id) => {
      if (byId.has(id)) {
        ordered.push(byId.get(id));
        byId.delete(id);
      }
    });
    byId.forEach((preset) => ordered.push(preset));
    return ordered;
  }

  function isEditableElement(target) {
    if (!target || typeof target !== "object") return false;
    const tag = String(target.tagName || "").toUpperCase();
    if (tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT") return true;
    if (target.isContentEditable) return true;
    if (typeof target.closest === "function" && target.closest('[contenteditable="true"]')) {
      return true;
    }
    return false;
  }

  function isContainerVisible(el) {
    if (!el || typeof el !== "object") return false;
    if (el.isConnected === false) return false;
    if (el.hidden) return false;
    if (typeof el.closest === "function" && el.closest("[hidden]")) return false;
    if (typeof window !== "undefined" && typeof window.getComputedStyle === "function") {
      let cur = el;
      while (cur && cur.nodeType === 1) {
        const style = window.getComputedStyle(cur);
        if (style.display === "none" || style.visibility === "hidden") return false;
        cur = cur.parentElement;
      }
    }
    return true;
  }

  function buildPanelMarkup(presets) {
    const presetOptions = presets
      .map(
        (p) =>
          `<option value="${escapeHtml(p.arena_id)}">${escapeHtml(p.label)} (${Math.round(p.p50)} WPM median)</option>`
      )
      .join("");

    return `
      <div class="tp-coach-shell" data-tp-root="true">
        <div class="tp-header-row" style="display:flex; justify-content:space-between; align-items:flex-start; gap:12px; flex-wrap:wrap; margin-bottom:12px">
          <div>
            <p class="eyebrow" style="margin-bottom:4px">Campaign 6 · Live Teleprompter &amp; Stage Coach</p>
            <h3 style="margin:0">Rehearse at Prosody Atlas WPM cadence with visual stage cues</h3>
          </div>
          <span class="badge badge-provisional">Provisional · Pacing Only · 0/18 Promoted</span>
        </div>

        <div class="tp-source-bar btn-row" role="group" aria-label="Teleprompter script source" style="margin-bottom:12px">
          <button class="btn btn-sm" type="button" id="tp-src-talk" data-tp-source="talk_outline">Talk Outline</button>
          <button class="btn btn-sm" type="button" id="tp-src-brief" data-tp-source="war_room">War-Room Brief</button>
          <button class="btn btn-sm" type="button" id="tp-src-paste" data-tp-source="paste">Pasted Text</button>
          <button class="btn btn-sm" type="button" id="tp-btn-sample" data-tp-source="sample">Load Sample Script</button>
          <span class="badge badge-neutral" id="tp-source-badge" style="margin-left:auto">Source: Sample Script</span>
        </div>

        <div class="tp-controls-grid" style="display:grid; grid-template-columns:repeat(auto-fit, minmax(210px, 1fr)); gap:12px; margin-bottom:12px">
          <div class="field" style="margin:0">
            <label for="tp-arena-select">Arena WPM Calibration (Prosody Atlas)</label>
            <select class="text-input" id="tp-arena-select" style="width:100%">
              ${presetOptions}
              <option value="custom">Custom Pace (Manual Slider)</option>
            </select>
            <div id="tp-iqr-pill" class="tp-iqr-pill" style="margin-top:6px; font-size:0.8rem; color:var(--ink-soft)"></div>
          </div>

          <div class="field" style="margin:0">
            <label for="tp-wpm-slider">Scroll Speed: <strong id="tp-wpm-readout">${WPM_DEFAULT} WPM</strong></label>
            <input id="tp-wpm-slider" type="range" min="${WPM_MIN}" max="${WPM_MAX}" step="1" value="${WPM_DEFAULT}" style="width:100%" />
            <div style="font-size:0.78rem; color:var(--ink-muted)">Keys: &uarr;/+ (+5 WPM), &darr;/- (-5 WPM)</div>
          </div>

          <div class="field" style="margin:0">
            <label for="tp-font-slider">Stage Font Size: <strong id="tp-font-readout">${FONT_SIZE_DEFAULT}px</strong></label>
            <input id="tp-font-slider" type="range" min="${FONT_SIZE_MIN}" max="${FONT_SIZE_MAX}" step="2" value="${FONT_SIZE_DEFAULT}" style="width:100%" />
            <div style="font-size:0.78rem; color:var(--ink-muted)">Keys: Space (Play/Pause), M (Mirror), R (Reset)</div>
          </div>
        </div>

        <div class="tp-transport-row btn-row" style="align-items:center; margin-bottom:10px">
          <button class="btn btn-primary btn-sm" type="button" id="tp-btn-play" aria-pressed="false">Play</button>
          <button class="btn btn-sm" type="button" id="tp-btn-reset">Reset to Top</button>
          <button class="btn btn-sm" type="button" id="tp-btn-mirror" aria-pressed="false">Mirror Mode: Off</button>
          <button class="btn btn-sm" type="button" id="tp-btn-toggle-editor" aria-expanded="false">Edit Script Text</button>
          <span id="tp-time-readout" class="tp-time-readout" style="margin-left:auto; font-variant-numeric:tabular-nums; font-weight:600; font-size:0.88rem">0:00 / 0:00 · 0%</span>
        </div>

        <div class="tp-progress-track" aria-hidden="true" style="height:6px; border-radius:999px; background:rgba(120,120,130,0.2); overflow:hidden; margin-bottom:10px">
          <div id="tp-progress-fill" class="tp-progress-fill" style="height:100%; width:0%; transition:width 0.12s linear"></div>
        </div>

        <div class="tp-meta-bar" style="display:flex; justify-content:space-between; align-items:center; gap:8px; flex-wrap:wrap; font-size:0.8rem; color:var(--ink-soft); margin-bottom:10px">
          <span id="tp-word-count">0 spoken words · 0 cues</span>
          <span class="tp-cue-legend">
            Cues:
            <mark class="tp-cue tp-cue-pause">PAUSE</mark>
            <mark class="tp-cue tp-cue-volume">DROP VOLUME</mark>
            <mark class="tp-cue tp-cue-slow">SLOW DOWN</mark>
            <mark class="tp-cue tp-cue-eye">HOLD EYE CONTACT</mark>
          </span>
        </div>

        <div id="tp-editor-wrap" hidden style="margin-bottom:12px">
          <label for="tp-script-input" style="display:block; font-size:0.84rem; font-weight:600; margin-bottom:4px">
            Script Text (supports [PAUSE], [PAUSE 2s], [DROP VOLUME], [SLOW DOWN], [HOLD EYE CONTACT])
          </label>
          <textarea
            id="tp-script-input"
            class="text-input"
            rows="6"
            style="width:100%"
            placeholder="Paste your talk script here with optional [PAUSE] or [DROP VOLUME] cues..."
          ></textarea>
        </div>

        <div class="tp-stage-frame" style="position:relative">
          <div class="tp-reading-guide" aria-hidden="true"></div>
          <div
            id="tp-viewport"
            class="tp-viewport"
            tabindex="0"
            role="region"
            aria-label="Teleprompter script viewport"
            style="font-size:${FONT_SIZE_DEFAULT}px"
          >
            <div id="tp-script-display" class="tp-script-display"></div>
          </div>
        </div>

        <p class="tp-epistemic-note" style="margin:10px 0 0; font-size:0.78rem; color:var(--ink-muted)">
          ${escapeHtml(CLAIM_BOUNDARY)}
        </p>
      </div>
    `;
  }

  function mount(containerOrSelector, deps) {
    const opts = deps && typeof deps === "object" ? deps : {};
    let container = containerOrSelector;
    if (typeof containerOrSelector === "string" && typeof document !== "undefined") {
      container = document.querySelector(containerOrSelector);
    }
    if (!container || typeof container !== "object") {
      throw new Error("TeleprompterCoach.mount requires a valid DOM container element.");
    }

    const presets = getWpmPresets(opts.studioData);
    const defaultPreset =
      presets.find((p) => p.arena_id === "motivational_keynote") || presets[0] || null;

    if (!container.querySelector("#tp-viewport")) {
      container.innerHTML = buildPanelMarkup(presets);
    }

    const els = {
      arenaSelect: container.querySelector("#tp-arena-select"),
      iqrPill: container.querySelector("#tp-iqr-pill"),
      wpmSlider: container.querySelector("#tp-wpm-slider"),
      wpmReadout: container.querySelector("#tp-wpm-readout"),
      fontSlider: container.querySelector("#tp-font-slider"),
      fontReadout: container.querySelector("#tp-font-readout"),
      btnPlay: container.querySelector("#tp-btn-play"),
      btnReset: container.querySelector("#tp-btn-reset"),
      btnMirror: container.querySelector("#tp-btn-mirror"),
      btnToggleEditor: container.querySelector("#tp-btn-toggle-editor"),
      editorWrap: container.querySelector("#tp-editor-wrap"),
      scriptInput: container.querySelector("#tp-script-input"),
      viewport: container.querySelector("#tp-viewport"),
      scriptDisplay: container.querySelector("#tp-script-display"),
      timeReadout: container.querySelector("#tp-time-readout"),
      wordCount: container.querySelector("#tp-word-count"),
      progressFill: container.querySelector("#tp-progress-fill"),
      sourceBadge: container.querySelector("#tp-source-badge"),
      sourceButtons: Array.from(container.querySelectorAll("[data-tp-source]")),
    };

    const state = {
      sourceType: "sample",
      sourceLabel: "Sample Script",
      rawText: "",
      arenaId: defaultPreset ? defaultPreset.arena_id : "custom",
      wpm: defaultPreset ? defaultPreset.default_wpm : WPM_DEFAULT,
      fontSize: FONT_SIZE_DEFAULT,
      mirrorMode: false,
      isPlaying: false,
      scrollPos: 0,
      elapsedSec: 0,
      wordCount: 0,
      cueCount: 0,
      estimatedDurationSec: 0,
      rafId: null,
      lastFrameTs: null,
    };

    function notifyStatus(msg) {
      if (typeof opts.onStatus === "function" && msg) {
        opts.onStatus(msg);
      }
    }

    function getPresetById(arenaId) {
      return presets.find((p) => p.arena_id === arenaId) || null;
    }

    function updateIqrPill() {
      if (!els.iqrPill) return;
      const preset = getPresetById(state.arenaId);
      if (preset) {
        els.iqrPill.textContent = `${preset.iqr_pill} (median ${Math.round(preset.p50)} WPM)`;
      } else {
        els.iqrPill.textContent = `Custom pace · Provisional · ${PROMOTED_JOBS}/${TOTAL_JOBS} promoted`;
      }
    }

    function updateReadouts() {
      const total = state.estimatedDurationSec;
      const maxScroll = els.viewport
        ? Math.max(0, els.viewport.scrollHeight - els.viewport.clientHeight)
        : 0;
      let pct = 0;
      if (maxScroll > 0) {
        pct = clamp(Math.round((state.scrollPos / maxScroll) * 100), 0, 100);
      } else if (total > 0) {
        pct = clamp(Math.round((state.elapsedSec / total) * 100), 0, 100);
      }

      if (els.timeReadout) {
        const remaining = Math.max(0, total - state.elapsedSec);
        els.timeReadout.textContent = `${formatTime(state.elapsedSec)} / ${formatTime(total)} (-${formatTime(remaining)}) · ${pct}%`;
      }
      if (els.progressFill) {
        els.progressFill.style.width = `${pct}%`;
      }
      if (els.wordCount) {
        els.wordCount.textContent = `${state.wordCount} spoken word${state.wordCount === 1 ? "" : "s"} · ${state.cueCount} cue${state.cueCount === 1 ? "" : "s"}`;
      }
      if (els.wpmReadout) {
        els.wpmReadout.textContent = `${state.wpm} WPM`;
      }
      if (els.wpmSlider && String(els.wpmSlider.value) !== String(state.wpm)) {
        els.wpmSlider.value = String(state.wpm);
      }
      if (els.fontReadout) {
        els.fontReadout.textContent = `${state.fontSize}px`;
      }
      if (els.fontSlider && String(els.fontSlider.value) !== String(state.fontSize)) {
        els.fontSlider.value = String(state.fontSize);
      }
      if (els.btnPlay) {
        els.btnPlay.textContent = state.isPlaying ? "Pause" : "Play";
        els.btnPlay.setAttribute("aria-pressed", state.isPlaying ? "true" : "false");
      }
      if (els.btnMirror) {
        els.btnMirror.textContent = state.mirrorMode ? "Mirror Mode: On" : "Mirror Mode: Off";
        els.btnMirror.setAttribute("aria-pressed", state.mirrorMode ? "true" : "false");
      }
      if (els.sourceBadge) {
        els.sourceBadge.textContent = `Source: ${state.sourceLabel}`;
      }
      els.sourceButtons.forEach((btn) => {
        const isActive = btn.getAttribute("data-tp-source") === state.sourceType;
        btn.classList.toggle("btn-primary", isActive);
      });
    }

    function renderScript() {
      state.wordCount = countWords(state.rawText);
      state.cueCount = extractCues(state.rawText).length;
      state.estimatedDurationSec = estimateDurationSeconds(state.rawText, state.wpm);

      if (els.scriptDisplay) {
        els.scriptDisplay.innerHTML = renderHighlightedScriptHtml(state.rawText);
      }
      if (els.scriptInput && els.scriptInput.value !== state.rawText) {
        els.scriptInput.value = state.rawText;
      }
      updateReadouts();
    }

    function stopLoop() {
      if (state.rafId != null && typeof cancelAnimationFrame === "function") {
        cancelAnimationFrame(state.rafId);
      }
      state.rafId = null;
      state.lastFrameTs = null;
    }

    function pause() {
      if (!state.isPlaying) return;
      state.isPlaying = false;
      stopLoop();
      updateReadouts();
    }

    function stepFrame(ts) {
      if (!state.isPlaying) return;
      if (state.lastFrameTs == null) {
        state.lastFrameTs = ts;
      }
      const dt = Math.min(0.1, Math.max(0, (ts - state.lastFrameTs) / 1000));
      state.lastFrameTs = ts;

      const totalDuration = Math.max(1, state.estimatedDurationSec);
      const maxScroll = els.viewport
        ? Math.max(0, els.viewport.scrollHeight - els.viewport.clientHeight)
        : 0;

      state.elapsedSec = Math.min(totalDuration, state.elapsedSec + dt);

      if (maxScroll > 0) {
        const pxPerSec = maxScroll / totalDuration;
        state.scrollPos = Math.min(maxScroll, state.scrollPos + pxPerSec * dt);
        if (els.viewport) {
          els.viewport.scrollTop = state.scrollPos;
        }
        if (state.scrollPos >= maxScroll) {
          state.isPlaying = false;
          stopLoop();
          updateReadouts();
          return;
        }
      } else if (state.elapsedSec >= totalDuration) {
        state.isPlaying = false;
        stopLoop();
        updateReadouts();
        return;
      }

      updateReadouts();
      if (typeof requestAnimationFrame === "function") {
        state.rafId = requestAnimationFrame(stepFrame);
      }
    }

    function play() {
      if (state.isPlaying) return;
      if (!state.rawText.trim()) {
        notifyStatus("Load or paste a script before starting the teleprompter.");
        return;
      }
      const maxScroll = els.viewport
        ? Math.max(0, els.viewport.scrollHeight - els.viewport.clientHeight)
        : 0;
      if ((maxScroll > 0 && state.scrollPos >= maxScroll) ||
          (maxScroll === 0 && state.elapsedSec >= state.estimatedDurationSec)) {
        state.scrollPos = 0;
        state.elapsedSec = 0;
        if (els.viewport) els.viewport.scrollTop = 0;
      }
      state.isPlaying = true;
      state.lastFrameTs = null;
      updateReadouts();
      if (typeof requestAnimationFrame === "function") {
        state.rafId = requestAnimationFrame(stepFrame);
      }
    }

    function togglePlay() {
      if (state.isPlaying) pause();
      else play();
    }

    function reset() {
      pause();
      state.scrollPos = 0;
      state.elapsedSec = 0;
      if (els.viewport) {
        els.viewport.scrollTop = 0;
      }
      updateReadouts();
    }

    function setWpm(nextWpm, keepArenaSelection) {
      const clamped = clamp(Math.round(Number(nextWpm)), WPM_MIN, WPM_MAX);
      state.wpm = clamped;
      if (!keepArenaSelection) {
        state.arenaId = "custom";
        if (els.arenaSelect) els.arenaSelect.value = "custom";
      }
      state.estimatedDurationSec = estimateDurationSeconds(state.rawText, state.wpm);
      updateIqrPill();
      updateReadouts();
    }

    function adjustWpm(delta) {
      setWpm(state.wpm + Number(delta || 0), false);
    }

    function selectArenaPreset(arenaId) {
      const preset = getPresetById(arenaId);
      if (preset) {
        state.arenaId = preset.arena_id;
        if (els.arenaSelect) els.arenaSelect.value = preset.arena_id;
        setWpm(preset.default_wpm, true);
      } else {
        state.arenaId = "custom";
        if (els.arenaSelect) els.arenaSelect.value = "custom";
        updateIqrPill();
        updateReadouts();
      }
    }

    function setFontSize(px) {
      state.fontSize = clamp(Math.round(Number(px)), FONT_SIZE_MIN, FONT_SIZE_MAX);
      if (els.viewport) {
        els.viewport.style.fontSize = `${state.fontSize}px`;
      }
      updateReadouts();
    }

    function toggleMirror(force) {
      state.mirrorMode = typeof force === "boolean" ? force : !state.mirrorMode;
      if (els.viewport) {
        els.viewport.classList.toggle("tp-mirrored", state.mirrorMode);
        els.viewport.style.transform = state.mirrorMode ? "scaleX(-1)" : "";
      }
      updateReadouts();
    }

    function setEditorVisible(visible) {
      if (!els.editorWrap) return;
      els.editorWrap.hidden = !visible;
      if (els.btnToggleEditor) {
        els.btnToggleEditor.setAttribute("aria-expanded", visible ? "true" : "false");
        els.btnToggleEditor.textContent = visible ? "Hide Script Text" : "Edit Script Text";
      }
    }

    function loadExternalScript(sourceType, textOrObj, meta) {
      const info = meta && typeof meta === "object" ? meta : {};
      let resolvedText = "";
      let label = info.label || "";

      if (sourceType === "talk_outline") {
        resolvedText =
          typeof textOrObj === "string" ? textOrObj : formatTalkOutline(textOrObj);
        label = label || "Talk Outline";
      } else if (sourceType === "war_room") {
        resolvedText =
          typeof textOrObj === "string" ? textOrObj : formatWarRoomBrief(textOrObj);
        label = label || "War-Room Brief";
      } else if (sourceType === "sample") {
        resolvedText = typeof textOrObj === "string" && textOrObj.trim() ? textOrObj : getSampleScript();
        label = label || "Sample Script";
      } else {
        resolvedText = String(textOrObj == null ? "" : textOrObj);
        label = label || "Pasted Text";
      }

      state.sourceType = sourceType || "paste";
      state.sourceLabel = label;
      state.rawText = resolvedText;

      if (info.arenaId) {
        selectArenaPreset(info.arenaId);
      }

      reset();
      renderScript();
      if (sourceType === "paste") {
        setEditorVisible(true);
      }
      if (info.announce !== false) {
        notifyStatus(`Loaded ${label} into Live Teleprompter (${state.wordCount} words).`);
      }
      return getState();
    }

    function setSource(sourceType) {
      if (sourceType === "talk_outline") {
        const outline = typeof opts.getTalkOutline === "function" ? opts.getTalkOutline() : null;
        const formatted = formatTalkOutline(outline);
        if (!formatted) {
          notifyStatus("Talk Outline is currently empty — add beats in Talk Architect or paste text.");
          state.sourceType = "talk_outline";
          state.sourceLabel = "Talk Outline (empty)";
          state.rawText = "";
          reset();
          renderScript();
          return;
        }
        loadExternalScript("talk_outline", formatted, { label: "Talk Outline" });
      } else if (sourceType === "war_room") {
        const brief = typeof opts.getWarRoomBrief === "function" ? opts.getWarRoomBrief() : null;
        const formatted = formatWarRoomBrief(brief);
        if (!formatted) {
          notifyStatus("No War-Room Brief generated yet — build one in Diagnose or load the sample.");
          state.sourceType = "war_room";
          state.sourceLabel = "War-Room Brief (none)";
          state.rawText = "";
          reset();
          renderScript();
          return;
        }
        loadExternalScript("war_room", formatted, {
          label: brief && brief.event_label ? `War-Room: ${brief.event_label}` : "War-Room Brief",
          arenaId: brief && brief.arena_id ? brief.arena_id : undefined,
        });
      } else if (sourceType === "sample") {
        loadExternalScript("sample", getSampleScript(), { label: "Sample Script" });
      } else {
        state.sourceType = "paste";
        state.sourceLabel = "Pasted Text";
        setEditorVisible(true);
        if (els.scriptInput) {
          state.rawText = els.scriptInput.value;
          els.scriptInput.focus();
        }
        reset();
        renderScript();
      }
    }

    function getState() {
      const maxScroll = els.viewport
        ? Math.max(0, els.viewport.scrollHeight - els.viewport.clientHeight)
        : 0;
      const progressPct =
        maxScroll > 0
          ? clamp(Math.round((state.scrollPos / maxScroll) * 100), 0, 100)
          : state.estimatedDurationSec > 0
            ? clamp(Math.round((state.elapsedSec / state.estimatedDurationSec) * 100), 0, 100)
            : 0;
      return {
        sourceType: state.sourceType,
        sourceLabel: state.sourceLabel,
        arenaId: state.arenaId,
        wpm: state.wpm,
        fontSize: state.fontSize,
        mirrorMode: state.mirrorMode,
        isPlaying: state.isPlaying,
        wordCount: state.wordCount,
        cueCount: state.cueCount,
        estimatedDurationSec: state.estimatedDurationSec,
        elapsedSec: Number(state.elapsedSec.toFixed(1)),
        progressPct: progressPct,
        epistemic_status: EPISTEMIC_STATUS,
        promoted_jobs: PROMOTED_JOBS,
        total_jobs: TOTAL_JOBS,
      };
    }

    // Event bindings
    els.sourceButtons.forEach((btn) => {
      btn.addEventListener("click", () => {
        const src = btn.getAttribute("data-tp-source");
        if (src) setSource(src);
      });
    });

    if (els.arenaSelect) {
      els.arenaSelect.addEventListener("change", () => {
        selectArenaPreset(els.arenaSelect.value);
      });
    }

    if (els.wpmSlider) {
      els.wpmSlider.addEventListener("input", () => {
        setWpm(els.wpmSlider.value, false);
      });
    }

    if (els.fontSlider) {
      els.fontSlider.addEventListener("input", () => {
        setFontSize(els.fontSlider.value);
      });
    }

    if (els.btnPlay) {
      els.btnPlay.addEventListener("click", () => togglePlay());
    }

    if (els.btnReset) {
      els.btnReset.addEventListener("click", () => reset());
    }

    if (els.btnMirror) {
      els.btnMirror.addEventListener("click", () => toggleMirror());
    }

    if (els.btnToggleEditor) {
      els.btnToggleEditor.addEventListener("click", () => {
        setEditorVisible(Boolean(els.editorWrap && els.editorWrap.hidden));
      });
    }

    if (els.scriptInput) {
      els.scriptInput.addEventListener("input", () => {
        state.rawText = els.scriptInput.value;
        if (state.sourceType !== "paste") {
          state.sourceType = "paste";
          state.sourceLabel = "Edited Script";
        }
        renderScript();
      });
    }

    if (els.viewport) {
      els.viewport.addEventListener("scroll", () => {
        if (!state.isPlaying) {
          state.scrollPos = els.viewport.scrollTop;
          const maxScroll = Math.max(0, els.viewport.scrollHeight - els.viewport.clientHeight);
          if (maxScroll > 0 && state.estimatedDurationSec > 0) {
            state.elapsedSec = (state.scrollPos / maxScroll) * state.estimatedDurationSec;
          }
          updateReadouts();
        }
      });
    }

    function handleKeydown(event) {
      if (!event || event.defaultPrevented) return;
      if (event.ctrlKey || event.metaKey || event.altKey) return;
      if (isEditableElement(event.target)) return;
      if (!isContainerVisible(container)) return;

      const key = event.key;
      const code = event.code;

      if (code === "Space" || key === " ") {
        event.preventDefault();
        togglePlay();
      } else if (key === "ArrowUp" || key === "+" || key === "=") {
        event.preventDefault();
        adjustWpm(WPM_STEP);
      } else if (key === "ArrowDown" || key === "-" || key === "_") {
        event.preventDefault();
        adjustWpm(-WPM_STEP);
      } else if (key === "m" || key === "M") {
        event.preventDefault();
        toggleMirror();
      } else if (key === "r" || key === "R") {
        event.preventDefault();
        reset();
      }
    }

    if (typeof document !== "undefined") {
      document.addEventListener("keydown", handleKeydown);
    }

    function destroy() {
      stopLoop();
      if (typeof document !== "undefined") {
        document.removeEventListener("keydown", handleKeydown);
      }
    }

    // Initialize default arena preset & sample script
    if (defaultPreset) {
      selectArenaPreset(defaultPreset.arena_id);
    } else {
      updateIqrPill();
    }
    loadExternalScript("sample", getSampleScript(), {
      label: "Sample Script",
      announce: false,
    });

    return {
      play: play,
      pause: pause,
      togglePlay: togglePlay,
      reset: reset,
      setWpm: setWpm,
      adjustWpm: adjustWpm,
      selectArenaPreset: selectArenaPreset,
      setFontSize: setFontSize,
      toggleMirror: toggleMirror,
      setSource: setSource,
      loadExternalScript: loadExternalScript,
      getState: getState,
      destroy: destroy,
    };
  }

  function createController(options) {
    const opts = options && typeof options === "object" ? options : {};
    const container = opts.container || opts.containerEl;
    return mount(container, opts);
  }

  return {
    EPISTEMIC_STATUS: EPISTEMIC_STATUS,
    PROMOTED_JOBS: PROMOTED_JOBS,
    TOTAL_JOBS: TOTAL_JOBS,
    CLAIM_BOUNDARY: CLAIM_BOUNDARY,
    WPM_MIN: WPM_MIN,
    WPM_MAX: WPM_MAX,
    WPM_DEFAULT: WPM_DEFAULT,
    WPM_STEP: WPM_STEP,
    FONT_SIZE_MIN: FONT_SIZE_MIN,
    FONT_SIZE_MAX: FONT_SIZE_MAX,
    FONT_SIZE_DEFAULT: FONT_SIZE_DEFAULT,
    CUE_DEFINITIONS: CUE_DEFINITIONS,
    escapeHtml: escapeHtml,
    getSampleScript: getSampleScript,
    extractCues: extractCues,
    countWords: countWords,
    estimateDurationSeconds: estimateDurationSeconds,
    formatTime: formatTime,
    renderHighlightedScriptHtml: renderHighlightedScriptHtml,
    formatTalkOutline: formatTalkOutline,
    formatWarRoomBrief: formatWarRoomBrief,
    getWpmPresets: getWpmPresets,
    isEditableElement: isEditableElement,
    mount: mount,
    createController: createController,
  };
});
