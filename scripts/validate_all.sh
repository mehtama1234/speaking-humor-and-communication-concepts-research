#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"

cd "${REPO_ROOT}"

node scripts/validate_site_data.js
node scripts/validate_markdown_refs.js
node scripts/validate_analysis_move_first.js
node --check site/data.js
node --check site/app.js
node --check site/studio.js
node --check site/acoustic-mirror.js
node --check site/speech-diagnostic.js
node --check site/war-room-brief.js
node --check site/studio-exports.js
node --check site/red-team-coach.js
node --check site/mastery-tracker.js
node --check site/teleprompter-coach.js
node --check site/sw.js
python3 scripts/ingest_pilot_evidence.py --verify-promotion-gates

echo "All validation checks passed."
