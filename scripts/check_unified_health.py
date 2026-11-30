#!/usr/bin/env python3
"""One-command unified health checker across both speaking repositories."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

ATLAS_ROOT = Path(__file__).resolve().parents[1]
ANALYSIS_ROOT = Path(
    os.environ.get(
        "SPEAKING_ANALYSIS_REPO",
        str(ATLAS_ROOT.parent / "best-speech-analysis"),
    )
)


def run_check(label: str, cmd: list[str], cwd: Path) -> bool:
    proc = subprocess.run(cmd, cwd=cwd, text=True, capture_output=True)
    ok = proc.returncode == 0
    mark = "PASS" if ok else "FAIL"
    print(f"[{mark}] {label}")
    if not ok:
        if proc.stdout.strip():
            print("  stdout:", proc.stdout.strip().splitlines()[-1])
        if proc.stderr.strip():
            print("  stderr:", proc.stderr.strip().splitlines()[-1])
    return ok


def main() -> int:
    py = sys.executable
    checks: list[tuple[str, list[str], Path]] = [
        ("atlas: validate_all.sh", ["bash", "scripts/validate_all.sh"], ATLAS_ROOT),
        ("atlas: validate_unified_integration.py", [py, "scripts/validate_unified_integration.py"], ATLAS_ROOT),
        ("atlas: audit_speaking_release.py", [py, "scripts/audit_speaking_release.py"], ATLAS_ROOT),
    ]

    if ANALYSIS_ROOT.is_dir():
        checks.extend(
            [
                ("analysis: validate_end_to_end_status.py", [py, "scripts/validate_end_to_end_status.py"], ANALYSIS_ROOT),
                ("analysis: validate_external_review_launch_manifest.py", [py, "scripts/validate_external_review_launch_manifest.py"], ANALYSIS_ROOT),
                ("analysis: validate_wave2_crosswalk_snapshot.py", [py, "scripts/validate_wave2_crosswalk_snapshot.py"], ANALYSIS_ROOT),
                ("analysis: validate_shared_evidence_model.py", [py, "scripts/validate_shared_evidence_model.py"], ANALYSIS_ROOT),
                ("analysis: validate_native_client_contracts.py", [py, "scripts/validate_native_client_contracts.py"], ANALYSIS_ROOT),
                ("analysis: validate_autonomous_claim_boundaries.py", [py, "scripts/validate_autonomous_claim_boundaries.py"], ANALYSIS_ROOT),
                ("analysis: validate_autonomous_media_recovery.py", [py, "scripts/validate_autonomous_media_recovery.py"], ANALYSIS_ROOT),
            ]
        )
    else:
        print(f"[SKIP] best-speech-analysis not found at {ANALYSIS_ROOT}")

    passed = sum(1 for label, cmd, cwd in checks if run_check(label, cmd, cwd))
    total = len(checks)
    print(f"\nUnified Health Scorecard: {passed}/{total} checks passed.")
    return 0 if passed == total else 1


if __name__ == "__main__":
    raise SystemExit(main())
