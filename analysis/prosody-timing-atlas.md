# Prosody & Turn-Timing Atlas (505 Timestamped Transcripts)

> **Epistemic Status: `provisional` (`0/18` canonical communication jobs promoted).** All prosody, WPM, pause, and turn-duration bands remain provisional descriptive baselines until independent human reviewer, learner pilot, and blinded listener outcome gates close (see `analysis/promotion-status.json`).

For the move-first speaking taxonomy and evidence spine, start with [analysis/transcript-backed-concrete-speaking-approaches.md](transcript-backed-concrete-speaking-approaches.md).

## Corpus & Verification Summary

- **Timestamped Transcripts Analyzed:** `505` (`25` sub-second Oyez SCOTUS oral arguments + `480` YouTube transcripts across `14` corpora)
- **Oyez SCOTUS Turns:** `11,273` total (`11,214` timed turns; `11,186` contiguous `0.000s` inter-speaker switches)
- **YouTube Cues & Pause Events:** `289,386` cues; `55,548` hybrid pause events (`374` auto-VTT word-onset files + `106` human-captioned cue-gap files)
- **Timestamped Canonical Arenas Covered:** `4` (`courtroom_cross_exam`, `motivational_keynote`, `executive_qa`, `standup_storytelling`)
- **Builder:** `scripts/build_prosody_timing_atlas.py`
- **Structured JSON:** `analysis/prosody-timing-atlas.json`
- **Claim Boundary:** Provisional descriptive prosody and turn-timing atlas derived from 25 sub-second Oyez SCOTUS oral arguments and 480 timestamped YouTube transcripts (0/18 communication jobs promoted). Reports empirical WPM, pause, and turn-duration percentile bands only — never confidence, charisma, persuasion, authority, or warmth scores.

## Methodology & Data Integrity Guardrails

- **Oyez Contiguous Turn Boundaries:** Oyez API turns are contiguous (next.start_seconds == prev.end_seconds across all 11,186 inter-speaker switches); Oyez timing therefore reports sub-second turn durations, rapid-turn bursts (<1.0s and <2.0s), cutoff (--) rates, and role-segmented WPM rather than inter-speaker silence gaps.
- **YouTube Deduplicated WPM:** Deduplicated word count from clean/*.txt (cross-checked against transcript-index.json) divided by cue span (cues[-1].end_seconds - cues[0].start_seconds) for clips with span >= 15.0s and words >= 30, avoiding rolling-caption double counting.
- **YouTube Hybrid Pause Extraction:** Hybrid extractor: word-onset deltas (1.0s..15.0s, approximating >= ~0.6-0.75s acoustic silence after subtracting typical ~0.25-0.4s word duration) from raw-vtt <HH:MM:SS.mmm><c> tags for auto-captioned files (>=20 tags), and inter-cue silence gaps (0.6s..15.0s) from cues/*.json for human-captioned files.
- **Acoustic Boundary:** Reports empirical WPM, pause-rate, pause-duration, and turn-duration percentiles only — never confidence, charisma, persuasion, authority, or warmth scores.

## Arena Acoustic Target Bands (4 Timestamped Arenas)

| Arena | Transcripts | WPM p25 / p50 / p75 (IQR) | WPM p10–p90 | Pauses/min p25 / p50 / p75 | Pause Dur p50 / p90 | Turn Dur p25 / p50 / p75 | Status |
|---|---:|---:|---:|---:|---:|---:|---|
| Courtroom Cross-Exam (SCOTUS) (`courtroom_cross_exam`) | 25 | 156.4 / **186.0** / 214.9 | 131.8–246.7 | n/a (contiguous) | n/a (contiguous) | 1.17s / **5.88s** / 19.87s | `provisional` |
| Motivational Keynote (`motivational_keynote`) | 58 | 123.2 / **147.7** / 170.1 | 100.2–184.2 | 2.07 / **4.29** / 8.71 | 1.28s / 2.56s | n/a (monologue/Q&A) | `provisional` |
| Executive Q&A (`executive_qa`) | 148 | 176.6 / **186.3** / 198.3 | 168.0–208.5 | 1.2 / **6.03** / 9.79 | 1.28s / 2.12s | n/a (monologue/Q&A) | `provisional` |
| Stand-up & Storytelling (`standup_storytelling`) | 274 | 115.4 / **134.9** / 158.8 | 94.9–185.1 | 9.42 / **11.67** / 13.53 | 1.84s / 4.68s | n/a (monologue/Q&A) | `provisional` |

## Oyez SCOTUS Turn-Timing & Role Asymmetry (`raw-material/portals/oyez-scotus/turns/`)

- **Contiguous Switch Verification:** `11,186` zero-gap switches, `0` positive gaps, `0` negative overlaps.
- **Opening Turn Start Offset (`n=25`):** `min=0.0s`, `p50=0.12s`, `max=0.34s`.

| Segment | Turns (Timed) | Duration p25 / p50 / p75 | Rapid `<1s` | Rapid `<2s` | Cutoff `--` | WPM p25 / p50 / p75 (`n`) |
|---|---:|---:|---:|---:|---:|---:|
| **Overall SCOTUS** | 11,273 (11,214) | 1.17s / **5.88s** / 19.87s | 21.56% | 33.98% | 26.43% | 156.4 / **186.0** / 214.9 (7,245) |
| `scotus_justice` | 6,155 (6,120) | 1.18s / **4.77s** / 16.33s | 21.36% | 34.66% | 16.96% | 141.9 / **167.7** / 200.0 (3,868) |
| `scotus_advocate` | 5,118 (5,094) | 1.16s / **7.8s** / 24.37s | 21.81% | 33.18% | 37.81% | 179.1 / **200.8** / 225.2 (3,377) |

## YouTube 14-Corpus Breakdown (`raw-material/youtube/transcripts/`)

| Corpus | Arena | Files (WPM n) | WPM p25 / p50 / p75 | Pause Mode (`vtt`/`cue`) | Pauses (`n`) | Pause Dur p50 / p90 | Pauses/min p50 |
|---|---|---:|---:|---|---:|---:|---:|
| `ted-wave-2-starter` | `motivational_keynote` | 38 (38) | 123.2 / **151.5** / 175.8 | `hybrid_vtt_and_cues` (8/30) | 2,675 | 1.28s / 2.32s | 3.46 |
| `toastmasters-wave-1` | `motivational_keynote` | 20 (20) | 125.8 / **141.6** / 161.7 | `hybrid_vtt_and_cues` (10/10) | 3,014 | 1.32s / 2.72s | 5.67 |
| `alexander-lyon-wave-1` | `executive_qa` | 23 (23) | 174.3 / **178.3** / 188.4 | `hybrid_vtt_and_cues` (1/22) | 89 | 1.23s / 3.88s | 0.17 |
| `chad-littlefield-wave-1` | `executive_qa` | 32 (32) | 174.0 / **178.9** / 190.4 | `hybrid_vtt_and_cues` (3/29) | 1,480 | 1.2s / 2.08s | 1.27 |
| `charisma-on-command-wave-1` | `executive_qa` | 16 (16) | 200.2 / **209.9** / 219.1 | `word_vtt` (16/0) | 2,047 | 1.28s / 2.2s | 5.58 |
| `jefferson-fisher-wave-1` | `executive_qa` | 20 (20) | 181.9 / **186.6** / 192.6 | `word_vtt` (20/0) | 11,186 | 1.32s / 2.16s | 10.79 |
| `think-fast-talk-smart-wave-1` | `executive_qa` | 17 (17) | 175.3 / **181.9** / 189.5 | `word_vtt` (17/0) | 4,007 | 1.24s / 1.96s | 10.33 |
| `ultraspeaking-wave-1` | `executive_qa` | 20 (20) | 168.6 / **181.7** / 192.6 | `hybrid_vtt_and_cues` (18/2) | 1,341 | 1.2s / 1.96s | 6.69 |
| `vinh-giang-wave-1` | `executive_qa` | 20 (20) | 193.0 / **201.0** / 206.5 | `word_vtt` (20/0) | 2,259 | 1.2s / 1.96s | 7.49 |
| `ali-siddiq-wave-2` | `standup_storytelling` | 202 (199) | 106.5 / **125.4** / 141.2 | `hybrid_vtt_and_cues` (199/3) | 14,432 | 1.88s / 4.68s | 12.61 |
| `andrew-tarvin-wave-1` | `standup_storytelling` | 20 (20) | 183.9 / **190.4** / 204.1 | `word_vtt` (20/0) | 1,724 | 1.16s / 2.0s | 5.82 |
| `dry-bar-comedy-wave-2-starter` | `standup_storytelling` | 37 (37) | 150.0 / **161.8** / 175.3 | `word_vtt` (37/0) | 10,805 | 1.96s / 5.12s | 10.28 |
| `matthew-dicks-wave-1` | `standup_storytelling` | 14 (14) | 169.5 / **183.1** / 192.8 | `hybrid_vtt_and_cues` (4/10) | 462 | 1.08s / 2.21s | 4.0 |
| `stand-up-studios-wave-3-starter` | `standup_storytelling` | 1 (1) | 128.2 / **128.2** / 128.2 | `word_vtt` (1/0) | 27 | 1.96s / 6.15s | 10.36 |

## Untimed Primary Portals (Explicitly Excluded from Timing Bands)

| Portal | Arena | Transcripts | Turns | Timed Turns | Timestamped | Note |
|---|---|---:|---:|---:|---|---|
| `govinfo-congress` | `congressional_hearing` | 30 | 5,082 | 0 | `false` | Primary portal source text has null start_seconds/end_seconds; excluded from timing bands rather than fabricating estimates. |
| `cpd-debates` | `formal_debate` | 20 | 5,237 | 0 | `false` | Primary portal source text has null start_seconds/end_seconds; excluded from timing bands rather than fabricating estimates. |
| `millercenter-speeches` | `motivational_keynote` | 30 | 1,200 | 0 | `false` | Primary portal source text has null start_seconds/end_seconds; excluded from timing bands rather than fabricating estimates. |
