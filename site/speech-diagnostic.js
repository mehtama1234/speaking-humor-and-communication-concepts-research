(function (root, factory) {
  const api = factory();
  if (typeof window !== "undefined") {
    window.SpeechDiagnosticEngine = api;
  }
  if (typeof module !== "undefined" && module.exports) {
    module.exports = api;
  }
})(typeof globalThis !== "undefined" ? globalThis : this, function () {
  "use strict";

  const CLAIM_BOUNDARY =
    "Provisional descriptive text diagnostic benchmarked against 585 local transcripts (0/18 communication jobs promoted). Measures lexical and structural markers only — not persuasion or outcome proof.";

  // Exact metric regexes mirrored from scripts/build_speaker_archetypes.py:146-185
  const HEDGE_RE =
    /\b(?:um|uh|basically|sort\s+of|kind\s+of|honestly|to\s+be\s+honest|i\s+guess|maybe|perhaps|probably|somewhat)\b/gi;
  const ANCHOR_RE =
    /(?:\b\d+(?:[.,]\d+)?%|\b(?:\d+(?:[.,]\d+)?|section|article|statute|amendment|page|record|exhibit|percent|million|billion|thousand|dollar|report|audit|study|data|evidence|january|february|march|april|may|june|july|august|september|october|november|december)\b)/gi;
  const WE_PRONOUN_RE = /\b(?:we|us|our|ours|ourselves)\b/gi;
  const I_PRONOUN_RE = /\b(?:i|me|my|mine|myself)\b/gi;
  const SENTENCE_SPLIT_RE = /[.!?]+/;

  const STORY_SCENE_RE =
    /\b(?:i\s+remember\s+when|i\s+was\s+sitting|i\s+walked\s+into|one\s+day|last\s+week|years\s+ago|at\s+the\s+moment|standing\s+in|i\s+looked\s+at)\b/gi;
  const HUMOR_BENIGN_RE =
    /\b(?:you\s+know\s+that\s+feeling|we\s+all\s+do\s+this|i'm\s+kidding|true\s+story|funny\s+thing|laughter|laugh|hilarious|joke|comedian|punchline|awkward)\b/gi;
  const EXEC_BLUF_RE =
    /\b(?:the\s+bottom\s+line|in\s+one\s+sentence|put\s+simply|here's\s+the\s+key|number\s+one|first\s+of\s+all|three\s+things|step\s+one|here's\s+what\s+you\s+say)\b/gi;
  const MORAL_ELEVATION_RE =
    /\b(?:freedom|liberty|justice|courage|generation|nation|democracy|dignity|hope|what\s+really\s+matters|more\s+importantly|together\s+we)\b/gi;

  // Adversarial regexes mirrored from scripts/analyze_adversarial_turns.py:36-61
  const HYPO_RE = /\b(?:suppose|what\s+if|imagine|assume|hypothetical|let's\s+say)\b/gi;
  const BINARY_LOCK_RE =
    /(?:\b(?:yes\s+or\s+no|isn't\s+it|aren't\s+you|did\s+you|do\s+you\s+agree|would\s+you\s+agree|can\s+a\s+state)\b|\b(?:correct|right)\?)/gi;
  const PREMISE_SEPARATION_RE =
    /\b(?:two\s+(?:things|separate|different|distinct)|distinction|respectfully|not\s+quite|that's\s+not|i\s+wouldn't\s+say|let\s+me\s+(?:clarify|separate)|on\s+the\s+one\s+hand|i\s+disagree\s+with\s+the\s+premise)\b/gi;
  const REFRAME_RE =
    /\b(?:not\s+a\s+question\s+of|rather\s+than|instead\s+of|distinction|two\s+(?:things|separate|different|distinct)|i\s+wouldn't\s+(?:call|characterize|say|agree)|disagree\s+with\s+the\s+premise|that's\s+not\s+(?:the\s+right|what|how)|the\s+real\s+(?:question|issue)|actually)\b/gi;

  const SAMPLE_SPEECHES = {
    executive_qa: {
      id: "executive_qa",
      label: "Rushed Executive Q&A",
      arena_id: "executive_qa",
      text: [
        "CFO: Are we going to miss the Q3 enterprise launch because of the authentication delays?",
        "",
        "Speaker: Well, honestly, I guess that is sort of a complicated situation because our teams have been working really hard on multiple parallel tracks and basically trying to balance reliability with all of the customer requests that came in over the last several weeks while also coordinating with partner engineering teams who have their own priorities and timelines. To be honest, maybe we could still hit parts of the original plan if everything goes smoothly, though probably there are somewhat tricky edge cases that might slow us down a little bit.",
        "",
        "CFO: So is the answer yes or no?",
        "",
        "Speaker: Right, so put simply, our current staging report shows 14% of SSO logins timing out under peak load. If we ship on July 12 without the patch, enterprise churn risk rises sharply. My recommendation is a 10-day delay to July 22 so we ship cleanly.",
      ].join("\n"),
    },
    motivational_keynote: {
      id: "motivational_keynote",
      label: "Rambling Keynote Draft",
      arena_id: "motivational_keynote",
      text: [
        "I am really glad to be here today and I guess I wanted to talk a little bit about leadership and why I think innovation is kind of important for everyone in this room. Honestly, I have been thinking a lot about my own journey and how basically when things get difficult in an organization, people sort of pull back into their silos and maybe stop taking risks because they are worried about looking wrong in front of their peers.",
        "",
        "When I look around at what organizations are dealing with right now, it seems like probably the biggest issue is that everyone has lots of meetings and slide decks and endless alignment discussions that never really lead to anyone changing what they actually do on Monday morning, and I think I have seen that happen over and over again whenever teams lose sight of why their work matters in the first place.",
        "",
        "Years ago, I was sitting in a hospital waiting room at 3 AM watching a nurse explain a complex diagnosis in four calm sentences. That moment taught me something simple. Clarity is courage. When we choose to speak plainly and stand by our standard, together we build a culture people can trust.",
      ].join("\n"),
    },
  };

  function countMatches(text, regex) {
    if (!text) return 0;
    const m = text.match(regex);
    return m ? m.length : 0;
  }

  function countChar(text, ch) {
    let n = 0;
    for (let i = 0; i < text.length; i++) {
      if (text[i] === ch) n++;
    }
    return n;
  }

  function roundTo(val, digits) {
    const f = Math.pow(10, digits);
    return Math.round(val * f) / f;
  }

  function median(nums) {
    if (!nums || nums.length === 0) return 0;
    const sorted = nums.slice().sort((a, b) => a - b);
    const mid = Math.floor(sorted.length / 2);
    if (sorted.length % 2 === 1) return sorted[mid];
    return (sorted[mid - 1] + sorted[mid]) / 2;
  }

  function splitWords(text) {
    const cleaned = String(text || "").trim();
    if (!cleaned) return [];
    return cleaned.split(/\s+/).filter(Boolean);
  }

  function analyzeSentences(text) {
    const rawParts = String(text || "").split(SENTENCE_SPLIT_RE);
    const lengths = [];
    let spikes = 0;
    let prevLen = 0;

    for (let i = 0; i < rawParts.length; i++) {
      const words = splitWords(rawParts[i]);
      const slen = words.length;
      if (slen < 2) continue;
      lengths.push(slen);
      if (prevLen >= 18 && slen >= 2 && slen <= 8) {
        spikes += 1;
      }
      prevLen = slen;
    }

    if (lengths.length === 0) {
      const totalWords = splitWords(text).length;
      if (totalWords > 0) lengths.push(totalWords);
    }

    return {
      sentence_count: lengths.length,
      lengths: lengths,
      median_sentence_words: roundTo(median(lengths), 1),
      compression_spikes: spikes,
    };
  }

  function computeBlufOpeningScore(text, words) {
    const openingWords = words.slice(0, 55);
    const openingText = openingWords.join(" ");
    const openingAnchors = countMatches(openingText, ANCHOR_RE);
    const openingHedges = countMatches(openingText, HEDGE_RE);
    const openingExecCues = countMatches(openingText, EXEC_BLUF_RE);
    const openingSentences = analyzeSentences(openingText);
    const firstSentenceLen = openingSentences.lengths[0] || openingWords.length;

    let score = 45;
    if (openingAnchors >= 1) score += 20;
    if (openingExecCues >= 1) score += 15;
    if (firstSentenceLen <= 18) score += 15;
    else if (firstSentenceLen >= 28) score -= 15;

    if (openingHedges === 0) score += 10;
    else if (openingHedges === 1) score -= 5;
    else if (openingHedges === 2) score -= 15;
    else score -= Math.min(35, openingHedges * 10);

    return Math.max(0, Math.min(100, Math.round(score)));
  }

  function computeOverallBenchmark(arenaSignatures) {
    if (!arenaSignatures || arenaSignatures.length === 0) {
      return {
        arena_id: "auto",
        label: "All 6 Arenas (585-Transcript Median)",
        median_sentence_words: 12.5,
        hedge_rate_per_1k: 4.02,
        anchor_rate_per_1k: 9.15,
        question_rate_per_1k: 6.81,
        frame_pivot_rate_per_1k: 1.36,
        compression_spikes_per_10k: 33.25,
        pronoun_we_ratio: 0.354,
      };
    }

    const keys = [
      "median_sentence_words",
      "hedge_rate_per_1k",
      "anchor_rate_per_1k",
      "question_rate_per_1k",
      "frame_pivot_rate_per_1k",
      "compression_spikes_per_10k",
      "pronoun_we_ratio",
    ];
    const row = {
      arena_id: "auto",
      label: "All 6 Arenas (585-Transcript Median)",
    };
    for (let i = 0; i < keys.length; i++) {
      const k = keys[i];
      const vals = arenaSignatures
        .map((a) => Number(a[k]))
        .filter((v) => Number.isFinite(v));
      row[k] = roundTo(median(vals), k === "pronoun_we_ratio" ? 3 : 2);
    }
    return row;
  }

  function formatDelta(diff, unit, digits) {
    const absVal = roundTo(Math.abs(diff), digits);
    if (absVal === 0) return "On benchmark";
    const sign = diff > 0 ? "+" : "-";
    return sign + absVal + (unit ? " " + unit : "") + " vs median";
  }

  function buildBenchmarks(metrics, benchmarkRow) {
    const bSent = Number(benchmarkRow.median_sentence_words) || 12.5;
    const bHedge = Number(benchmarkRow.hedge_rate_per_1k) || 4.0;
    const bAnchor = Number(benchmarkRow.anchor_rate_per_1k) || 9.0;
    const bQuestion = Number(benchmarkRow.question_rate_per_1k) || 6.5;
    const bPivot = Number(benchmarkRow.frame_pivot_rate_per_1k) || 1.3;
    const bWe = Number(benchmarkRow.pronoun_we_ratio) || 0.35;

    const sentDiff = metrics.median_sentence_words - bSent;
    const sentStatus =
      metrics.median_sentence_words <= bSent + 3
        ? "strong"
        : metrics.median_sentence_words <= bSent + 7
        ? "watch"
        : "gap";

    const hedgeDiff = metrics.hedge_rate_per_1k - bHedge;
    const hedgeStatus =
      metrics.hedge_rate_per_1k <= Math.max(bHedge * 1.15, bHedge + 1.0)
        ? "strong"
        : metrics.hedge_rate_per_1k <= Math.max(bHedge * 1.85, bHedge + 4.0)
        ? "watch"
        : "gap";

    const anchorDiff = metrics.anchor_rate_per_1k - bAnchor;
    const anchorStatus =
      metrics.anchor_rate_per_1k >= bAnchor * 0.8
        ? "strong"
        : metrics.anchor_rate_per_1k >= bAnchor * 0.4
        ? "watch"
        : "gap";

    const questionDiff = metrics.question_rate_per_1k - bQuestion;
    const questionStatus =
      Math.abs(questionDiff) <= Math.max(3.5, bQuestion * 0.55)
        ? "strong"
        : metrics.question_rate_per_1k > 0 || bQuestion < 5.0
        ? "watch"
        : "gap";

    const pivotDiff = metrics.frame_pivot_rate_per_1k - bPivot;
    const pivotStatus =
      metrics.frame_pivot_rate_per_1k >= bPivot * 0.75
        ? "strong"
        : metrics.frame_pivot_rate_per_1k > 0 || bPivot < 1.0
        ? "watch"
        : "gap";

    const weDiff = metrics.pronoun_we_ratio - bWe;
    const weStatus =
      Math.abs(weDiff) <= 0.14
        ? "strong"
        : Math.abs(weDiff) <= 0.25
        ? "watch"
        : "gap";

    return [
      {
        metric: "median_sentence_words",
        label: "Median Sentence Length",
        userValue: metrics.median_sentence_words,
        benchmarkValue: roundTo(bSent, 1),
        unit: "words",
        status: sentStatus,
        deltaText: formatDelta(sentDiff, "words", 1),
      },
      {
        metric: "hedge_rate_per_1k",
        label: "Hedge Density",
        userValue: metrics.hedge_rate_per_1k,
        benchmarkValue: roundTo(bHedge, 2),
        unit: "/1k words",
        status: hedgeStatus,
        deltaText: formatDelta(hedgeDiff, "/1k", 2),
      },
      {
        metric: "anchor_rate_per_1k",
        label: "Concrete Anchors",
        userValue: metrics.anchor_rate_per_1k,
        benchmarkValue: roundTo(bAnchor, 2),
        unit: "/1k words",
        status: anchorStatus,
        deltaText: formatDelta(anchorDiff, "/1k", 2),
      },
      {
        metric: "question_rate_per_1k",
        label: "Direct Questions",
        userValue: metrics.question_rate_per_1k,
        benchmarkValue: roundTo(bQuestion, 2),
        unit: "/1k words",
        status: questionStatus,
        deltaText: formatDelta(questionDiff, "/1k", 2),
      },
      {
        metric: "frame_pivot_rate_per_1k",
        label: "Frame Pivots & Splits",
        userValue: metrics.frame_pivot_rate_per_1k,
        benchmarkValue: roundTo(bPivot, 2),
        unit: "/1k words",
        status: pivotStatus,
        deltaText: formatDelta(pivotDiff, "/1k", 2),
      },
      {
        metric: "pronoun_we_ratio",
        label: "Inclusive 'We' Ratio",
        userValue: metrics.pronoun_we_ratio,
        benchmarkValue: roundTo(bWe, 2),
        unit: "ratio",
        status: weStatus,
        deltaText: formatDelta(weDiff, "ratio", 2),
      },
    ];
  }

  function matchArchetypes(metrics, signals, targetArenaId, studioData) {
    const sa = (studioData && studioData.speaker_archetypes) || {};
    const archetypes = Array.isArray(sa.archetypes) ? sa.archetypes : [];
    const arenaSigs = Array.isArray(sa.arena_signatures) ? sa.arena_signatures : [];
    const roleSigs = Array.isArray(sa.role_signatures) ? sa.role_signatures : [];

    const arenaById = {};
    for (let i = 0; i < arenaSigs.length; i++) {
      arenaById[arenaSigs[i].arena_id] = arenaSigs[i];
    }
    const roleById = {};
    for (let i = 0; i < roleSigs.length; i++) {
      roleById[roleSigs[i].role_id] = roleSigs[i];
    }

    const scales = {
      median_sentence_words: 8.0,
      hedge_rate_per_1k: 6.0,
      anchor_rate_per_1k: 10.0,
      question_rate_per_1k: 8.0,
      frame_pivot_rate_per_1k: 2.5,
      pronoun_we_ratio: 0.35,
    };

    const scored = archetypes.map((arch) => {
      const aSig = arenaById[arch.arena_fit] || {};
      const rSig = roleById[arch.role_fit] || {};

      const targetVec = {
        median_sentence_words: Number(aSig.median_sentence_words) || 12.0,
        hedge_rate_per_1k:
          rSig.hedge_rate_per_1k != null
            ? Number(rSig.hedge_rate_per_1k)
            : Number(aSig.hedge_rate_per_1k) || 4.0,
        anchor_rate_per_1k:
          rSig.anchor_rate_per_1k != null
            ? Number(rSig.anchor_rate_per_1k)
            : Number(aSig.anchor_rate_per_1k) || 8.0,
        question_rate_per_1k:
          rSig.question_rate_per_1k != null
            ? Number(rSig.question_rate_per_1k)
            : Number(aSig.question_rate_per_1k) || 6.0,
        frame_pivot_rate_per_1k: Number(aSig.frame_pivot_rate_per_1k) || 1.5,
        pronoun_we_ratio: Number(aSig.pronoun_we_ratio) || 0.35,
      };

      let sumSq = 0;
      const metricKeys = Object.keys(scales);
      for (let j = 0; j < metricKeys.length; j++) {
        const k = metricKeys[j];
        const diff = (Number(metrics[k]) - targetVec[k]) / scales[k];
        sumSq += diff * diff;
      }
      const dist = Math.sqrt(sumSq / metricKeys.length);

      let bonus = 0;
      const reasons = [];

      if (targetArenaId && targetArenaId !== "auto" && arch.arena_fit === targetArenaId) {
        bonus += 0.38;
        reasons.push("matches selected " + (arch.arena_label || targetArenaId) + " arena");
      }

      if (arch.id === "socratic_stress_tester" && (signals.hypotheticals > 0 || metrics.question_rate_per_1k >= 10)) {
        bonus += 0.32;
        reasons.push("hypothetical/questioning markers detected");
      } else if (arch.id === "record_lock_inquisitor" && (signals.binary_locks > 0 || metrics.anchor_rate_per_1k >= 12)) {
        bonus += 0.32;
        reasons.push("binary-lock or high record-anchor cadence");
      } else if (arch.id === "composed_premise_separator" && signals.premise_separations > 0) {
        bonus += 0.35;
        reasons.push("premise-separation phrasing detected");
      } else if (arch.id === "contrast_pivot_debater" && signals.reframes > 0) {
        bonus += 0.3;
        reasons.push("contrast/reframe markers detected");
      } else if (arch.id === "moral_elevation_orator" && (signals.moral_elevation > 0 || metrics.pronoun_we_ratio >= 0.35)) {
        bonus += 0.32;
        reasons.push("shared 'we' or moral-elevation vocabulary");
      } else if (arch.id === "executive_bottom_line_architect" && (signals.exec_bluf > 0 || metrics.bluf_opening_score >= 65)) {
        bonus += 0.34;
        reasons.push("executive BLUF / structured signpost markers");
      } else if (arch.id === "scene_first_storyteller" && signals.story_scenes > 0) {
        bonus += 0.36;
        reasons.push("concrete story-scene entry markers");
      } else if (arch.id === "benign_violation_calibrator" && signals.humor_benign > 0) {
        bonus += 0.36;
        reasons.push("conversational humor / benign-violation markers");
      }

      const rawSimilarity = Math.max(0.05, 1.0 / (1.0 + dist) + bonus);
      const matchScore = Math.max(15, Math.min(98, Math.round(rawSimilarity * 72)));

      return Object.assign({}, arch, {
        status: "provisional",
        matchScore: matchScore,
        distance: roundTo(dist, 3),
        matchReason:
          reasons.length > 0
            ? "Closest structural profile (" + reasons.join("; ") + ")."
            : "Closest lexical/structural profile across the 6 benchmark dimensions.",
      });
    });

    scored.sort((a, b) => b.matchScore - a.matchScore || a.distance - b.distance);

    return {
      topArchetype: scored[0] || null,
      runnerUpArchetype: scored[1] || null,
    };
  }

  function buildRewriteTemplate(playbook) {
    const beats = Array.isArray(playbook && playbook.beats) ? playbook.beats : [];
    if (beats.length === 0) {
      return playbook && playbook.drill_90s ? playbook.drill_90s : "Rewrite the weakest section into 3 crisp, unhedged sentences.";
    }
    const parts = beats.slice(0, 3).map((b) => {
      const lbl = b.beat_label || "Beat";
      const act = b.action || "";
      return lbl + ": " + act;
    });
    return parts.join(" -> ");
  }

  function recommendPlaybooks(metrics, signals, benchmarks, effectiveArenaId, studioData) {
    const ma = (studioData && studioData.master_architecture) || {};
    const playbooks = Array.isArray(ma.playbooks) ? ma.playbooks : [];
    if (playbooks.length === 0) return [];

    const byMetric = {};
    for (let i = 0; i < benchmarks.length; i++) {
      byMetric[benchmarks[i].metric] = benchmarks[i];
    }

    const highHedges = byMetric.hedge_rate_per_1k && byMetric.hedge_rate_per_1k.status !== "strong";
    const lowAnchors = byMetric.anchor_rate_per_1k && byMetric.anchor_rate_per_1k.status !== "strong";
    const longSentences = byMetric.median_sentence_words && byMetric.median_sentence_words.status !== "strong";
    const lowPivots = byMetric.frame_pivot_rate_per_1k && byMetric.frame_pivot_rate_per_1k.status !== "strong";
    const lowWe = byMetric.pronoun_we_ratio && byMetric.pronoun_we_ratio.status !== "strong" && metrics.pronoun_we_ratio < byMetric.pronoun_we_ratio.benchmarkValue;
    const lowBluf = metrics.bluf_opening_score < 60;
    const noSpikes = metrics.compression_spikes_per_10k < 10;
    const adversarialContext =
      effectiveArenaId === "courtroom_cross_exam" ||
      effectiveArenaId === "congressional_hearing" ||
      effectiveArenaId === "formal_debate" ||
      signals.binary_locks > 0 ||
      metrics.question_rate_per_1k >= 6;

    const scored = playbooks.map((pb) => {
      let score = 10;
      const reasons = [];
      const arenas = Array.isArray(pb.target_arenas) ? pb.target_arenas : [];

      if (effectiveArenaId && effectiveArenaId !== "auto" && arenas.indexOf(effectiveArenaId) !== -1) {
        score += 24;
        reasons.push("is built for " + effectiveArenaId.replace(/_/g, " "));
      }

      if (highHedges && (pb.id === "bluf-zoom-sandwich" || pb.id === "three-step-frame-lock" || pb.id === "vulnerability-to-standard-reset")) {
        score += 22;
        reasons.push("cuts elevated hedge density (" + metrics.hedge_rate_per_1k + "/1k words)");
      }
      if (lowBluf && (pb.id === "bluf-zoom-sandwich" || pb.id === "tension-release-ladder" || pb.id === "elephant-first-hostile-reset")) {
        score += 18;
        reasons.push("sharpens weak opening headline (BLUF score " + metrics.bluf_opening_score + "/100)");
      }
      if (lowAnchors && (pb.id === "four-beat-cross-exam-ladder" || pb.id === "congressional-witness-two-track" || pb.id === "metaphor-compression-anchor" || pb.id === "bluf-zoom-sandwich")) {
        score += 19;
        reasons.push("adds concrete dates, metrics, or physical anchors (" + metrics.anchor_rate_per_1k + "/1k words)");
      }
      if ((longSentences || noSpikes) && (pb.id === "tension-release-ladder" || pb.id === "anaphora-quiet-drop-close")) {
        score += 21;
        reasons.push("breaks long flat cadence with a <=8-word punchline landing");
      }
      if (lowPivots && (pb.id === "three-step-frame-lock" || pb.id === "oxford-steelman-trap" || pb.id === "presupposition-audit-flip")) {
        score += 17;
        reasons.push("installs explicit frame-pivot contrast (" + metrics.frame_pivot_rate_per_1k + "/1k words)");
      }
      if (lowWe && (pb.id === "story-mirror-call-arc" || pb.id === "anaphora-quiet-drop-close")) {
        score += 20;
        reasons.push("shifts from 'I' focus to shared 'we' identity (ratio " + metrics.pronoun_we_ratio + ")");
      }
      if (adversarialContext && (pb.id === "presupposition-audit-flip" || pb.id === "congressional-witness-two-track" || pb.id === "evasion-mirror-clock-reclaim" || pb.id === "heckler-interruption-aikido")) {
        score += 16;
        reasons.push("handles Q&A pressure and binary traps cleanly");
      }
      if (effectiveArenaId === "standup_storytelling" && (pb.id === "setup-snap-callback-engine" || pb.id === "story-mirror-call-arc" || pb.id === "elephant-first-hostile-reset")) {
        score += 15;
        reasons.push("tightens narrative setup and room payoff");
      }

      const linkedMoves = Array.isArray(pb.linked_moves) ? pb.linked_moves : [];
      return {
        playbook: pb,
        score: score,
        reason:
          reasons.length > 0
            ? "Recommended because it " + reasons.slice(0, 2).join(" and ") + "."
            : "Fits your target arena and reinforces high-clarity beat structure.",
        rewriteTemplate: buildRewriteTemplate(pb),
        linkedMoveNum: linkedMoves.length > 0 ? Number(linkedMoves[0]) : 1,
      };
    });

    scored.sort((a, b) => b.score - a.score || a.playbook.id.localeCompare(b.playbook.id));

    return scored.slice(0, 3).map((item) => ({
      playbook: item.playbook,
      reason: item.reason,
      rewriteTemplate: item.rewriteTemplate,
      linkedMoveNum: item.linkedMoveNum,
    }));
  }

  function splitIntoSections(rawText) {
    const trimmed = String(rawText || "").trim();
    if (!trimmed) return [];

    // 1. Try blank-line paragraphs
    const paraSplit = trimmed
      .split(/\n\s*\n+/)
      .map((s) => s.trim())
      .filter((s) => splitWords(s).length >= 5);
    if (paraSplit.length >= 2) return paraSplit;

    // 2. Try speaker turns (e.g., "CFO: ...", "Speaker: ...")
    const lines = trimmed.split(/\n+/);
    const turnBlocks = [];
    const speakerLineRe = /^[A-Z][A-Za-z .'-]{1,28}:\s*/;
    let current = [];
    for (let i = 0; i < lines.length; i++) {
      const line = lines[i].trim();
      if (!line) continue;
      if (speakerLineRe.test(line) && current.length > 0) {
        turnBlocks.push(current.join(" "));
        current = [line];
      } else {
        current.push(line);
      }
    }
    if (current.length > 0) turnBlocks.push(current.join(" "));
    const validTurns = turnBlocks.filter((s) => splitWords(s).length >= 5);
    if (validTurns.length >= 2) return validTurns;

    // 3. Fallback: chunk sentences into 2-4 balanced groups
    const sentenceMatches = trimmed.match(/[^.!?]+[.!?]*/g) || [trimmed];
    const cleanSents = sentenceMatches.map((s) => s.trim()).filter((s) => splitWords(s).length >= 2);
    if (cleanSents.length <= 2) return [trimmed];

    const chunkCount = cleanSents.length >= 8 ? 3 : 2;
    const perChunk = Math.ceil(cleanSents.length / chunkCount);
    const chunks = [];
    for (let i = 0; i < cleanSents.length; i += perChunk) {
      chunks.push(cleanSents.slice(i, i + perChunk).join(" ").trim());
    }
    return chunks.filter(Boolean);
  }

  function extractWeakestSection(rawText, topPlaybooks) {
    const sections = splitIntoSections(rawText);
    const totalSections = Math.max(1, sections.length);
    const topPb = topPlaybooks && topPlaybooks[0] ? topPlaybooks[0] : null;
    const recommendedMoveNum = topPb ? topPb.linkedMoveNum : 1;
    const targetPlaybookId = topPb && topPb.playbook ? topPb.playbook.id : "bluf-zoom-sandwich";
    const targetPlaybookName = topPb && topPb.playbook ? topPb.playbook.name : "The Executive BLUF-Zoom Sandwich";

    let best = null;

    for (let i = 0; i < sections.length; i++) {
      const sec = sections[i];
      const words = splitWords(sec);
      const wc = words.length;
      if (wc === 0) continue;

      const sent = analyzeSentences(sec);
      const hedges = countMatches(sec, HEDGE_RE);
      const anchors = countMatches(sec, ANCHOR_RE);
      const pivots = countMatches(sec, REFRAME_RE) + countMatches(sec, PREMISE_SEPARATION_RE);
      const execCues = countMatches(sec, EXEC_BLUF_RE);

      const hedgePer1k = (hedges / wc) * 1000;
      const avgSentLen = roundTo(wc / Math.max(1, sent.sentence_count), 1);

      let friction = 0;
      const issues = [];

      // Hedge penalty
      if (hedges >= 2 || hedgePer1k >= 15) {
        friction += Math.min(45, hedges * 9 + hedgePer1k * 0.4);
        issues.push("High hedge density (" + hedges + " hedge" + (hedges === 1 ? "" : "s") + ", " + roundTo(hedgePer1k, 1) + "/1k words)");
      } else if (hedges === 1 && wc < 45) {
        friction += 8;
      }

      // Sentence length penalty
      if (sent.median_sentence_words >= 20 || avgSentLen >= 22) {
        friction += Math.min(35, (Math.max(sent.median_sentence_words, avgSentLen) - 16) * 2.2);
        issues.push("Long sentences (median " + sent.median_sentence_words + " words/sentence)");
      }

      // Missing anchor penalty
      if (anchors === 0 && wc >= 18) {
        friction += 18;
        issues.push("Missing concrete anchors (no numbers, dates, or named evidence)");
      }

      // Missing structure / flat cadence penalty
      if (pivots === 0 && execCues === 0 && sent.compression_spikes === 0 && wc >= 25) {
        friction += 14;
        issues.push("Flat cadence (no frame pivot, signpost, or <=8-word punchline)");
      }

      // Slight preference for substantive sections over 6-word question prompts
      if (wc < 14) {
        friction *= 0.45;
      }

      if (issues.length === 0) {
        issues.push("Tighten sentence cadence and add one verifiable anchor");
      }

      if (!best || friction > best.friction) {
        best = {
          index: i + 1,
          totalSections: totalSections,
          excerpt: sec.length > 360 ? sec.slice(0, 357).trimEnd() + "..." : sec,
          wordCount: wc,
          friction: roundTo(friction, 1),
          issues: issues,
          recommendedMoveNum: recommendedMoveNum,
          targetPlaybookId: targetPlaybookId,
          targetPlaybookName: targetPlaybookName,
          drillPrompt:
            "Deliver Section " +
            (i + 1) +
            " of " +
            totalSections +
            " aloud in 25–40 seconds using " +
            targetPlaybookName +
            ": strip hedges, anchor with one specific number/date, and land a <=8-word closing sentence.",
        };
      }
    }

    return (
      best || {
        index: 1,
        totalSections: 1,
        excerpt: String(rawText || "").trim().slice(0, 360),
        wordCount: splitWords(rawText).length,
        friction: 0,
        issues: ["Tighten opening headline and add one concrete anchor"],
        recommendedMoveNum: recommendedMoveNum,
        targetPlaybookId: targetPlaybookId,
        targetPlaybookName: targetPlaybookName,
        drillPrompt:
          "Re-deliver your opening aloud in 30 seconds using " +
          targetPlaybookName +
          ": state the headline first and land a crisp <=8-word close.",
      }
    );
  }

  function analyzeSpeech(rawText, targetArenaId, studioData) {
    const cleaned = typeof rawText === "string" ? rawText.trim() : "";
    const words = splitWords(cleaned);

    if (words.length < 15) {
      return {
        ok: false,
        error:
          "Please paste at least 15 words of a speech, talk draft, or Q&A transcript (currently " +
          words.length +
          " words).",
        word_count: words.length,
        epistemic_status: "provisional",
        promoted_jobs: 0,
        total_jobs: 18,
        claim_boundary: CLAIM_BOUNDARY,
      };
    }

    const wc = words.length;
    const sent = analyzeSentences(cleaned);
    const hedges = countMatches(cleaned, HEDGE_RE);
    const anchors = countMatches(cleaned, ANCHOR_RE);
    const questions = countChar(cleaned, "?");
    const reframes = countMatches(cleaned, REFRAME_RE);
    const premiseSeps = countMatches(cleaned, PREMISE_SEPARATION_RE);
    const framePivots = reframes + premiseSeps;
    const weCount = countMatches(cleaned, WE_PRONOUN_RE);
    const iCount = countMatches(cleaned, I_PRONOUN_RE);

    const metrics = {
      word_count: wc,
      sentence_count: sent.sentence_count,
      median_sentence_words: sent.median_sentence_words,
      hedge_rate_per_1k: roundTo((hedges / wc) * 1000, 2),
      anchor_rate_per_1k: roundTo((anchors / wc) * 1000, 2),
      question_rate_per_1k: roundTo((questions / wc) * 1000, 2),
      frame_pivot_rate_per_1k: roundTo((framePivots / wc) * 1000, 2),
      compression_spikes_per_10k: roundTo((sent.compression_spikes / wc) * 10000, 2),
      pronoun_we_ratio: roundTo(weCount / Math.max(1, weCount + iCount), 3),
      bluf_opening_score: computeBlufOpeningScore(cleaned, words),
    };

    const signals = {
      hedges: hedges,
      anchors: anchors,
      questions: questions,
      reframes: reframes,
      premise_separations: premiseSeps,
      binary_locks: countMatches(cleaned, BINARY_LOCK_RE),
      hypotheticals: countMatches(cleaned, HYPO_RE),
      story_scenes: countMatches(cleaned, STORY_SCENE_RE),
      humor_benign: countMatches(cleaned, HUMOR_BENIGN_RE),
      exec_bluf: countMatches(cleaned, EXEC_BLUF_RE),
      moral_elevation: countMatches(cleaned, MORAL_ELEVATION_RE),
      compression_spikes: sent.compression_spikes,
      we_count: weCount,
      i_count: iCount,
    };

    const arenaSignatures =
      (studioData &&
        studioData.speaker_archetypes &&
        studioData.speaker_archetypes.arena_signatures) ||
      [];
    const requestedArena = targetArenaId || "auto";
    let benchmarkRow = null;
    if (requestedArena !== "auto") {
      for (let i = 0; i < arenaSignatures.length; i++) {
        if (arenaSignatures[i].arena_id === requestedArena) {
          benchmarkRow = arenaSignatures[i];
          break;
        }
      }
    }
    if (!benchmarkRow) {
      benchmarkRow = computeOverallBenchmark(arenaSignatures);
    }

    const benchmarks = buildBenchmarks(metrics, benchmarkRow);
    const archetypeMatch = matchArchetypes(metrics, signals, requestedArena, studioData);
    const effectiveArenaId =
      requestedArena !== "auto"
        ? requestedArena
        : archetypeMatch.topArchetype
        ? archetypeMatch.topArchetype.arena_fit
        : "auto";
    const topPlaybooks = recommendPlaybooks(
      metrics,
      signals,
      benchmarks,
      effectiveArenaId,
      studioData
    );
    const weakestSection = extractWeakestSection(cleaned, topPlaybooks);

    return {
      ok: true,
      arena: {
        id: benchmarkRow.arena_id || "auto",
        label: benchmarkRow.label || "All 6 Arenas (585-Transcript Median)",
        transcript_count: benchmarkRow.transcript_count || 585,
      },
      metrics: metrics,
      signals: signals,
      benchmarks: benchmarks,
      topArchetype: archetypeMatch.topArchetype,
      runnerUpArchetype: archetypeMatch.runnerUpArchetype,
      topPlaybooks: topPlaybooks,
      weakestSection: weakestSection,
      epistemic_status: "provisional",
      promoted_jobs: 0,
      total_jobs: 18,
      claim_boundary: CLAIM_BOUNDARY,
    };
  }

  return {
    analyzeSpeech: analyzeSpeech,
    SAMPLE_SPEECHES: SAMPLE_SPEECHES,
  };
});
