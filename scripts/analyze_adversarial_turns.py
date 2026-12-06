#!/usr/bin/env python3
"""Speaker-Turn Adversarial Graph & Frame-Control Analyzer.

Analyzes real speaker-diarized primary-source transcripts under raw-material/portals/
(Oyez Supreme Court oral arguments, GovInfo U.S. Senate hearings, Miller Center speeches)
to measure:
- Turn-taking velocity & cutoff/interruption frequency
- Hypothetical stress-tests vs. binary/record-lock questions
- Immediate responder behavior: Direct Answer vs. Two-Track/Premise Refusal vs. Long Pivot
- Top verbatim multi-turn adversarial turning points (Speaker A -> Speaker B -> Speaker A)

Outputs:
- analysis/adversarial-turn-analysis.json
- analysis/adversarial-turn-analysis.md

Epistemic status: provisional — primary-source structural & turn-taking analysis;
not causal proof of persuasion effectiveness.
"""

from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from pathlib import Path
from statistics import median
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
PORTALS_ROOT = ROOT / "raw-material" / "portals"
OUT_JSON = ROOT / "analysis" / "adversarial-turn-analysis.json"
OUT_MD = ROOT / "analysis" / "adversarial-turn-analysis.md"

HYPO_RE = re.compile(
    r"\b(?:suppose|what\s+if|imagine|assume|hypothetical|let's\s+say)\b", re.I
)
BINARY_LOCK_RE = re.compile(
    r"\b(?:yes\s+or\s+no|correct\?|right\?|isn't\s+it|aren't\s+you|did\s+you|do\s+you\s+agree|would\s+you\s+agree|can\s+a\s+state)\b",
    re.I,
)
DIRECT_START_RE = re.compile(
    r"^(?:well,?\s+)?(?:yes|no|correct|right|absolutely|certainly|that's\s+right|that's\s+correct|we\s+did|we\s+do|we\s+have|it\s+does|it\s+is)\b",
    re.I,
)
PREMISE_SEPARATION_RE = re.compile(
    r"\b(?:two\s+(?:things|separate|different|distinct)|distinction|respectfully|not\s+quite|that's\s+not|i\s+wouldn't\s+say|let\s+me\s+(?:clarify|separate)|on\s+the\s+one\s+hand|i\s+disagree\s+with\s+the\s+premise)\b",
    re.I,
)
CUTOFF_RE = re.compile(r"(?:--|—)\s*$")


def analyze_portal_item(portal: str, arena: str, meta: dict[str, Any], turns: list[dict[str, Any]]) -> dict[str, Any]:
    word_counts = [len(t["text"].split()) for t in turns if t.get("text")]
    interruptions = sum(1 for t in turns if CUTOFF_RE.search(t["text"]))
    rapid_exchanges = 0
    hypothetical_turns = 0
    binary_lock_turns = 0
    direct_answers = 0
    premise_separations = 0
    long_pivots = 0
    candidate_exchanges: list[dict[str, Any]] = []

    for i, t in enumerate(turns):
        txt = t["text"]
        wc = len(txt.split())
        if i > 0 and turns[i - 1]["speaker"] != t["speaker"] and wc <= 25 and len(turns[i - 1]["text"].split()) <= 25:
            rapid_exchanges += 1

        is_question = "?" in txt
        is_hypo = bool(is_question and HYPO_RE.search(txt))
        is_binary = bool(is_question and BINARY_LOCK_RE.search(txt))
        if is_hypo:
            hypothetical_turns += 1
        if is_binary:
            binary_lock_turns += 1

        if (is_hypo or is_binary) and i + 1 < len(turns) and turns[i + 1]["speaker"] != t["speaker"]:
            nxt = turns[i + 1]
            nxt_txt = nxt["text"]
            nxt_wc = len(nxt_txt.split())
            first_14 = " ".join(nxt_txt.split()[:14])

            response_class = "balanced_explanation"
            if PREMISE_SEPARATION_RE.search(nxt_txt):
                premise_separations += 1
                response_class = "premise_separation_or_pushback"
            elif DIRECT_START_RE.search(first_14):
                direct_answers += 1
                response_class = "direct_closed_answer"
            elif nxt_wc > 110:
                long_pivots += 1
                response_class = "long_pivot_or_filibuster"

            # Score crisp, readable 2-to-3-turn adversarial exchanges for verbatim showcase
            if 12 <= wc <= 75 and 10 <= nxt_wc <= 85:
                score = 10.0
                if is_hypo:
                    score += 2.5
                if is_binary:
                    score += 2.0
                if response_class in ("premise_separation_or_pushback", "direct_closed_answer"):
                    score += 3.0
                if CUTOFF_RE.search(txt) or CUTOFF_RE.search(nxt_txt):
                    score += 1.5
                exchange_turns = [
                    {
                        "speaker": t["speaker"],
                        "start_seconds": t.get("start_seconds"),
                        "text": txt[:320],
                    },
                    {
                        "speaker": nxt["speaker"],
                        "start_seconds": nxt.get("start_seconds"),
                        "text": nxt_txt[:320],
                    },
                ]
                if i + 2 < len(turns) and turns[i + 2]["speaker"] == t["speaker"]:
                    fu = turns[i + 2]
                    if 4 <= len(fu["text"].split()) <= 55:
                        exchange_turns.append(
                            {
                                "speaker": fu["speaker"],
                                "start_seconds": fu.get("start_seconds"),
                                "text": fu["text"][:260],
                            }
                        )
                        score += 2.0
                candidate_exchanges.append(
                    {
                        "score": round(score, 2),
                        "portal": portal,
                        "arena": arena,
                        "source_id": meta["id"],
                        "title": meta["title"],
                        "source_url": meta["source_url"],
                        "question_type": "hypothetical_stress_test" if is_hypo else "binary_record_lock",
                        "response_class": response_class,
                        "turns": exchange_turns,
                    }
                )

    candidate_exchanges.sort(key=lambda x: -x["score"])
    return {
        "id": meta["id"],
        "portal": portal,
        "arena": arena,
        "title": meta["title"],
        "source_url": meta["source_url"],
        "turns": len(turns),
        "words": sum(word_counts),
        "unique_speakers": meta.get("unique_speakers", 0),
        "median_turn_words": round(median(word_counts), 1) if word_counts else 0.0,
        "interruption_cutoffs": interruptions,
        "rapid_exchanges": rapid_exchanges,
        "hypothetical_stress_tests": hypothetical_turns,
        "binary_record_locks": binary_lock_turns,
        "direct_closed_answers": direct_answers,
        "premise_separations": premise_separations,
        "long_pivots": long_pivots,
        "top_exchanges": [{k: v for k, v in ex.items() if k != "score"} for ex in candidate_exchanges[:3]],
    }


def run_analysis() -> dict[str, Any]:
    item_reports: list[dict[str, Any]] = []
    all_exchanges: list[dict[str, Any]] = []

    for portal_dir in sorted(PORTALS_ROOT.iterdir()):
        if not portal_dir.is_dir():
            continue
        manifest_path = portal_dir / "portal-manifest.json"
        if not manifest_path.is_file():
            continue
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        portal = manifest["portal"]
        arena = manifest["arena"]
        for meta in manifest.get("items", []):
            turns_path = portal_dir / meta["turns_file"]
            if not turns_path.is_file():
                continue
            turns = json.loads(turns_path.read_text(encoding="utf-8"))
            rep = analyze_portal_item(portal, arena, meta, turns)
            item_reports.append(rep)
            all_exchanges.extend(rep["top_exchanges"])

    totals = {
        "primary_transcripts": len(item_reports),
        "total_turns": sum(r["turns"] for r in item_reports),
        "total_words": sum(r["words"] for r in item_reports),
        "interruption_cutoffs": sum(r["interruption_cutoffs"] for r in item_reports),
        "rapid_exchanges": sum(r["rapid_exchanges"] for r in item_reports),
        "hypothetical_stress_tests": sum(r["hypothetical_stress_tests"] for r in item_reports),
        "binary_record_locks": sum(r["binary_record_locks"] for r in item_reports),
        "direct_closed_answers": sum(r["direct_closed_answers"] for r in item_reports),
        "premise_separations": sum(r["premise_separations"] for r in item_reports),
        "long_pivots": sum(r["long_pivots"] for r in item_reports),
    }

    # Select balanced top exchanges across SCOTUS & Senate hearings
    scotus_ex = [e for e in all_exchanges if e["arena"] == "courtroom_cross_exam"][:8]
    congress_ex = [e for e in all_exchanges if e["arena"] == "congressional_hearing"][:6]
    featured_exchanges = scotus_ex + congress_ex

    return {
        "schema_version": "1.0",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "epistemic_status": "provisional",
        "epistemic_note": (
            "Speaker-turn adversarial graph analysis across real primary-source Supreme Court "
            "oral arguments (Oyez API), U.S. Senate hearings (GovInfo GPO), and landmark historical "
            "speeches (Miller Center). Structural turn metrics are provisional and do not prove causal effectiveness."
        ),
        "totals": totals,
        "transcript_metrics": [{k: v for k, v in r.items() if k != "top_exchanges"} for r in item_reports],
        "featured_exchanges": featured_exchanges,
    }


def render_markdown(data: dict[str, Any]) -> str:
    t = data["totals"]
    lines = [
        "# Primary-Source Adversarial Turn & Frame-Control Analysis",
        "",
        "> **Epistemic Status: `provisional`.** Grounded in real speaker-diarized primary-source "
        "transcripts from Supreme Court oral arguments (Oyez), U.S. Senate hearings (GovInfo), and "
        "landmark historical speeches (Miller Center), cross-linked to the 27 moves in "
        "[transcript-backed-concrete-speaking-approaches.md](transcript-backed-concrete-speaking-approaches.md).",
        "",
        "## Primary-Source Quantitative Summary",
        "",
        f"- **Primary Transcripts Analyzed:** `{t['primary_transcripts']}` (`{t['total_turns']:,}` speaker turns, `{t['total_words']:,}` words)",
        f"- **Interruption / Cutoff Markers (`--`):** `{t['interruption_cutoffs']}`",
        f"- **Rapid-Fire Back-and-Forth Bursts (`<=25w` turns):** `{t['rapid_exchanges']}`",
        f"- **Hypothetical Stress-Tests:** `{t['hypothetical_stress_tests']}`",
        f"- **Binary / Record-Lock Questions:** `{t['binary_record_locks']}`",
        f"- **Immediate Responder Classification:** `{t['direct_closed_answers']}` direct closed answers | `{t['premise_separations']}` premise separations / pushbacks | `{t['long_pivots']}` long pivots (`>110w`)",
        "",
        "## Per-Transcript Adversarial Profile",
        "",
        "| Transcript | Arena | Turns | Words | Median Turn (w) | Cutoffs | Hypotheticals | Binary Locks | Premise Separations |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for r in data["transcript_metrics"]:
        lines.append(
            f"| {r['title'][:52]} | `{r['arena']}` | {r['turns']} | {r['words']:,} | {r['median_turn_words']} | "
            f"{r['interruption_cutoffs']} | {r['hypothetical_stress_tests']} | {r['binary_record_locks']} | {r['premise_separations']} |"
        )

    lines.extend(["", "## Featured Verbatim Multi-Turn Adversarial Exchanges", ""])
    for idx, ex in enumerate(data["featured_exchanges"][:8], start=1):
        lines.append(f"### {idx}. {ex['title']} (`{ex['question_type']}` → `{ex['response_class']}`)")
        for tr in ex["turns"]:
            ts = f" @ `{tr['start_seconds']}s`" if tr.get("start_seconds") is not None else ""
            lines.append(f"- **{tr['speaker']}{ts}:** \"{tr['text']}\"")
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def main() -> None:
    payload = run_analysis()
    OUT_JSON.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    OUT_MD.write_text(render_markdown(payload), encoding="utf-8")
    t = payload["totals"]
    print(
        f"Analyzed {t['primary_transcripts']} primary transcripts ({t['total_turns']:,} turns, {t['total_words']:,} words): "
        f"{t['interruption_cutoffs']} cutoffs, {t['hypothetical_stress_tests']} hypotheticals, "
        f"{t['binary_record_locks']} binary locks, {t['premise_separations']} premise separations, "
        f"{len(payload['featured_exchanges'])} featured exchanges -> {OUT_JSON.relative_to(ROOT)}"
    )


if __name__ == "__main__":
    main()
