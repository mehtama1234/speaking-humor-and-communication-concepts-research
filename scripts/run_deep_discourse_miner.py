#!/usr/bin/env python3
"""Deep Multi-Turn Discourse & Rhetorical Turning-Point Miner.

Scans all local timestamped cue transcripts under
raw-material/youtube/transcripts/*/cues/*.json (480 transcripts across 14 corpora),
deduplicates rolling VTT overlap, and extracts concrete verbatim multi-turn
rhetorical/persuasive/adversarial turning points mapped to the 5 Master Engines.

Outputs:
- analysis/deep-discourse-excerpts.json

Epistemic status: provisional — structural/discourse occurrences mined from local
transcripts, not proof of causal effectiveness.
"""

from __future__ import annotations

import json
import re
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
TRANSCRIPTS_ROOT = ROOT / "raw-material" / "youtube" / "transcripts"
OUT_JSON = ROOT / "analysis" / "deep-discourse-excerpts.json"

PATTERN_SPECS: list[dict[str, Any]] = [
    {
        "id": "antithesis_frame_flip",
        "label": "Antithesis & Frame Flip",
        "engine_id": "frame_reality_control",
        "regex": re.compile(
            r"\b(?:is\s+not\s+[^.!?\n]{4,70},\s*(?:it\s+is|it's|but)\s+[^.!?\n]{4,80}|"
            r"not\s+about\s+[^.!?\n]{4,60},\s*(?:it's|it\s+is)\s+about\s+[^.!?\n]{4,70}|"
            r"don't\s+[^.!?\n]{4,50},\s*(?:instead|just|focus\s+on)\s+[^.!?\n]{4,60})",
            re.IGNORECASE,
        ),
    },
    {
        "id": "anaphora_escalation",
        "label": "Anaphora Rhythmic Escalation",
        "engine_id": "emotional_transport_elevation",
        "regex": re.compile(
            r"\b(we\s+(?:have|are|can|will|need\s+to)\s+[^.!?\n]{5,65}[.!?]\s+"
            r"we\s+(?:have|are|can|will|need\s+to)\s+[^.!?\n]{5,65}[.!?]\s+"
            r"we\s+(?:have|are|can|will|need\s+to)\s+[^.!?\n]{5,65}|"
            r"when\s+you\s+[^.!?\n]{5,55}[.,!?]\s+when\s+you\s+[^.!?\n]{5,55}|"
            r"if\s+you\s+[^.!?\n]{5,55}[.,!?]\s+if\s+you\s+[^.!?\n]{5,55})",
            re.IGNORECASE,
        ),
    },
    {
        "id": "steelman_concession_pivot",
        "label": "Steelman / Concession-Then-Pivot",
        "engine_id": "frame_reality_control",
        "regex": re.compile(
            r"\b(?:that's\s+(?:a\s+)?(?:fair|good|great|valid|true)\s+(?:point|question)|"
            r"of\s+course\s+[^.!?\n]{5,60}\bbut\b|"
            r"i\s+(?:hear|understand|agree\s+with)\s+[^.!?\n]{4,55}\b(?:but|however|and\s+yet)\b)",
            re.IGNORECASE,
        ),
    },
    {
        "id": "adversarial_trap_question",
        "label": "Adversarial / Accountability Question Turn",
        "engine_id": "adversarial_interrogation",
        "regex": re.compile(
            r"(?:>>\s*[^.!?\n]{5,120}\?|"
            r"\b(?:do\s+you\s+believe\s+that|yes\s+or\s+no|why\s+did\s+you\s+not|why\s+didn't\s+you|"
            r"are\s+you\s+saying\s+that|so\s+you're\s+telling\s+me)\b[^.!?\n]{0,90}\?)",
            re.IGNORECASE,
        ),
    },
    {
        "id": "boundary_and_premise_refusal",
        "label": "Premise Refusal & Scope Boundary",
        "engine_id": "adversarial_interrogation",
        "regex": re.compile(
            r"\b(?:that's\s+not\s+(?:what|true|accurate|the\s+question)|"
            r"let's\s+separate\s+|"
            r"here's\s+what\s+i\s+(?:can|will|do)\s+(?:say|tell\s+you)|"
            r"i\s+don't\s+(?:accept|agree\s+with)\s+the\s+premise|"
            r"the\s+real\s+question\s+is)\b",
            re.IGNORECASE,
        ),
    },
    {
        "id": "story_scene_transport",
        "label": "Concrete Scene-Drop & Stakes Entry",
        "engine_id": "emotional_transport_elevation",
        "regex": re.compile(
            r"\b(?:i\s+remember\s+(?:walking|sitting|standing|the\s+day|when)|"
            r"picture\s+this|imagine\s+you(?:'re|\s+are)\s+(?:sitting|standing|walking|in\s+a)|"
            r"years\s+ago\s+i\s+(?:was|sat|stood|walked)|"
            r"stakes\s+are\s+the\s+(?:reason|things))\b",
            re.IGNORECASE,
        ),
    },
    {
        "id": "cognitive_compression_maxim",
        "label": "Cognitive Compression & Sticky Maxim",
        "engine_id": "attention_predictive_control",
        "regex": re.compile(
            r"\b(?:the\s+(?:key|secret|bottom\s+line|challenge|rule)\s+(?:is|here\s+is)\s+[^.!?\n]{6,90}|"
            r"make\s+it\s+understandable,?\s+but\s+don't\s+dumb\s+it\s+down|"
            r"in\s+one\s+sentence\b[^.!?\n]{4,80})",
            re.IGNORECASE,
        ),
    },
    {
        "id": "audience_mirror_elevation",
        "label": "Audience Mirror & Identity Elevation",
        "engine_id": "emotional_transport_elevation",
        "regex": re.compile(
            r"\b(?:every\s+(?:single\s+)?one\s+of\s+us\s+[^.!?\n]{5,80}|"
            r"we\s+all\s+(?:know|have|want|face|stand)\s+[^.!?\n]{5,80}|"
            r"nothing\s+else\s+in\s+this\s+world\s+matters\s+except\b)",
            re.IGNORECASE,
        ),
    },
    {
        "id": "humor_setup_laugh_turn",
        "label": "Setup-to-Laugh / Applause Payoff Turn",
        "engine_id": "humor_status_recovery",
        "regex": re.compile(r"\[(?:laughter|applause)\]", re.IGNORECASE),
    },
    {
        "id": "open_loop_curiosity_hook",
        "label": "Open-Loop Anomaly & Curiosity Hook",
        "engine_id": "attention_predictive_control",
        "regex": re.compile(
            r"\b(?:here's\s+the\s+(?:weird|strange|surprising|crazy|counterintuitive)\s+(?:thing|part)|"
            r"most\s+people\s+(?:think|believe|assume)\s+[^.!?\n]{5,70}|"
            r"what\s+if\s+i\s+told\s+you\b|"
            r"why\s+would\s+(?:anyone|someone|we)\s+[^.!?\n]{5,70}\?)",
            re.IGNORECASE,
        ),
    },
]


def clean_whitespace(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def merge_rolling_cues(cues: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Deduplicate rolling YouTube VTT cue overlaps into clean timestamped lines."""
    merged: list[dict[str, Any]] = []
    prev_tail = ""
    for cue in cues:
        raw_text = clean_whitespace(str(cue.get("text", "")))
        if not raw_text:
            continue
        # Remove exact duplicates or prefix overlaps from rolling auto-captions
        if merged and raw_text == merged[-1]["text"]:
            merged[-1]["end"] = cue.get("end", merged[-1]["end"])
            merged[-1]["end_seconds"] = cue.get("end_seconds", merged[-1]["end_seconds"])
            continue
        text = raw_text
        if prev_tail and raw_text.lower().startswith(prev_tail.lower()) and len(raw_text) > len(prev_tail) + 3:
            text = raw_text[len(prev_tail):].strip()
        if not text:
            continue
        merged.append(
            {
                "start": str(cue.get("start", "00:00:00.000")),
                "end": str(cue.get("end", "00:00:00.000")),
                "start_seconds": float(cue.get("start_seconds", 0.0) or 0.0),
                "end_seconds": float(cue.get("end_seconds", 0.0) or 0.0),
                "text": text,
            }
        )
        prev_tail = raw_text
    return merged


def score_excerpt(text: str, pattern_id: str) -> float:
    """Prefer crisp, readable, self-contained excerpts between 90 and 300 chars."""
    n = len(text)
    if n < 55 or n > 420:
        return -10.0
    score = 10.0 - abs(190 - n) / 40.0
    if "." in text or "?" in text:
        score += 2.0
    if pattern_id == "humor_setup_laugh_turn" and "[laughter]" in text.lower():
        score += 3.0
    # Penalize heavily disfluent fragments
    fillers = len(re.findall(r"\b(?:um|uh|like|you know)\b", text, re.IGNORECASE))
    score -= fillers * 0.8
    return round(score, 3)


def mine_corpus() -> dict[str, Any]:
    corpus_dirs = sorted([d for d in TRANSCRIPTS_ROOT.iterdir() if d.is_dir()])
    pattern_totals: dict[str, int] = defaultdict(int)
    pattern_corpora: dict[str, set[str]] = defaultdict(set)
    candidates: dict[str, list[dict[str, Any]]] = defaultdict(list)

    files_scanned = 0
    windows_scanned = 0

    for cdir in corpus_dirs:
        corpus = cdir.name
        cues_dir = cdir / "cues"
        if not cues_dir.exists():
            continue
        for cue_file in sorted(cues_dir.glob("*.json")):
            files_scanned += 1
            try:
                raw_cues = json.loads(cue_file.read_text(encoding="utf-8"))
            except Exception:
                continue
            if not isinstance(raw_cues, list) or not raw_cues:
                continue

            utterances = merge_rolling_cues(raw_cues)
            if not utterances:
                continue

            # Build overlapping 3-utterance discourse windows (step 2) to capture multi-turn shifts
            step = 2
            for idx in range(0, len(utterances), step):
                chunk = utterances[idx : idx + 3]
                if not chunk:
                    continue
                windows_scanned += 1
                window_text = clean_whitespace(" ".join(u["text"] for u in chunk))
                if len(window_text) < 40:
                    continue
                start_ts = chunk[0]["start"]
                end_ts = chunk[-1]["end"]
                start_sec = round(chunk[0]["start_seconds"], 1)

                for spec in PATTERN_SPECS:
                    pid = spec["id"]
                    if spec["regex"].search(window_text):
                        pattern_totals[pid] += 1
                        pattern_corpora[pid].add(corpus)
                        sc = score_excerpt(window_text, pid)
                        if sc > 0:
                            candidates[pid].append(
                                {
                                    "score": sc,
                                    "corpus": corpus,
                                    "file": f"{corpus}/cues/{cue_file.name}",
                                    "video_id": cue_file.stem.split("-", 1)[-1] if "-" in cue_file.stem else cue_file.stem,
                                    "start": start_ts,
                                    "end": end_ts,
                                    "start_seconds": start_sec,
                                    "excerpt": window_text[:340],
                                }
                            )

    # Select diverse top excerpts per pattern (at most 2 per corpus, top 6 overall)
    patterns_out: list[dict[str, Any]] = []
    for spec in PATTERN_SPECS:
        pid = spec["id"]
        ranked = sorted(candidates[pid], key=lambda x: (-x["score"], x["corpus"], x["start_seconds"]))
        picked: list[dict[str, Any]] = []
        per_corpus_count: dict[str, int] = defaultdict(int)
        seen_files: set[str] = set()
        for item in ranked:
            if per_corpus_count[item["corpus"]] >= 2:
                continue
            if item["file"] in seen_files:
                continue
            picked.append({k: v for k, v in item.items() if k != "score"})
            per_corpus_count[item["corpus"]] += 1
            seen_files.add(item["file"])
            if len(picked) >= 6:
                break

        patterns_out.append(
            {
                "id": pid,
                "label": spec["label"],
                "engine_id": spec["engine_id"],
                "total_window_matches": pattern_totals[pid],
                "corpora_covered": len(pattern_corpora[pid]),
                "top_excerpts": picked,
            }
        )

    payload = {
        "schema_version": "1.0",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "epistemic_status": "provisional",
        "epistemic_note": (
            "Multi-turn discourse excerpts mined automatically from 480 local transcripts "
            "across 14 corpora. Structural occurrences illustrate patterns and do not prove causal effectiveness."
        ),
        "corpus_stats": {
            "corpora_scanned": len(corpus_dirs),
            "transcript_files_scanned": files_scanned,
            "discourse_windows_scanned": windows_scanned,
            "patterns_mined": len(patterns_out),
        },
        "patterns": patterns_out,
    }
    return payload


def main() -> None:
    payload = mine_corpus()
    OUT_JSON.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(
        f"Mined {payload['corpus_stats']['transcript_files_scanned']} transcripts "
        f"({payload['corpus_stats']['discourse_windows_scanned']} discourse windows) across "
        f"{payload['corpus_stats']['corpora_scanned']} corpora -> {OUT_JSON.relative_to(ROOT)}"
    )
    for p in payload["patterns"]:
        print(
            f"  - {p['id']}: {p['total_window_matches']} matches across "
            f"{p['corpora_covered']}/14 corpora ({len(p['top_excerpts'])} verbatim proofs)"
        )


if __name__ == "__main__":
    main()
