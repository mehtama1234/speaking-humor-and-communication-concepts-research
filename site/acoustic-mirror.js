(() => {
  "use strict";

  /**
   * 100% Local On-Device Acoustic Delivery Mirror (Web Audio API).
   * Computes non-judgmental acoustic observations (pauses, speech ratio,
   * opening silence, dynamic range) entirely in-browser. Never uploads audio
   * and never claims confidence, charisma, or effectiveness scores.
   */

  const WINDOW_SEC = 0.05; // 50ms analysis frames
  const MIN_INTERIOR_PAUSE_SEC = 0.55;
  const DELIBERATE_PAUSE_SEC = 0.6;

  function quantile(sorted, q) {
    if (!sorted.length) return 0;
    const idx = Math.min(sorted.length - 1, Math.max(0, Math.floor(q * (sorted.length - 1))));
    return sorted[idx];
  }

  function analyzeChannelData(samples, sampleRate) {
    const durationSec = samples.length / sampleRate;
    const winSize = Math.max(1, Math.floor(sampleRate * WINDOW_SEC));
    const numWindows = Math.max(1, Math.floor(samples.length / winSize));
    const rmsList = new Float32Array(numWindows);
    let peakRms = 0;

    for (let w = 0; w < numWindows; w++) {
      const start = w * winSize;
      const end = Math.min(samples.length, start + winSize);
      let sumSq = 0;
      for (let i = start; i < end; i++) {
        const v = samples[i];
        sumSq += v * v;
      }
      const rms = Math.sqrt(sumSq / Math.max(1, end - start));
      rmsList[w] = rms;
      if (rms > peakRms) peakRms = rms;
    }

    // Adaptive speech-activity threshold (handles quiet rooms and varying mic gain)
    const threshold = Math.max(0.015, peakRms * 0.14);
    const active = new Uint8Array(numWindows);
    let firstSpeechWin = -1;
    let lastSpeechWin = -1;
    let activeCount = 0;
    const activeDbs = [];

    for (let w = 0; w < numWindows; w++) {
      if (rmsList[w] >= threshold) {
        active[w] = 1;
        activeCount++;
        if (firstSpeechWin === -1) firstSpeechWin = w;
        lastSpeechWin = w;
        activeDbs.push(20 * Math.log10(Math.max(rmsList[w], 1e-6)));
      }
    }

    const openingPauseSec = firstSpeechWin === -1 ? durationSec : firstSpeechWin * WINDOW_SEC;
    const pauses = [];
    if (firstSpeechWin !== -1 && lastSpeechWin > firstSpeechWin) {
      let gapStart = -1;
      for (let w = firstSpeechWin; w <= lastSpeechWin; w++) {
        if (!active[w]) {
          if (gapStart === -1) gapStart = w;
        } else if (gapStart !== -1) {
          const dur = (w - gapStart) * WINDOW_SEC;
          if (dur >= MIN_INTERIOR_PAUSE_SEC) {
            pauses.push({
              startSec: Number((gapStart * WINDOW_SEC).toFixed(2)),
              endSec: Number((w * WINDOW_SEC).toFixed(2)),
              durationSec: Number(dur.toFixed(2)),
            });
          }
          gapStart = -1;
        }
      }
    }

    const deliberatePauses = pauses.filter((p) => p.durationSec >= DELIBERATE_PAUSE_SEC);
    const longestPauseSec = pauses.reduce((mx, p) => Math.max(mx, p.durationSec), 0);
    const speechRatioPct = Math.round((activeCount / numWindows) * 100);

    activeDbs.sort((a, b) => a - b);
    const dynamicRangeDb =
      activeDbs.length >= 4
        ? Number((quantile(activeDbs, 0.9) - quantile(activeDbs, 0.1)).toFixed(1))
        : 0;

    // Downsample waveform to ~140 bars normalized to [0..1]
    const barCount = Math.min(140, numWindows);
    const waveform = [];
    const normPeak = Math.max(peakRms, 1e-5);
    for (let b = 0; b < barCount; b++) {
      const s = Math.floor((b * numWindows) / barCount);
      const e = Math.max(s + 1, Math.floor(((b + 1) * numWindows) / barCount));
      let mx = 0;
      for (let w = s; w < e; w++) {
        if (rmsList[w] > mx) mx = rmsList[w];
      }
      waveform.push(Number(Math.min(1, mx / normPeak).toFixed(3)));
    }

    return {
      durationSec: Number(durationSec.toFixed(2)),
      openingPauseSec: Number(openingPauseSec.toFixed(2)),
      speechRatioPct,
      deliberatePauseCount: deliberatePauses.length,
      longestPauseSec: Number(longestPauseSec.toFixed(2)),
      dynamicRangeDb,
      pauses,
      waveform,
      claimBoundary:
        "On-device acoustic observation only (amplitude, silence gaps, dynamic range). Not a score of confidence, persuasion, or effectiveness.",
    };
  }

  function analyzeAudioBuffer(audioBuffer) {
    const samples = audioBuffer.getChannelData(0);
    return analyzeChannelData(samples, audioBuffer.sampleRate);
  }

  async function analyzeBlob(blob) {
    const AudioCtx = window.AudioContext || window.webkitAudioContext;
    if (!AudioCtx) {
      throw new Error("Web Audio API unavailable in this browser.");
    }
    const ctx = new AudioCtx();
    try {
      const arrayBuf = await blob.arrayBuffer();
      const decoded = await ctx.decodeAudioData(arrayBuf.slice(0));
      return analyzeAudioBuffer(decoded);
    } finally {
      if (ctx.state !== "closed") {
        await ctx.close().catch(() => {});
      }
    }
  }

  function renderWaveform(canvas, analysis, playheadRatio = null) {
    if (!canvas || !analysis) return;
    const dpr = window.devicePixelRatio || 1;
    const rect = canvas.getBoundingClientRect();
    const width = Math.max(300, Math.round(rect.width || 560));
    const height = Math.max(96, Math.round(rect.height || 110));
    canvas.width = width * dpr;
    canvas.height = height * dpr;

    const ctx = canvas.getContext("2d");
    ctx.scale(dpr, dpr);

    // Background
    ctx.fillStyle = "#fbf9f5";
    ctx.fillRect(0, 0, width, height);

    const dur = Math.max(0.01, analysis.durationSec);

    // Shade opening pause
    if (analysis.openingPauseSec > 0.2) {
      const openW = Math.min(width, (analysis.openingPauseSec / dur) * width);
      ctx.fillStyle = "rgba(180, 83, 9, 0.12)";
      ctx.fillRect(0, 0, openW, height);
    }

    // Shade interior deliberate pauses
    ctx.fillStyle = "rgba(31, 110, 84, 0.14)";
    for (const p of analysis.pauses || []) {
      const x1 = (p.startSec / dur) * width;
      const x2 = (p.endSec / dur) * width;
      ctx.fillRect(x1, 0, Math.max(2, x2 - x1), height);
    }

    // Center baseline
    const midY = height / 2;
    ctx.strokeStyle = "#e5dfd3";
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.moveTo(0, midY);
    ctx.lineTo(width, midY);
    ctx.stroke();

    // Bars
    const bars = analysis.waveform || [];
    const step = width / Math.max(1, bars.length);
    const barW = Math.max(1.5, step * 0.68);
    ctx.fillStyle = "#18181b";
    for (let i = 0; i < bars.length; i++) {
      const amp = bars[i];
      const h = Math.max(2, amp * (height * 0.78));
      const x = i * step + (step - barW) / 2;
      ctx.fillRect(x, midY - h / 2, barW, h);
    }

    // Playhead
    if (playheadRatio != null && playheadRatio >= 0 && playheadRatio <= 1) {
      const px = playheadRatio * width;
      ctx.strokeStyle = "#b45309";
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.moveTo(px, 0);
      ctx.lineTo(px, height);
      ctx.stroke();
    }
  }

  function encodeWavPcm16(samples, sampleRate) {
    const buffer = new ArrayBuffer(44 + samples.length * 2);
    const view = new DataView(buffer);
    const writeStr = (off, s) => {
      for (let i = 0; i < s.length; i++) view.setUint8(off + i, s.charCodeAt(i));
    };
    writeStr(0, "RIFF");
    view.setUint32(4, 36 + samples.length * 2, true);
    writeStr(8, "WAVE");
    writeStr(12, "fmt ");
    view.setUint32(16, 16, true);
    view.setUint16(20, 1, true);
    view.setUint16(22, 1, true);
    view.setUint32(24, sampleRate, true);
    view.setUint32(28, sampleRate * 2, true);
    view.setUint16(32, 2, true);
    view.setUint16(34, 16, true);
    writeStr(36, "data");
    view.setUint32(40, samples.length * 2, true);
    let offset = 44;
    for (let i = 0; i < samples.length; i++) {
      const s = Math.max(-1, Math.min(1, samples[i]));
      view.setInt16(offset, s < 0 ? s * 0x8000 : s * 0x7fff, true);
      offset += 2;
    }
    return new Blob([buffer], { type: "audio/wav" });
  }

  function createSampleWavBlob(variant = "after") {
    const sampleRate = 16000;
    const durationSec = 6.0;
    const total = Math.floor(sampleRate * durationSec);
    const samples = new Float32Array(total);

    if (variant === "before") {
      // Rushed 0.15s opening, monotone constant volume, no deliberate pauses
      for (let i = Math.floor(0.15 * sampleRate); i < Math.floor(5.85 * sampleRate); i++) {
        const t = i / sampleRate;
        samples[i] = 0.28 * Math.sin(2 * Math.PI * 190 * t) * (0.85 + 0.15 * Math.sin(2 * Math.PI * 4 * t));
      }
    } else {
      // 1.5s deliberate opening pause + varied vocal energy + two ~0.85s deliberate pauses
      const spans = [
        [1.5, 2.7, 0.22, 185],
        [3.55, 4.45, 0.48, 220],
        [5.25, 5.9, 0.34, 195],
      ];
      for (const [sSec, eSec, gain, freq] of spans) {
        const sIdx = Math.floor(sSec * sampleRate);
        const eIdx = Math.min(total, Math.floor(eSec * sampleRate));
        for (let i = sIdx; i < eIdx; i++) {
          const t = i / sampleRate;
          const env = 0.65 + 0.35 * Math.sin(2 * Math.PI * 3.2 * t);
          samples[i] = gain * env * Math.sin(2 * Math.PI * freq * t);
        }
      }
    }
    return encodeWavPcm16(samples, sampleRate);
  }

  function compareTakes(before, after) {
    if (!before || !after) return null;
    const fmtSigned = (n, unit = "") => `${n >= 0 ? "+" : ""}${Number(n.toFixed(2))}${unit}`;
    return {
      openingPauseDelta: fmtSigned(after.openingPauseSec - before.openingPauseSec, "s"),
      pauseCountDelta: fmtSigned(after.deliberatePauseCount - before.deliberatePauseCount),
      speechRatioDelta: fmtSigned(after.speechRatioPct - before.speechRatioPct, "%"),
      dynamicRangeDelta: fmtSigned(after.dynamicRangeDb - before.dynamicRangeDb, " dB"),
    };
  }

  function computeFusedCadence(analysis, wordCount) {
    if (!analysis || typeof analysis !== "object") return null;
    const durationSec = Math.max(0.5, Number(analysis.durationSec) || 0);
    const speechRatioPct = Math.max(0, Math.min(100, Number(analysis.speechRatioPct) || 0));
    const activeSpeechSec = Number(Math.max(0.5, durationSec * (speechRatioPct / 100)).toFixed(2));
    const wc = Math.max(0, Math.round(Number(wordCount) || 0));
    const estimatedWpm = wc > 0 ? Math.round((wc / activeSpeechSec) * 60) : 0;
    const totalWpm = wc > 0 ? Math.round((wc / durationSec) * 60) : 0;
    let paceBand = "No words";
    if (estimatedWpm > 0) {
      if (estimatedWpm < 110) paceBand = "Deliberate / Slow";
      else if (estimatedWpm <= 165) paceBand = "Controlled / Clear";
      else paceBand = "Fast / Rushed";
    }
    return {
      activeSpeechSec,
      estimatedWpm,
      totalWpm,
      paceBand,
    };
  }

  function getArenaTargetBands(studioData) {
    const source =
      studioData ||
      (typeof window !== "undefined" ? window.SPEAKING_STUDIO_DATA : null) ||
      null;
    const bands = source?.prosody_timing_atlas?.arena_target_bands;
    return Array.isArray(bands) ? bands : [];
  }

  function classifyIqr(value, p25, p75) {
    if (value == null || !Number.isFinite(value) || p25 == null || p75 == null) {
      return "Not measured";
    }
    if (value < p25) return "Below arena IQR";
    if (value > p75) return "Above arena IQR";
    return "Within arena IQR";
  }

  function classifyRange(value, minVal, maxVal) {
    if (value == null || !Number.isFinite(value) || minVal == null || maxVal == null) {
      return "Not measured";
    }
    if (value < minVal) return "Below guidance";
    if (value > maxVal) return "Above guidance";
    return "Within guidance";
  }

  function evaluateAgainstArenaBand(analysis, wordCount, arenaBand) {
    if (!analysis || typeof analysis !== "object" || !arenaBand || typeof arenaBand !== "object") {
      return null;
    }
    const cadence = computeFusedCadence(analysis, wordCount);
    const durationSec = Math.max(0.5, Number(analysis.durationSec) || 0);
    const deliberateCount = Math.max(0, Number(analysis.deliberatePauseCount) || 0);
    const pausesPerMin = Number(((deliberateCount / durationSec) * 60).toFixed(2));

    const wpmBand = arenaBand.wpm_band || null;
    const hasWpm = Boolean(cadence && cadence.estimatedWpm > 0 && wpmBand);
    const wpmStatus = hasWpm
      ? classifyIqr(cadence.estimatedWpm, wpmBand.p25, wpmBand.p75)
      : "Not measured";

    const pauseBand = arenaBand.pause_rate_per_min_band || null;
    const pauseStatus = pauseBand
      ? classifyIqr(pausesPerMin, pauseBand.p25, pauseBand.p75)
      : "Not measured";

    const openGuide = arenaBand.opening_pause_guidance_sec || null;
    const openStatus = openGuide
      ? classifyRange(Number(analysis.openingPauseSec), openGuide.min, openGuide.max)
      : "Not measured";

    const dynGuide = arenaBand.dynamic_range_guidance_db || null;
    const dynStatus = dynGuide
      ? classifyRange(Number(analysis.dynamicRangeDb), dynGuide.min, dynGuide.max)
      : "Not measured";

    return {
      arena_id: arenaBand.arena_id || "unknown",
      arena_label: arenaBand.label || arenaBand.arena_id || "Arena",
      source_summary: arenaBand.source_summary || "",
      epistemic_status: "provisional",
      promoted_jobs: 0,
      wpm: {
        measured: hasWpm ? cadence.estimatedWpm : null,
        total_wpm: hasWpm ? cadence.totalWpm : null,
        iqr_p25: wpmBand ? wpmBand.p25 : null,
        iqr_p50: wpmBand ? wpmBand.p50 : null,
        iqr_p75: wpmBand ? wpmBand.p75 : null,
        status: wpmStatus,
      },
      pause_rate: {
        measured_per_min: pausesPerMin,
        iqr_p25: pauseBand ? pauseBand.p25 : null,
        iqr_p50: pauseBand ? pauseBand.p50 : null,
        iqr_p75: pauseBand ? pauseBand.p75 : null,
        status: pauseStatus,
        note: pauseBand
          ? "Measured deliberate pauses (>=0.6s) per minute compared to corpus IQR."
          : "Oyez SCOTUS turns are contiguous (0.000s inter-speaker gaps); pause rate is not measured for this arena.",
      },
      turn_duration_band: arenaBand.turn_duration_sec_band || null,
      opening_pause: {
        measured_sec: Number(analysis.openingPauseSec) || 0,
        min_sec: openGuide ? openGuide.min : null,
        max_sec: openGuide ? openGuide.max : null,
        status: openStatus,
      },
      dynamic_range: {
        measured_db: Number(analysis.dynamicRangeDb) || 0,
        min_db: dynGuide ? dynGuide.min : null,
        max_db: dynGuide ? dynGuide.max : null,
        status: dynStatus,
      },
      claimBoundary:
        "Provisional descriptive comparison against local corpus IQR bands (0/18 jobs promoted). Measures silence gaps, WPM/cadence, and amplitude spread only — never confidence, charisma, persuasion, or authority.",
    };
  }

  const api = {
    analyzeAudioBuffer,
    analyzeBlob,
    renderWaveform,
    createSampleWavBlob,
    compareTakes,
    computeFusedCadence,
    getArenaTargetBands,
    evaluateAgainstArenaBand,
  };

  if (typeof window !== "undefined") {
    window.AcousticMirror = api;
  }
  if (typeof module !== "undefined" && module.exports) {
    module.exports = api;
  }
})();
