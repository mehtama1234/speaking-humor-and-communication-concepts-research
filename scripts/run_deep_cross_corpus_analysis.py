#!/usr/bin/env python3
"""Zero-GPU deep cross-corpus structural, cadence, transition & concept-tension engine.

Scans all timestamped cues and clean transcripts across raw-material/*/transcripts/*
to compute:
  1. Cross-corpus move universality across 12 structural move families
  2. Ordered move-to-move transition grammar (top recurring 2-move & 3-move chains)
  3. Quantitative cadence & rhythm signatures (WPM by corpus, cue-gap pauses,
     sentence-length compression spikes, and pause-before-turn rates)
  4. 8 core concept-tension decision rules mapping tradeoffs to concrete Studio moves

Outputs:
  - analysis/deep-cross-corpus-synthesis.json
  - analysis/deep-cross-corpus-synthesis.md
"""

from __future__ import annotations

import json
import re
import statistics
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]

MOVE_FAMILIES: dict[str, dict[str, Any]] = {
    "opening_orientation": {
        "label": "Opening Orientation & Route",
        "patterns": [
            r"\btoday i want to\b",
            r"\bhere's what we're going to\b",
            r"\blet's talk about\b",
            r"\bthe question is\b",
            r"\bhere's the thing\b",
        ],
    },
    "contrast_reframe": {
        "label": "Contrast & Reframe",
        "patterns": [
            r"\binstead of\b",
            r"\bnot about .* it's about\b",
            r"\bmost people think\b",
            r"\bhere's the difference\b",
            r"\bthe real problem is\b",
        ],
    },
    "concession_pivot": {
        "label": "Concession Before Pivot",
        "patterns": [
            r"\bto be fair\b",
            r"\bfair point\b",
            r"\byou're right\b",
            r"\bi agree\b.*\bbut\b",
            r"\beven though\b",
        ],
    },
    "story_scene_entry": {
        "label": "Concrete Story Scene",
        "patterns": [
            r"\bi remember when\b",
            r"\bi was sitting\b",
            r"\bi walked into\b",
            r"\bone day\b",
            r"\blast week\b",
        ],
    },
    "question_hook": {
        "label": "Direct Listener Question",
        "patterns": [
            r"\bhave you ever\b",
            r"\bwhat if\b",
            r"\bwhy do we\b",
            r"\bhow many of you\b",
            r"\bask yourself\b",
        ],
    },
    "metaphor_analogy": {
        "label": "Metaphor & Analogy Anchor",
        "patterns": [
            r"\bthink of it like\b",
            r"\bit's like a\b",
            r"\bimagine you're\b",
            r"\bpicture this\b",
            r"\bin other words\b",
        ],
    },
    "explicit_signpost": {
        "label": "Explicit Structural Signpost",
        "patterns": [
            r"\bnumber one\b",
            r"\bfirst of all\b",
            r"\bthe second thing\b",
            r"\bthree things\b",
            r"\bstep one\b",
        ],
    },
    "uncertainty_boundary": {
        "label": "Honest Boundary & Qualification",
        "patterns": [
            r"\bi don't know\b",
            r"\bit depends\b",
            r"\bdoesn't always\b",
            r"\bnot for everyone\b",
            r"\bthe downside\b",
        ],
    },
    "value_elevation": {
        "label": "Value-Frame Elevation",
        "patterns": [
            r"\bwhat really matters\b",
            r"\bat the end of the day\b",
            r"\bthe reason this matters\b",
            r"\bmore importantly\b",
        ],
    },
    "audience_call": {
        "label": "Audience Invitation & Next Step",
        "patterns": [
            r"\btry this\b",
            r"\bnext time you\b",
            r"\bi challenge you\b",
            r"\bstart with\b",
            r"\bgo back and\b",
        ],
    },
    "humor_callback": {
        "label": "Shared-Reality Humor & Callback",
        "patterns": [
            r"\bremember earlier\b",
            r"\byou know that feeling\b",
            r"\bwe all do this\b",
            r"\bi'm kidding\b",
            r"\btrue story\b",
        ],
    },
    "compression_headline": {
        "label": "Headline Compression",
        "patterns": [
            r"\bthe bottom line\b",
            r"\bin one sentence\b",
            r"\bput simply\b",
            r"\bthe short version\b",
            r"\bhere's the key\b",
        ],
    },
}

CONCEPT_TENSIONS: list[dict[str, Any]] = [
    {
        "id": "warmth-vs-authority",
        "tension": "Warmth vs. Authority",
        "left_pole": "High warmth, conversational ease, vulnerability",
        "right_pole": "Crisp authority, firm boundaries, unhurried stillness",
        "decision_rule": "Lead with warmth for the first 15 seconds to lower threat, then switch to calm authority (slower pace + downward inflection) when stating the recommendation.",
        "linked_moves": [12, 16, 20],
    },
    {
        "id": "bluf-vs-story-first",
        "tension": "Bottom-Line-Up-Front (BLUF) vs. Story-First Opening",
        "left_pole": "State the headline & decision in sentence one",
        "right_pole": "Drop into a concrete 20-second scene before the lesson",
        "decision_rule": "Use BLUF when the room is time-starved, technical, or already convinced the problem matters; use Story-First when the room is cold or skeptical that the problem is real.",
        "linked_moves": [4, 6, 18],
    },
    {
        "id": "compression-vs-detail",
        "tension": "Compression vs. Vivid Specificity",
        "left_pole": "Short, high-altitude executive summary",
        "right_pole": "Concrete numbers, names, and lived examples",
        "decision_rule": "Compress the *structure* (1 headline + 2–3 beats), keep the *examples* vivid and specific. Never trade away concrete facts for vague abstractions.",
        "linked_moves": [6, 14, 18],
    },
    {
        "id": "concession-vs-firm-line",
        "tension": "Strategic Concession vs. Holding a Hard Line",
        "left_pole": "Grant the opponent's strongest point first",
        "right_pole": "Refuse a loaded or hostile premise directly",
        "decision_rule": "Grant genuine tradeoffs in good-faith debates (Steelman → Pivot); refuse false premises cleanly in hostile Q&As (Two-Track Separation).",
        "linked_moves": [13, 19, 25],
    },
    {
        "id": "route-vs-improvisation",
        "tension": "Prepared Route vs. Live Improvisation",
        "left_pole": "Clear 3–5 beat outline with planned close",
        "right_pole": "Reacting live to the room's energy & interruptions",
        "decision_rule": "Lock your route (3–5 talking-point beats + closing line), never a word-for-word script. That frees you to improvise phrasing and handle interruptions without losing the destination.",
        "linked_moves": [1, 15, 27],
    },
    {
        "id": "humor-vs-high-stakes",
        "tension": "Shared Humor vs. Serious Stakes",
        "left_pole": "Playful observation, self-deprecation, timing",
        "right_pole": "Gravity, steadiness, zero flippancy",
        "decision_rule": "Use light shared-reality humor only to release tension or build rapport, never to dodge accountability or minimize someone else's risk.",
        "linked_moves": [9, 11, 17],
    },
    {
        "id": "pace-vs-intelligibility",
        "tension": "Conversational Energy vs. Multilingual Intelligibility",
        "left_pole": "Fast, animated conversational momentum",
        "right_pole": "Unhurried pace, clear word boundaries, explicit signposts",
        "decision_rule": "When speaking across accents or in complex rooms, slow down 15%, signpost transitions ('First… Second…'), and let pauses carry emphasis instead of rushing.",
        "linked_moves": [2, 21, 23],
    },
    {
        "id": "presuasion-vs-direct-ask",
        "tension": "Pre-Suasion Framing vs. Direct Recommendation",
        "left_pole": "Orient attention to the stakes before asking",
        "right_pole": "Make the explicit ask immediately",
        "decision_rule": "Use a 15-second orientation frame when the audience hasn't felt the cost of inaction; jump straight to the ask when the room already owns the problem.",
        "linked_moves": [4, 7, 22],
    },
]


def analyze_all_corpora() -> dict[str, Any]:
    compiled = {
        mid: [re.compile(p, re.IGNORECASE) for p in spec["patterns"]]
        for mid, spec in MOVE_FAMILIES.items()
    }

    clean_files = sorted(ROOT.glob("raw-material/*/transcripts/*/clean/*.txt"))
    corpora_seen: set[str] = set()
    corpus_stats: dict[str, dict[str, Any]] = defaultdict(
        lambda: {"transcripts": 0, "words": 0, "wpm_values": [], "pause_600": 0, "pause_1200": 0, "compression_spikes": 0}
    )

    move_corpus_hits: dict[str, set[str]] = {mid: set() for mid in MOVE_FAMILIES}
    move_file_hits: dict[str, int] = Counter()
    bigram_counts: Counter[tuple[str, str]] = Counter()
    bigram_corpora: dict[tuple[str, str], set[str]] = defaultdict(set)
    trigram_counts: Counter[tuple[str, str, str]] = Counter()
    trigram_corpora: dict[tuple[str, str, str], set[str]] = defaultdict(set)

    total_words = 0
    total_cues_analyzed = 0
    all_wpm: list[float] = []
    total_pauses_600 = 0
    total_pauses_1200 = 0
    total_compression_spikes = 0
    turns_checked = 0
    turns_with_pre_pause = 0

    for clean_path in clean_files:
        parts = clean_path.relative_to(ROOT).parts
        corpus = parts[3] if len(parts) >= 5 else "unknown"
        corpora_seen.add(corpus)

        text = clean_path.read_text(encoding="utf-8", errors="ignore")
        words = text.split()
        wcount = len(words)
        total_words += wcount
        corpus_stats[corpus]["transcripts"] += 1
        corpus_stats[corpus]["words"] += wcount

        # Sentence-length compression spikes: >=20w setup immediately followed by <=8w punchline
        sentences = [s.strip() for s in re.split(r"[.!?]+", text) if len(s.strip().split()) >= 2]
        prev_len = 0
        spikes = 0
        for s in sentences:
            slen = len(s.split())
            if prev_len >= 20 and 2 <= slen <= 8:
                spikes += 1
            prev_len = slen
        total_compression_spikes += spikes
        corpus_stats[corpus]["compression_spikes"] += spikes

        # Match cue file if present for cadence + ordered move stream
        cue_path = clean_path.parent.parent / "cues" / f"{clean_path.stem}.json"
        ordered_moves: list[str] = []
        file_moves_seen: set[str] = set()

        if cue_path.is_file():
            try:
                cues = json.loads(cue_path.read_text(encoding="utf-8"))
            except Exception:
                cues = []
            if isinstance(cues, list) and cues:
                dedup_cues = []
                prev_txt = None
                for c in cues:
                    t = str(c.get("text", "")).strip()
                    if not t or t == prev_txt:
                        continue
                    prev_txt = t
                    dedup_cues.append(c)

                total_cues_analyzed += len(dedup_cues)
                first_s = dedup_cues[0].get("start_seconds")
                last_e = dedup_cues[-1].get("end_seconds")
                if isinstance(first_s, (int, float)) and isinstance(last_e, (int, float)) and last_e > first_s + 30:
                    dur_min = (last_e - first_s) / 60.0
                    wpm = wcount / dur_min
                    if 60 <= wpm <= 260:
                        all_wpm.append(wpm)
                        corpus_stats[corpus]["wpm_values"].append(wpm)

                prev_end: float | None = None
                for c in dedup_cues:
                    s_sec = c.get("start_seconds")
                    e_sec = c.get("end_seconds")
                    gap = 0.0
                    if isinstance(s_sec, (int, float)) and isinstance(prev_end, (int, float)):
                        gap = max(0.0, s_sec - prev_end)
                        if gap >= 0.6:
                            total_pauses_600 += 1
                            corpus_stats[corpus]["pause_600"] += 1
                        if gap >= 1.2:
                            total_pauses_1200 += 1
                            corpus_stats[corpus]["pause_1200"] += 1
                    if isinstance(e_sec, (int, float)):
                        prev_end = e_sec

                    ctext = str(c.get("text", ""))
                    for mid, regexes in compiled.items():
                        if any(rx.search(ctext) for rx in regexes):
                            file_moves_seen.add(mid)
                            if not ordered_moves or ordered_moves[-1] != mid:
                                ordered_moves.append(mid)
                            if mid in ("contrast_reframe", "question_hook", "compression_headline"):
                                turns_checked += 1
                                if gap >= 0.45:
                                    turns_with_pre_pause += 1
                            break
        else:
            # Fallback to line scan if cue file absent
            for line in text.splitlines():
                for mid, regexes in compiled.items():
                    if any(rx.search(line) for rx in regexes):
                        file_moves_seen.add(mid)
                        if not ordered_moves or ordered_moves[-1] != mid:
                            ordered_moves.append(mid)
                        break

        for mid in file_moves_seen:
            move_corpus_hits[mid].add(corpus)
            move_file_hits[mid] += 1

        # Unique bigrams & trigrams per transcript (prevents one repetitive video skewing counts)
        seen_bi: set[tuple[str, str]] = set()
        for i in range(len(ordered_moves) - 1):
            pair = (ordered_moves[i], ordered_moves[i + 1])
            if pair[0] != pair[1] and pair not in seen_bi:
                seen_bi.add(pair)
                bigram_counts[pair] += 1
                bigram_corpora[pair].add(corpus)

        seen_tri: set[tuple[str, str, str]] = set()
        for i in range(len(ordered_moves) - 2):
            tri = (ordered_moves[i], ordered_moves[i + 1], ordered_moves[i + 2])
            if len(set(tri)) == 3 and tri not in seen_tri:
                seen_tri.add(tri)
                trigram_counts[tri] += 1
                trigram_corpora[tri].add(corpus)

    n_corpora = len(corpora_seen)
    n_files = len(clean_files)

    universality = []
    for mid, spec in MOVE_FAMILIES.items():
        c_count = len(move_corpus_hits[mid])
        f_count = move_file_hits[mid]
        universality.append(
            {
                "move_id": mid,
                "label": spec["label"],
                "corpora_count": c_count,
                "corpora_pct": round((c_count / max(1, n_corpora)) * 100, 1),
                "transcript_count": f_count,
                "transcript_pct": round((f_count / max(1, n_files)) * 100, 1),
                "classification": "universal_invariant" if c_count >= int(n_corpora * 0.75) else "genre_selective",
            }
        )
    universality.sort(key=lambda x: (-x["corpora_count"], -x["transcript_count"]))

    top_bigrams = [
        {
            "chain": [MOVE_FAMILIES[a]["label"], MOVE_FAMILIES[b]["label"]],
            "move_ids": [a, b],
            "transcript_count": cnt,
            "corpora_count": len(bigram_corpora[(a, b)]),
        }
        for (a, b), cnt in bigram_counts.most_common(12)
    ]

    top_trigrams = [
        {
            "chain": [MOVE_FAMILIES[a]["label"], MOVE_FAMILIES[b]["label"], MOVE_FAMILIES[c]["label"]],
            "move_ids": [a, b, c],
            "transcript_count": cnt,
            "corpora_count": len(trigram_corpora[(a, b, c)]),
        }
        for (a, b, c), cnt in trigram_counts.most_common(10)
    ]

    corpus_profiles = []
    for slug in sorted(corpora_seen):
        st = corpus_stats[slug]
        med_wpm = round(statistics.median(st["wpm_values"]), 1) if st["wpm_values"] else None
        corpus_profiles.append(
            {
                "corpus": slug,
                "transcripts": st["transcripts"],
                "words": st["words"],
                "median_wpm": med_wpm,
                "pauses_ge_600ms": st["pause_600"],
                "pauses_ge_1200ms": st["pause_1200"],
                "compression_spikes": st["compression_spikes"],
            }
        )

    return {
        "schema_version": "1.0",
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
        "status": "provisional_cross_corpus_structural_analysis",
        "claim_boundary": (
            "Deterministic structural, transition, and cue-timing analysis across local transcripts. "
            "Surface patterns and cadence proxies inform hypothesis generation and practice design — "
            "they are not effectiveness or causal proof."
        ),
        "totals": {
            "corpora_analyzed": n_corpora,
            "transcripts_analyzed": n_files,
            "total_words": total_words,
            "total_cues_analyzed": total_cues_analyzed,
            "median_wpm": round(statistics.median(all_wpm), 1) if all_wpm else None,
            "pauses_ge_600ms": total_pauses_600,
            "pauses_ge_1200ms": total_pauses_1200,
            "compression_spikes": total_compression_spikes,
            "pause_before_turn_pct": round((turns_with_pre_pause / max(1, turns_checked)) * 100, 1),
        },
        "move_universality": universality,
        "top_move_bigrams": top_bigrams,
        "top_move_trigrams": top_trigrams,
        "corpus_cadence_profiles": corpus_profiles,
        "concept_tensions": CONCEPT_TENSIONS,
    }


def write_markdown(report: dict[str, Any]) -> None:
    t = report["totals"]
    lines = [
        "# Deep Cross-Corpus Structural, Cadence & Concept Synthesis",
        "",
        "For learner-facing speaking moves and drills, pair this note with "
        "`analysis/transcript-backed-concrete-speaking-approaches.md`.",
        "",
        "## Corpus Scope & Cadence Summary",
        "",
        f"- **Corpora analyzed:** {t['corpora_analyzed']}",
        f"- **Transcripts analyzed:** {t['transcripts_analyzed']} ({t['total_words']:,} words, {t['total_cues_analyzed']:,} deduplicated cues)",
        f"- **Median speaking rate (WPM):** {t['median_wpm']}",
        f"- **Detected cue-gap pauses >= 0.6s:** {t['pauses_ge_600ms']:,} (`>= 1.2s`: {t['pauses_ge_1200ms']:,})",
        f"- **Sentence-length compression spikes (>=20w setup -> <=8w punchline):** {t['compression_spikes']:,}",
        f"- **Pre-turn pause rate (>=0.45s gap before contrast/question/headline):** {t['pause_before_turn_pct']}%",
        "",
        "## Cross-Corpus Move Universality",
        "",
        "| Move Family | Corpora | Transcripts | Classification |",
        "|---|---:|---:|---|",
    ]
    for m in report["move_universality"]:
        lines.append(
            f"| {m['label']} | {m['corpora_count']}/{t['corpora_analyzed']} ({m['corpora_pct']}%) | "
            f"{m['transcript_count']} ({m['transcript_pct']}%) | `{m['classification']}` |"
        )
    lines.extend(["", "## Top Recurring 3-Move Chains", ""])
    for tri in report["top_move_trigrams"][:8]:
        lines.append(
            f"- **{' → '.join(tri['chain'])}** — {tri['transcript_count']} transcripts across {tri['corpora_count']} corpora"
        )
    lines.extend(["", "## 8 Core Concept-Tension Decision Rules", ""])
    for ct in report["concept_tensions"]:
        lines.append(f"- **{ct['tension']}:** {ct['decision_rule']}")
    lines.append("")
    (ROOT / "analysis/deep-cross-corpus-synthesis.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    report = analyze_all_corpora()
    (ROOT / "analysis/deep-cross-corpus-synthesis.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    write_markdown(report)
    t = report["totals"]
    print(
        f"Deep synthesis complete: {t['transcripts_analyzed']} transcripts ({t['corpora_analyzed']} corpora), "
        f"{t['total_words']:,} words, median {t['median_wpm']} WPM, "
        f"{t['compression_spikes']:,} compression spikes, "
        f"{len(report['top_move_trigrams'])} top 3-move chains."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
