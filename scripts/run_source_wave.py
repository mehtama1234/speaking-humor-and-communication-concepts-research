#!/usr/bin/env python3
"""One-command orchestrator for ingesting a new YouTube or non-YouTube source wave.

Reads analysis/multi-portal-expansion-plan.json and executes:
  1. Channel manifest capture (for YouTube waves) or portal transcript import
  2. Stratified starter-manifest selection (20-40 evenly spaced items)
  3. Slim-metadata transcript capture (default ~2KB metadata per item)
  4. Unified Speaking Studio bundle rebuild + repo validation

Use --dry-run to inspect the exact pipeline steps without network calls.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
PLAN_PATH = ROOT / "analysis/multi-portal-expansion-plan.json"


def load_wave(slug: str) -> dict[str, Any]:
    plan = json.loads(PLAN_PATH.read_text(encoding="utf-8"))
    for w in plan.get("waves", []):
        if w["slug"] == slug:
            return w
    available = ", ".join(w["slug"] for w in plan.get("waves", []))
    raise SystemExit(f"Unknown wave slug '{slug}'. Available: {available}")


def build_stratified_starter(manifest_path: Path, starter_out: Path, wave: dict[str, Any]) -> int:
    """Select target_sample_size evenly distributed videos from a flat channel manifest."""
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    entries = data.get("entries", data.get("videos", []))
    target = int(wave.get("target_sample_size", 25))
    if not entries:
        raise SystemExit(f"No entries found in {manifest_path}")
    if len(entries) <= target:
        picked = entries
    else:
        step = len(entries) / target
        picked = [entries[int(i * step)] for i in range(target)]
    normalized = []
    for idx, item in enumerate(picked, 1):
        vid = item["id"]
        normalized.append(
            {
                "index": idx,
                "id": vid,
                "title": item.get("title") or f"Video {idx}",
                "url": item.get("url") or f"https://www.youtube.com/watch?v={vid}",
            }
        )
    starter = {
        "slug": wave["slug"],
        "title": wave["title"],
        "genre": wave["genre"],
        "source_url": wave["url"],
        "selection_method": f"stratified_uniform_{len(normalized)}_of_{len(entries)}",
        "videos": normalized,
    }
    starter_out.parent.mkdir(parents=True, exist_ok=True)
    starter_out.write_text(json.dumps(starter, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return len(normalized)


def run_step(cmd: list[str], *, dry_run: bool) -> None:
    printable = " ".join(cmd)
    print(f"[{'DRY-RUN' if dry_run else 'RUN'}] {printable}")
    if not dry_run:
        subprocess.run(cmd, cwd=ROOT, check=True)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--slug", help="Wave slug from analysis/multi-portal-expansion-plan.json")
    parser.add_argument("--list", action="store_true", help="List all planned waves and exit")
    parser.add_argument("--input-dir", type=Path, help="Local transcript directory (required for non-YouTube portals)")
    parser.add_argument("--dry-run", action="store_true", help="Print commands without executing network/write steps")
    parser.add_argument("--skip-studio-rebuild", action="store_true", help="Skip rebuilding Speaking Practice Studio bundle")
    args = parser.parse_args()

    plan = json.loads(PLAN_PATH.read_text(encoding="utf-8"))
    if args.list or not args.slug:
        for w in plan["waves"]:
            print(f"- {w['slug']} [{w['wave']} | {w['portal']} | {w['genre']}] — {w['title']} (n={w['target_sample_size']})")
        return 0

    wave = load_wave(args.slug)
    py = sys.executable

    print(f"=== Source Wave: {wave['slug']} ({wave['title']}) ===")
    print(f"Genre: {wave['genre']} | Portal: {wave['portal']} | Target sample: {wave['target_sample_size']}")
    print(f"Expected novel themes: {', '.join(wave.get('expected_novel_themes', []))}")

    if wave["portal"] == "youtube":
        channel_manifest = ROOT / "raw-material/youtube/channels" / f"{wave['slug']}.json"
        starter_manifest = ROOT / "raw-material/youtube/starter-manifests" / f"{wave['slug']}.json"
        run_step(
            [py, "scripts/capture_youtube_channel_manifest.py", "--url", wave["url"], "--slug", wave["slug"]],
            dry_run=args.dry_run,
        )
        if args.dry_run:
            print(f"[DRY-RUN] build_stratified_starter({channel_manifest.relative_to(ROOT)} -> {starter_manifest.relative_to(ROOT)}, n={wave['target_sample_size']})")
        else:
            count = build_stratified_starter(channel_manifest, starter_manifest, wave)
            print(f"Selected {count} stratified videos into {starter_manifest.relative_to(ROOT)}")
        run_step(
            [py, "scripts/download_youtube_playlist_transcripts.py", "--manifest", str(starter_manifest.relative_to(ROOT))],
            dry_run=args.dry_run,
        )
    else:
        if not args.input_dir and not args.dry_run:
            raise SystemExit(f"Non-YouTube portal '{wave['portal']}' requires --input-dir /path/to/transcripts")
        in_dir = str(args.input_dir or Path("/path/to/transcripts"))
        run_step(
            [
                py,
                "scripts/import_portal_transcripts.py",
                "--portal",
                wave["portal"],
                "--slug",
                wave["slug"],
                "--input-dir",
                in_dir,
                "--title",
                wave["title"],
                "--source-url",
                wave.get("url", ""),
            ],
            dry_run=args.dry_run,
        )

    if not args.skip_studio_rebuild:
        run_step([py, "scripts/discover_novel_patterns.py"], dry_run=args.dry_run)
        run_step([py, "scripts/run_deep_cross_corpus_analysis.py"], dry_run=args.dry_run)
        run_step([py, "scripts/run_deep_discourse_miner.py"], dry_run=args.dry_run)
        run_step([py, "scripts/build_master_speaking_architecture.py"], dry_run=args.dry_run)
        run_step([py, "scripts/build_speaking_studio_bundle.py"], dry_run=args.dry_run)
        run_step(["bash", "scripts/validate_all.sh"], dry_run=args.dry_run)

    print("Wave pipeline complete.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
