#!/usr/bin/env python3
"""Multi-source scouting engine for YouTube channels, search queries, and public speech archives.

Helps systematically scour YouTube and open speech portals for high-signal speaking,
debate, framing, persuasion, and rhetoric material while filtering out short clickbait
and deduplicating against already-indexed video IDs.

Examples:
  python3 scripts/scout_sources.py --list-queries
  python3 scripts/scout_sources.py --genre political_and_debate --dry-run
  python3 scripts/scout_sources.py --query "Oxford Union debate reframing" --limit 25 --out raw-material/youtube/starter-manifests/scout-demo.json
"""

from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]

SCOUTING_MATRIX: list[dict[str, Any]] = [
    {
        "id": "political-debates-reframing",
        "genre": "political_and_debate",
        "portal": "youtube",
        "query": "Oxford Union OR Munk Debates full debate speech",
        "min_duration_sec": 300,
        "why": "Live adversarial framing, premise refusal, strategic concessions, and crowd pacing.",
    },
    {
        "id": "university-rhetoric-courses",
        "genre": "rhetoric_and_courses",
        "portal": "youtube",
        "query": "MIT How to Speak OR university lecture rhetoric persuasion framing",
        "min_duration_sec": 600,
        "why": "First-principles speaking structure, classical rhetoric, and practical frameworks.",
    },
    {
        "id": "persuasion-influence-negotiation",
        "genre": "persuasion_and_influence",
        "portal": "youtube",
        "query": "Robert Cialdini OR Chris Voss OR Stanford GSB persuasion framing negotiation",
        "min_duration_sec": 300,
        "why": "Pre-suasion, tactical empathy, objection handling, and ethical influence.",
    },
    {
        "id": "propaganda-framing-literacy",
        "genre": "propaganda_and_framing",
        "portal": "youtube",
        "query": "propaganda techniques rhetorical framing analysis political speech breakdown",
        "min_duration_sec": 300,
        "why": "Spotting loaded frames, false dilemmas, card-stacking, and counter-framing moves.",
    },
    {
        "id": "technical-visual-explainers",
        "genre": "technical_explainers",
        "portal": "youtube",
        "query": "3Blue1Brown OR Veritasium OR CS50 intuition explanation",
        "min_duration_sec": 300,
        "why": "Intuition before formalism, misconception-first hooks, and visual metaphors.",
    },
    {
        "id": "open-speech-archives",
        "genre": "political_and_debate",
        "portal": "web_archive",
        "query": "American Rhetoric Top 100 Speeches / Miller Center Presidential Speeches / Hansard",
        "min_duration_sec": 0,
        "why": "100% clean punctuated historical & political transcripts — import via scripts/import_portal_transcripts.py.",
    },
]

CLICKBAIT_TERMS = (
    "#shorts",
    "shorts",
    "reaction",
    "tiktok",
    "compilation",
    "destroys in 10 seconds",
    "sigma",
)


def collect_existing_video_ids(repo_root: Path) -> set[str]:
    """Scan existing manifests and transcript indexes to avoid duplicate captures."""
    ids: set[str] = set()
    for path in (repo_root / "raw-material/youtube").rglob("*.json"):
        if "metadata" in path.parts or "cues" in path.parts:
            continue
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            continue
        if isinstance(data, list):
            for item in data:
                if isinstance(item, dict) and item.get("id"):
                    ids.add(str(item["id"]))
        elif isinstance(data, dict):
            for key in ("videos", "entries"):
                val = data.get(key)
                if not isinstance(val, list):
                    continue
                for item in val:
                    if isinstance(item, dict) and item.get("id"):
                        ids.add(str(item["id"]))
    return ids


def filter_candidates(
    entries: list[dict[str, Any]],
    existing_ids: set[str],
    min_duration_sec: int = 180,
) -> list[dict[str, Any]]:
    """Filter out duplicates, shorts/clickbait, and ultra-short clips."""
    kept: list[dict[str, Any]] = []
    seen: set[str] = set(existing_ids)
    for item in entries:
        vid = str(item.get("id") or "").strip()
        title = str(item.get("title") or "").strip()
        duration = item.get("duration")
        if not vid or vid in seen:
            continue
        low_title = title.lower()
        if any(term in low_title for term in CLICKBAIT_TERMS):
            continue
        if duration is not None and float(duration) < min_duration_sec:
            continue
        seen.add(vid)
        kept.append(
            {
                "index": len(kept) + 1,
                "id": vid,
                "title": title or f"Video {len(kept) + 1}",
                "channel": item.get("channel") or item.get("uploader") or "",
                "duration": duration,
                "url": item.get("url") or f"https://www.youtube.com/watch?v={vid}",
            }
        )
    return kept


def run_yt_search(query: str, limit: int) -> list[dict[str, Any]]:
    cmd = ["yt-dlp", "--flat-playlist", "--dump-single-json", f"ytsearch{limit}:{query}"]
    output = subprocess.check_output(cmd, text=True)
    payload = json.loads(output)
    return payload.get("entries", [])


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--list-queries", action="store_true", help="List curated Genre x Technique scouting queries")
    parser.add_argument("--genre", help="Filter curated queries by genre")
    parser.add_argument("--query", help="Run a custom YouTube search query")
    parser.add_argument("--limit", type=int, default=25, help="Max search results to inspect (default 25)")
    parser.add_argument("--min-duration", type=int, default=180, help="Minimum duration in seconds (default 180)")
    parser.add_argument("--out", type=Path, help="Optional starter-manifest JSON output path")
    parser.add_argument("--dry-run", action="store_true", help="Preview scouting commands without network calls")
    args = parser.parse_args()

    existing_ids = collect_existing_video_ids(ROOT)

    if args.list_queries or (not args.query and not args.genre):
        print(f"Indexed video IDs already in repo: {len(existing_ids)}")
        for q in SCOUTING_MATRIX:
            print(f"- [{q['genre']} | {q['portal']}] {q['id']}: {q['query']} (min={q['min_duration_sec']}s)")
        return 0

    queries = (
        [{"id": "custom", "genre": "custom", "portal": "youtube", "query": args.query, "min_duration_sec": args.min_duration}]
        if args.query
        else [q for q in SCOUTING_MATRIX if q["genre"] == args.genre]
    )
    if not queries:
        raise SystemExit(f"No scouting queries matched genre '{args.genre}'.")

    for q in queries:
        if q["portal"] != "youtube":
            print(f"[ARCHIVE] {q['id']}: {q['query']} -> import clean transcripts via scripts/import_portal_transcripts.py")
            continue
        cmd_str = f'yt-dlp --flat-playlist --dump-single-json "ytsearch{args.limit}:{q["query"]}"'
        if args.dry_run:
            print(f"[DRY-RUN] {cmd_str} (dedup against {len(existing_ids)} existing IDs, min_duration={q['min_duration_sec']}s)")
            continue
        raw_entries = run_yt_search(q["query"], args.limit)
        kept = filter_candidates(raw_entries, existing_ids, min_duration_sec=q["min_duration_sec"])
        print(f"[SCOUT] {q['id']}: kept {len(kept)}/{len(raw_entries)} unique non-clickbait candidates")
        if args.out:
            out_path = args.out if args.out.is_absolute() else ROOT / args.out
            out_path.parent.mkdir(parents=True, exist_ok=True)
            manifest = {
                "slug": out_path.stem,
                "title": f"Scouted Wave: {q['query']}",
                "genre": q["genre"],
                "videos": kept,
            }
            out_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            print(f"Wrote candidate starter manifest: {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
