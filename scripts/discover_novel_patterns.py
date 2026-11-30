#!/usr/bin/env python3
"""Scan local transcript corpora for candidate novel multi-genre speaking themes.

Reads the 15 planned novel themes from analysis/multi-portal-expansion-plan.json
and scans all clean transcripts under raw-material/*/transcripts/*/clean/*.txt
for conservative linguistic/structural retrieval leads.

Outputs:
- analysis/novel-pattern-candidates.json
- analysis/novel-pattern-candidates.md
"""

from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
PLAN_PATH = ROOT / "analysis/multi-portal-expansion-plan.json"

# Conservative retrieval cues for each planned novel multi-genre theme
NOVEL_THEME_SPECS: dict[str, dict[str, Any]] = {
    "hostile_premise_refusal": {
        "label": "Hostile Premise Refusal",
        "genre": "adversarial_qa_and_debate",
        "hypothesis": "Reject a loaded assumption cleanly before answering, rather than defending inside the questioner's frame.",
        "cues": [
            r"\bi don't accept the premise\b",
            r"\bthat assumes\b",
            r"\bwrong question\b",
            r"\bfalse choice\b",
            r"\bfalse dichotomy\b",
        ],
    },
    "strategic_concession_before_pivot": {
        "label": "Strategic Concession Before Pivot",
        "genre": "adversarial_qa_and_debate",
        "hypothesis": "Validate one genuine part of an opposing view before pivoting to the decisive point.",
        "cues": [
            r"\bthey're right that\b",
            r"\bi agree with .* but\b",
            r"\bfair point\b",
            r"\bto be fair\b",
            r"\byou're right about\b",
        ],
    },
    "interruption_yield_and_reclaim": {
        "label": "Interruption Yield & Reclaim",
        "genre": "adversarial_qa_and_debate",
        "hypothesis": "Briefly yield or acknowledge an interruption without escalating, then reclaim the floor cleanly.",
        "cues": [
            r"\blet me finish\b",
            r"\bhold on\b.*\bsecond\b",
            r"\bi hear you\b.*\band\b",
            r"\bcome back to that\b",
        ],
    },
    "tradeoff_explicit_framing": {
        "label": "Tradeoff Explicit Framing",
        "genre": "adversarial_qa_and_debate",
        "hypothesis": "Name what you are deliberately giving up alongside what you are optimizing for.",
        "cues": [
            r"\btrade-?off\b",
            r"\bthe downside is\b",
            r"\bwhat we're giving up\b",
            r"\bthe cost of\b",
        ],
    },
    "bounded_uncertainty_with_decision": {
        "label": "Bounded Uncertainty With Decision",
        "genre": "adversarial_qa_and_debate",
        "hypothesis": "State clearly what is unknown while still committing to a concrete next action.",
        "cues": [
            r"\bi don't know\b.*\bhere's\b",
            r"\bwe don't know yet\b",
            r"\bwhat we do know\b",
            r"\bhere's what i can tell you\b",
        ],
    },
    "intuition_before_formalism": {
        "label": "Intuition Before Formalism",
        "genre": "technical_and_complex_explainers",
        "hypothesis": "Build an intuitive picture or concrete feel before introducing terminology or formulas.",
        "cues": [
            r"\bbefore we get into\b",
            r"\bthink of it like\b",
            r"\bimagine you're\b",
            r"\bthe intuition\b",
            r"\bin plain english\b",
        ],
    },
    "guided_question_scaffolding": {
        "label": "Guided Question Scaffolding",
        "genre": "technical_and_complex_explainers",
        "hypothesis": "Use a sequence of natural listener questions to drive a complex explanation forward.",
        "cues": [
            r"\bso the next question is\b",
            r"\bwhy does that matter\b",
            r"\bhow does that actually work\b",
            r"\bwhat happens if\b",
        ],
    },
    "visual_anchor_callback": {
        "label": "Visual Anchor Callback",
        "genre": "technical_and_complex_explainers",
        "hypothesis": "Return to an earlier visual metaphor or mental image to tie a new section together.",
        "cues": [
            r"\bremember that\b",
            r"\bgo back to that picture\b",
            r"\bjust like earlier\b",
            r"\bpicture this\b",
        ],
    },
    "misconception_first_hook": {
        "label": "Misconception-First Hook",
        "genre": "technical_and_complex_explainers",
        "hypothesis": "Open by naming a common belief the audience holds, then reveal why it breaks down.",
        "cues": [
            r"\bmost people think\b",
            r"\beverybody thinks\b",
            r"\bcommon myth\b",
            r"\bwe're taught that\b",
            r"\bturns out\b",
        ],
    },
    "progressive_mystery_resolution": {
        "label": "Progressive Mystery Resolution",
        "genre": "technical_and_complex_explainers",
        "hypothesis": "Pose a genuine puzzle early and resolve it step by step rather than dumping answers upfront.",
        "cues": [
            r"\bhere's the weird part\b",
            r"\bhere's the puzzle\b",
            r"\bwhy would\b.*\bdo that\b",
            r"\bthe surprising thing\b",
        ],
    },
    "one_sentence_value_compression": {
        "label": "One-Sentence Value Compression",
        "genre": "executive_and_investor_rooms",
        "hypothesis": "Compress the entire recommendation or value proposition into one unmistakable sentence first.",
        "cues": [
            r"\bin one sentence\b",
            r"\bthe short version\b",
            r"\bthe bottom line\b",
            r"\bhere's the headline\b",
            r"\bput simply\b",
        ],
    },
    "objection_preemption_with_evidence": {
        "label": "Objection Pre-Emption With Evidence",
        "genre": "executive_and_investor_rooms",
        "hypothesis": "Surface the room's likely skepticism yourself and answer it with concrete evidence.",
        "cues": [
            r"\byou might be thinking\b",
            r"\byou're probably wondering\b",
            r"\bskeptical\b",
            r"\bpushback\b",
            r"\bthe obvious objection\b",
        ],
    },
    "in_medias_res_scene_entry": {
        "label": "In Medias Res Scene Entry",
        "genre": "storytelling_and_live_timing",
        "hypothesis": "Drop the listener straight into a specific time, place, and action without throat-clearing preamble.",
        "cues": [
            r"\bi was sitting\b",
            r"\bi walked into\b",
            r"\bit was \d+\b",
            r"\bi'm standing\b",
            r"\bpicture me\b",
        ],
    },
    "explicit_structural_signposting": {
        "label": "Explicit Structural Signposting",
        "genre": "multilingual_and_global_clarity",
        "hypothesis": "Use crisp verbal signposts ('first', 'second', 'here is the takeaway') to boost intelligibility across accents and fast rooms.",
        "cues": [
            r"\bthree things\b",
            r"\bfirst,?\b.*\bsecond\b",
            r"\bthe first thing\b",
            r"\bnumber one\b",
            r"\bthe takeaway\b",
        ],
    },
    "calm_non_defensive_pushback": {
        "label": "Calm Non-Defensive Pushback",
        "genre": "executive_and_investor_rooms",
        "hypothesis": "Hold a boundary or disagree directly using calm, neutral language without apology clutter.",
        "cues": [
            r"\bi see it differently\b",
            r"\bthat doesn't work for\b",
            r"\bi have to push back\b",
            r"\bhere's why i disagree\b",
        ],
    },
}


def scan_transcripts() -> tuple[list[dict[str, Any]], dict[str, int]]:
    clean_files = sorted(ROOT.glob("raw-material/*/transcripts/*/clean/*.txt"))
    corpora_seen: set[str] = set()
    compiled = {
        tid: [re.compile(pat, re.IGNORECASE) for pat in spec["cues"]]
        for tid, spec in NOVEL_THEME_SPECS.items()
    }

    hits: dict[str, list[dict[str, Any]]] = {tid: [] for tid in NOVEL_THEME_SPECS}
    corpus_hits: dict[str, set[str]] = {tid: set() for tid in NOVEL_THEME_SPECS}
    file_hits: dict[str, set[str]] = {tid: set() for tid in NOVEL_THEME_SPECS}

    for path in clean_files:
        rel = str(path.relative_to(ROOT))
        # raw-material/<portal>/transcripts/<slug>/clean/<file>
        parts = path.relative_to(ROOT).parts
        corpus_slug = parts[3] if len(parts) >= 5 else "unknown"
        corpora_seen.add(corpus_slug)

        text = path.read_text(encoding="utf-8", errors="ignore")
        lines = text.splitlines()
        for line_no, line in enumerate(lines, 1):
            stripped = line.strip()
            if len(stripped) < 20:
                continue
            for tid, regexes in compiled.items():
                for rx in regexes:
                    if rx.search(stripped):
                        corpus_hits[tid].add(corpus_slug)
                        file_hits[tid].add(rel)
                        if len(hits[tid]) < 5:
                            # Capture small surrounding context
                            lo = max(0, line_no - 2)
                            hi = min(len(lines), line_no + 1)
                            snippet = " ".join(l.strip() for l in lines[lo:hi] if l.strip())[:280]
                            hits[tid].append(
                                {
                                    "corpus": corpus_slug,
                                    "transcript_ref": rel,
                                    "line": line_no,
                                    "excerpt": snippet,
                                }
                            )
                        break

    candidates: list[dict[str, Any]] = []
    for tid, spec in NOVEL_THEME_SPECS.items():
        candidates.append(
            {
                "theme_id": tid,
                "label": spec["label"],
                "target_genre": spec["genre"],
                "hypothesis": spec["hypothesis"],
                "status": "candidate_novel_theme_unreviewed",
                "matched_corpora_count": len(corpus_hits[tid]),
                "matched_transcript_count": len(file_hits[tid]),
                "matched_corpora": sorted(corpus_hits[tid]),
                "sample_leads": hits[tid],
            }
        )

    candidates.sort(key=lambda c: (-c["matched_corpora_count"], -c["matched_transcript_count"], c["theme_id"]))
    totals = {
        "total_corpora_scanned": len(corpora_seen),
        "total_transcripts_scanned": len(clean_files),
        "novel_themes_tracked": len(candidates),
        "novel_themes_with_leads": sum(1 for c in candidates if c["matched_transcript_count"] > 0),
    }
    return candidates, totals


def write_markdown(candidates: list[dict[str, Any]], totals: dict[str, int]) -> None:
    lines = [
        "# Novel Multi-Genre Pattern Candidates",
        "",
        "For learner-facing speaking moves and drills, pair this note with "
        "`analysis/transcript-backed-concrete-speaking-approaches.md`.",
        "",
        "## Scope & Epistemic Boundary",
        "",
        f"Scanned **{totals['total_transcripts_scanned']} transcripts** across "
        f"**{totals['total_corpora_scanned']} local corpora** for "
        f"**{totals['novel_themes_tracked']} planned multi-genre themes** outside the "
        "original 55 presentation patterns. Every row below is a conservative phrase-retrieval "
        "lead (`candidate_novel_theme_unreviewed`), not a human-validated finding.",
        "",
        "## Candidate Summary",
        "",
        "| Theme | Target Genre | Corpora | Transcripts | Hypothesis |",
        "|---|---|---:|---:|---|",
    ]
    for c in candidates:
        lines.append(
            f"| `{c['theme_id']}` ({c['label']}) | `{c['target_genre']}` | "
            f"{c['matched_corpora_count']} | {c['matched_transcript_count']} | {c['hypothesis']} |"
        )
    lines.append("")
    (ROOT / "analysis/novel-pattern-candidates.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    candidates, totals = scan_transcripts()
    payload = {
        "schema_version": "1.0",
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
        "status": "candidate_novel_themes_unreviewed",
        "claim_boundary": (
            "Conservative phrase-retrieval leads across local transcripts for candidate themes "
            "beyond the existing 55 presentation patterns. Requires contextual review before admission."
        ),
        "totals": totals,
        "candidates": candidates,
    }
    out_json = ROOT / "analysis/novel-pattern-candidates.json"
    out_json.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    write_markdown(candidates, totals)
    print(
        f"Discovered leads for {totals['novel_themes_with_leads']}/{totals['novel_themes_tracked']} "
        f"novel themes across {totals['total_transcripts_scanned']} transcripts "
        f"({totals['total_corpora_scanned']} corpora)."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
