#!/usr/bin/env python3
"""Fail-closed pilot and independent-review evidence intake runner.

Ingests exported local evidence files (independent reviews, practice JSONLs,
consented learner pilot records, and listener check JSONs) and computes the
authoritative per-job promotion tier for all 18 canonical communication jobs.

Epistemic guardrails (enforced strictly):
- Solo `practice_record` logs NEVER promote a job; they track rehearsal only.
- Informal `local_listener_check` logs track clarity alignment for revision
  only and NEVER satisfy blinded `outcome_tested` gates.
- Synthetic/test records (`synthetic: true`) are always rejected from promotion.
- With zero human intake files, all 18 jobs remain `provisional` (0/18 promoted).
"""

from __future__ import annotations

import argparse
import json
import os
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
ANALYSIS_REPO = Path(
    os.environ.get(
        "SPEAKING_ANALYSIS_REPO",
        str(ROOT.parent / "best-speech-analysis"),
    )
)

DEFAULT_JOBS = [
    "opening",
    "closing",
    "question",
    "answer_or_response",
    "story_or_personal_experience",
    "example_or_case",
    "contrast_or_disagreement",
    "correction_or_reframe",
    "repair_or_self_correction",
    "qualification_or_boundary",
    "definition_or_explanation",
    "transition_or_structure",
    "callback_or_repetition",
    "humor_or_rapport",
    "credit_or_acknowledgment",
    "call_to_action_or_audience_role",
    "persuasion_or_advocacy",
    "reflection_or_value_frame",
]


def load_canonical_jobs() -> list[str]:
    cards_path = ANALYSIS_REPO / "research/shared-lesson-cards.json"
    if cards_path.is_file():
        data = json.loads(cards_path.read_text(encoding="utf-8"))
        return [c["canonical_job"] for c in data.get("cards", [])]
    studio_path = ROOT / "site/studio-data.json"
    if studio_path.is_file():
        data = json.loads(studio_path.read_text(encoding="utf-8"))
        return [j["canonical_job"] for j in data.get("communication_jobs", [])]
    return list(DEFAULT_JOBS)


def iter_json_records(directory: Path | None) -> list[dict[str, Any]]:
    if not directory or not directory.is_dir():
        return []
    records: list[dict[str, Any]] = []
    for path in sorted(directory.rglob("*")):
        if not path.is_file():
            continue
        if path.suffix == ".jsonl":
            for line in path.read_text(encoding="utf-8").splitlines():
                line = line.strip()
                if line:
                    records.append(json.loads(line))
        elif path.suffix == ".json":
            payload = json.loads(path.read_text(encoding="utf-8"))
            if isinstance(payload, list):
                records.extend(item for item in payload if isinstance(item, dict))
            elif isinstance(payload, dict):
                if isinstance(payload.get("records"), list):
                    records.extend(item for item in payload["records"] if isinstance(item, dict))
                else:
                    records.append(payload)
    return records


def evaluate_evidence(
    jobs: list[str],
    review_records: list[dict[str, Any]],
    practice_records: list[dict[str, Any]],
    listener_records: list[dict[str, Any]],
) -> dict[str, Any]:
    job_set = set(jobs)
    per_job: dict[str, dict[str, Any]] = {
        j: {
            "canonical_job": j,
            "label": j.replace("_", " ").title(),
            "promotion_tier": "provisional",
            "independent_reviewers": set(),
            "learner_pilot_count": 0,
            "blinded_listener_count": 0,
            "practice_reps_logged": 0,
            "local_listener_checks": {"matched": 0, "partial": 0, "missed": 0},
            "rejected_synthetic_count": 0,
        }
        for j in jobs
    }

    rejected_records = 0

    for rec in review_records:
        job = rec.get("canonical_job")
        if job not in job_set:
            continue
        if rec.get("synthetic") is True:
            per_job[job]["rejected_synthetic_count"] += 1
            rejected_records += 1
            continue
        reviewer_id = str(rec.get("reviewer_id", "")).strip()
        decision = str(rec.get("decision", "")).strip().lower()
        if reviewer_id and decision in ("supported", "confirmed", "admitted"):
            per_job[job]["independent_reviewers"].add(reviewer_id)

    for rec in practice_records:
        job = rec.get("canonical_job")
        if job not in job_set:
            continue
        if rec.get("synthetic") is True:
            per_job[job]["rejected_synthetic_count"] += 1
            rejected_records += 1
            continue
        rtype = rec.get("record_type")
        if rtype == "practice_record":
            per_job[job]["practice_reps_logged"] += 1
        elif rtype == "learner_pilot_record" and rec.get("consent_confirmed") is True:
            per_job[job]["learner_pilot_count"] += 1

    for rec in listener_records:
        job = rec.get("canonical_job")
        if job not in job_set:
            continue
        if rec.get("synthetic") is True:
            per_job[job]["rejected_synthetic_count"] += 1
            rejected_records += 1
            continue
        if rec.get("consent_confirmed") is not True:
            rejected_records += 1
            continue
        rtype = rec.get("record_type")
        if rtype == "local_listener_check":
            align = rec.get("alignment")
            if align in ("matched", "partial", "missed"):
                per_job[job]["local_listener_checks"][align] += 1
        elif rtype == "blinded_listener_outcome":
            per_job[job]["blinded_listener_count"] += 1

    rows: list[dict[str, Any]] = []
    tier_counts: Counter[str] = Counter()

    for j in jobs:
        entry = per_job[j]
        rev_count = len(entry["independent_reviewers"])
        pilot_count = entry["learner_pilot_count"]
        blinded_count = entry["blinded_listener_count"]

        if rev_count >= 2 and pilot_count >= 5 and blinded_count >= 10:
            tier = "outcome_tested"
            next_gate = "All promotion gates satisfied"
        elif rev_count >= 2 and pilot_count >= 5:
            tier = "learner_tested"
            next_gate = f"Collect {10 - blinded_count} more blinded listener outcome records"
        elif rev_count >= 2:
            tier = "independently_reviewed"
            next_gate = f"Collect {5 - pilot_count} more consented learner pilot records"
        else:
            tier = "provisional"
            next_gate = f"Complete {2 - rev_count} independent reviewer confirmation(s)"

        tier_counts[tier] += 1
        rows.append(
            {
                "canonical_job": j,
                "label": entry["label"],
                "promotion_tier": tier,
                "independent_reviewer_count": rev_count,
                "learner_pilot_count": pilot_count,
                "blinded_listener_count": blinded_count,
                "practice_reps_logged": entry["practice_reps_logged"],
                "local_listener_checks": entry["local_listener_checks"],
                "next_gate": next_gate,
            }
        )

    promoted_count = sum(1 for r in rows if r["promotion_tier"] != "provisional")
    return {
        "schema_version": "1.0",
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
        "status": "no_human_records_received" if promoted_count == 0 else "partial_or_complete_promotion",
        "claim_boundary": (
            "Fail-closed promotion manifest. Solo practice_record and informal local_listener_check "
            "entries inform speaker revision only and never promote a job beyond provisional."
        ),
        "thresholds": {
            "independently_reviewed": {"min_independent_reviewers": 2},
            "learner_tested": {"min_independent_reviewers": 2, "min_consented_learner_pilots": 5},
            "outcome_tested": {
                "min_independent_reviewers": 2,
                "min_consented_learner_pilots": 5,
                "min_blinded_listener_outcomes": 10,
            },
        },
        "summary": {
            "total_jobs": len(rows),
            "promoted_jobs": promoted_count,
            "tier_counts": {
                "provisional": tier_counts["provisional"],
                "independently_reviewed": tier_counts["independently_reviewed"],
                "learner_tested": tier_counts["learner_tested"],
                "outcome_tested": tier_counts["outcome_tested"],
            },
            "rejected_or_synthetic_records": rejected_records,
        },
        "jobs": rows,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reviews-dir", type=Path, help="Directory of independent review JSON exports")
    parser.add_argument("--practice-dir", type=Path, help="Directory of practice_record / learner_pilot JSONL/JSON files")
    parser.add_argument("--listener-dir", type=Path, help="Directory of local_listener_check / blinded_listener_outcome JSON files")
    parser.add_argument("--output", type=Path, default=ROOT / "analysis/promotion-status.json")
    args = parser.parse_args()

    jobs = load_canonical_jobs()
    manifest = evaluate_evidence(
        jobs=jobs,
        review_records=iter_json_records(args.reviews_dir),
        practice_records=iter_json_records(args.practice_dir),
        listener_records=iter_json_records(args.listener_dir),
    )

    out_path = args.output if args.output.is_absolute() else ROOT / args.output
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(
        f"Wrote {out_path.relative_to(ROOT) if out_path.is_relative_to(ROOT) else out_path}: "
        f"{manifest['summary']['promoted_jobs']}/{manifest['summary']['total_jobs']} jobs promoted "
        f"(status={manifest['status']})."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
