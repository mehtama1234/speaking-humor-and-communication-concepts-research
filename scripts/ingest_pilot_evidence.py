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
    *,
    allow_dry_run_synthetic: bool = False,
) -> dict[str, Any]:
    job_set = set(jobs)
    per_job: dict[str, dict[str, Any]] = {
        j: {
            "canonical_job": j,
            "label": j.replace("_", " ").title(),
            "promotion_tier": "provisional",
            "independent_reviewers": set(),
            "learner_participants": set(),
            "blinded_evaluations": set(),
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
        if rec.get("synthetic") is True and not allow_dry_run_synthetic:
            per_job[job]["rejected_synthetic_count"] += 1
            rejected_records += 1
            continue
        reviewer_id = str(rec.get("reviewer_id", "")).strip()
        decision = str(rec.get("decision", "")).strip().lower()
        if reviewer_id and decision in ("supported", "confirmed", "admitted"):
            per_job[job]["independent_reviewers"].add(reviewer_id)

    for idx, rec in enumerate(practice_records):
        job = rec.get("canonical_job")
        if job not in job_set:
            continue
        if rec.get("synthetic") is True and not allow_dry_run_synthetic:
            per_job[job]["rejected_synthetic_count"] += 1
            rejected_records += 1
            continue
        rtype = rec.get("record_type")
        if rtype == "practice_record":
            per_job[job]["practice_reps_logged"] += 1
        elif rtype == "learner_pilot_record":
            if rec.get("consent_confirmed") is not True:
                rejected_records += 1
                continue
            participant_id = str(rec.get("participant_id", "")).strip()
            dedup_key = participant_id if participant_id else f"__idx_{idx}"
            per_job[job]["learner_participants"].add(dedup_key)

    for idx, rec in enumerate(listener_records):
        job = rec.get("canonical_job")
        if job not in job_set:
            continue
        if rec.get("synthetic") is True and not allow_dry_run_synthetic:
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
            listener_key = str(rec.get("listener_id") or rec.get("blinding_id") or "").strip()
            stimulus_id = str(rec.get("stimulus_id", "")).strip()
            dedup_key = (listener_key if listener_key else f"__idx_{idx}", stimulus_id)
            per_job[job]["blinded_evaluations"].add(dedup_key)

    rows: list[dict[str, Any]] = []
    tier_counts: Counter[str] = Counter()

    for j in jobs:
        entry = per_job[j]
        rev_count = len(entry["independent_reviewers"])
        pilot_count = len(entry["learner_participants"])
        blinded_count = len(entry["blinded_evaluations"])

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


def _job_row(manifest: dict[str, Any], canonical_job: str) -> dict[str, Any]:
    for row in manifest["jobs"]:
        if row["canonical_job"] == canonical_job:
            return row
    raise KeyError(f"Job not found in manifest: {canonical_job}")


def verify_promotion_gates(jobs: list[str], registry_path: Path) -> tuple[bool, list[dict[str, Any]]]:
    """Run 7 in-memory promotion gate invariants without mutating disk state."""
    target_job = jobs[0] if jobs else "opening"
    results: list[dict[str, Any]] = []

    def record_check(index: int, name: str, passed: bool, detail: str) -> None:
        results.append({"invariant": index, "name": name, "passed": passed, "detail": detail})

    # Synthetic cohort fixtures (always marked synthetic=True)
    reviews_1 = [
        {
            "record_type": "independent_review_record",
            "reviewer_id": "dryrun-REV-01",
            "canonical_job": target_job,
            "decision": "supported",
            "synthetic": True,
        }
    ]
    reviews_2 = reviews_1 + [
        {
            "record_type": "independent_review_record",
            "reviewer_id": "dryrun-REV-02",
            "canonical_job": target_job,
            "decision": "confirmed",
            "synthetic": True,
        }
    ]
    learners_dup = [
        {
            "record_type": "learner_pilot_record",
            "participant_id": "dryrun-LRN-01",
            "canonical_job": target_job,
            "consent_confirmed": True,
            "synthetic": True,
        }
        for _ in range(5)
    ]
    learners_5 = [
        {
            "record_type": "learner_pilot_record",
            "participant_id": f"dryrun-LRN-{i:02d}",
            "canonical_job": target_job,
            "consent_confirmed": True,
            "synthetic": True,
        }
        for i in range(1, 6)
    ]
    listeners_dup = [
        {
            "record_type": "blinded_listener_outcome",
            "listener_id": "dryrun-BLD-01",
            "stimulus_id": f"STIM-{target_job}-X",
            "canonical_job": target_job,
            "clarity_alignment": "matched",
            "consent_confirmed": True,
            "synthetic": True,
        }
        for _ in range(10)
    ]
    listeners_10 = [
        {
            "record_type": "blinded_listener_outcome",
            "listener_id": f"dryrun-BLD-{i:02d}",
            "stimulus_id": f"STIM-{target_job}-{'X' if i % 2 == 1 else 'Y'}",
            "canonical_job": target_job,
            "clarity_alignment": "matched",
            "consent_confirmed": True,
            "synthetic": True,
        }
        for i in range(1, 11)
    ]

    # 1. Empty intake -> 0/18 promoted, all 18 provisional
    m1 = evaluate_evidence(jobs, [], [], [])
    ok1 = (
        m1["summary"]["total_jobs"] == 18
        and m1["summary"]["promoted_jobs"] == 0
        and m1["summary"]["tier_counts"]["provisional"] == 18
    )
    record_check(
        1,
        "empty_intake_remains_provisional",
        ok1,
        f"promoted={m1['summary']['promoted_jobs']}/18 provisional={m1['summary']['tier_counts']['provisional']}",
    )

    # 2. Non-promotional noise -> 0/18 promoted
    noise_practice = [
        {"record_type": "practice_record", "canonical_job": target_job, "synthetic": False},
        {"record_type": "practice_record", "canonical_job": target_job, "synthetic": False},
        {
            "record_type": "learner_pilot_record",
            "participant_id": "unconsented-01",
            "canonical_job": target_job,
            "consent_confirmed": False,
            "synthetic": False,
        },
    ]
    noise_listener = [
        {
            "record_type": "local_listener_check",
            "canonical_job": target_job,
            "alignment": "matched",
            "consent_confirmed": True,
            "synthetic": False,
        },
        {
            "record_type": "blinded_listener_outcome",
            "listener_id": "unconsented-BLD-01",
            "stimulus_id": f"STIM-{target_job}-X",
            "canonical_job": target_job,
            "consent_confirmed": False,
            "synthetic": False,
        },
    ]
    m2 = evaluate_evidence(jobs, [], noise_practice, noise_listener)
    row2 = _job_row(m2, target_job)
    ok2 = (
        m2["summary"]["promoted_jobs"] == 0
        and m2["summary"]["tier_counts"]["provisional"] == 18
        and row2["practice_reps_logged"] == 2
        and row2["local_listener_checks"]["matched"] == 1
    )
    record_check(
        2,
        "non_promotional_noise_never_promotes",
        ok2,
        f"promoted={m2['summary']['promoted_jobs']}/18 practice_reps={row2['practice_reps_logged']} local_matched={row2['local_listener_checks']['matched']}",
    )

    # 3. Synthetic rejection in production mode -> 0/18 promoted & rejected_or_synthetic_records == 17
    m3 = evaluate_evidence(jobs, reviews_2, learners_5, listeners_10, allow_dry_run_synthetic=False)
    ok3 = (
        m3["summary"]["promoted_jobs"] == 0
        and m3["summary"]["tier_counts"]["provisional"] == 18
        and m3["summary"]["rejected_or_synthetic_records"] == 17
    )
    record_check(
        3,
        "synthetic_rejected_in_production_mode",
        ok3,
        f"promoted={m3['summary']['promoted_jobs']}/18 rejected_or_synthetic={m3['summary']['rejected_or_synthetic_records']}",
    )

    # 4. Gate 2 (independently_reviewed): 1 reviewer stays provisional; 2 distinct promotes
    m4_one = evaluate_evidence(jobs, reviews_1, [], [], allow_dry_run_synthetic=True)
    m4_two = evaluate_evidence(jobs, reviews_2, [], [], allow_dry_run_synthetic=True)
    r4_one = _job_row(m4_one, target_job)
    r4_two = _job_row(m4_two, target_job)
    ok4 = (
        r4_one["promotion_tier"] == "provisional"
        and m4_one["summary"]["promoted_jobs"] == 0
        and r4_two["promotion_tier"] == "independently_reviewed"
        and m4_two["summary"]["promoted_jobs"] == 1
    )
    record_check(
        4,
        "gate2_independently_reviewed",
        ok4,
        f"1_rev={r4_one['promotion_tier']} 2_rev={r4_two['promotion_tier']}",
    )

    # 5. Gate 3 (learner_tested): duplicate participant_id blocked; 5 distinct promotes
    m5_dup = evaluate_evidence(jobs, reviews_2, learners_dup, [], allow_dry_run_synthetic=True)
    m5_ok = evaluate_evidence(jobs, reviews_2, learners_5, [], allow_dry_run_synthetic=True)
    r5_dup = _job_row(m5_dup, target_job)
    r5_ok = _job_row(m5_ok, target_job)
    ok5 = (
        r5_dup["promotion_tier"] == "independently_reviewed"
        and r5_dup["learner_pilot_count"] == 1
        and r5_ok["promotion_tier"] == "learner_tested"
        and r5_ok["learner_pilot_count"] == 5
    )
    record_check(
        5,
        "gate3_learner_tested_deduplicated",
        ok5,
        f"dup_5={r5_dup['promotion_tier']}({r5_dup['learner_pilot_count']}) distinct_5={r5_ok['promotion_tier']}({r5_ok['learner_pilot_count']})",
    )

    # 6. Gate 4 (outcome_tested): duplicate listener blocked; 10 distinct promotes
    m6_dup = evaluate_evidence(jobs, reviews_2, learners_5, listeners_dup, allow_dry_run_synthetic=True)
    m6_ok = evaluate_evidence(jobs, reviews_2, learners_5, listeners_10, allow_dry_run_synthetic=True)
    r6_dup = _job_row(m6_dup, target_job)
    r6_ok = _job_row(m6_ok, target_job)
    ok6 = (
        r6_dup["promotion_tier"] == "learner_tested"
        and r6_dup["blinded_listener_count"] == 1
        and r6_ok["promotion_tier"] == "outcome_tested"
        and r6_ok["blinded_listener_count"] == 10
        and m6_ok["summary"]["promoted_jobs"] == 1
    )
    record_check(
        6,
        "gate4_outcome_tested_deduplicated",
        ok6,
        f"dup_10={r6_dup['promotion_tier']}({r6_dup['blinded_listener_count']}) distinct_10={r6_ok['promotion_tier']}({r6_ok['blinded_listener_count']})",
    )

    # 7. Live production registry integrity check on disk
    if registry_path.is_file():
        live = json.loads(registry_path.read_text(encoding="utf-8"))
        live_summary = live.get("summary", {})
        live_promoted = live_summary.get("promoted_jobs")
        live_provisional = live_summary.get("tier_counts", {}).get("provisional")
        ok7 = live_promoted == 0 and live_provisional == 18
        detail7 = f"file={registry_path.name} promoted={live_promoted} provisional={live_provisional}"
    else:
        ok7 = False
        detail7 = f"missing registry file: {registry_path}"
    record_check(7, "live_registry_0_of_18_provisional", ok7, detail7)

    return all(r["passed"] for r in results), results


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reviews-dir", type=Path, help="Directory of independent review JSON exports")
    parser.add_argument("--practice-dir", type=Path, help="Directory of practice_record / learner_pilot JSONL/JSON files")
    parser.add_argument("--listener-dir", type=Path, help="Directory of local_listener_check / blinded_listener_outcome JSON files")
    parser.add_argument("--output", type=Path, default=ROOT / "analysis/promotion-status.json")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Evaluate evidence and print JSON report to stdout without writing --output.",
    )
    parser.add_argument(
        "--verify-promotion-gates",
        action="store_true",
        help="Run self-contained 7-invariant promotion gate verification strictly in memory without mutating --output.",
    )
    args = parser.parse_args()

    jobs = load_canonical_jobs()
    out_path = args.output if args.output.is_absolute() else ROOT / args.output

    if args.verify_promotion_gates:
        all_passed, checks = verify_promotion_gates(jobs=jobs, registry_path=out_path)
        for c in checks:
            status = "PASS" if c["passed"] else "FAIL"
            print(f"[{status}] Invariant {c['invariant']}/7 ({c['name']}): {c['detail']}")
        passed_count = sum(1 for c in checks if c["passed"])
        print(
            f"Promotion gate dry-run verification: {passed_count}/{len(checks)} invariants passed "
            f"(production registry untouched)."
        )
        return 0 if all_passed else 1

    manifest = evaluate_evidence(
        jobs=jobs,
        review_records=iter_json_records(args.reviews_dir),
        practice_records=iter_json_records(args.practice_dir),
        listener_records=iter_json_records(args.listener_dir),
    )

    if args.dry_run:
        print(json.dumps(manifest, indent=2, ensure_ascii=False))
        return 0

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
