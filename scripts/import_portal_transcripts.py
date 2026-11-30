#!/usr/bin/env python3
"""Import non-YouTube portal transcripts (podcasts, debates, earnings calls, keynotes).

Normalizes .vtt, .srt, .txt, or .json transcript files from a local input directory
into the same folder contract used by the YouTube pipeline:

  raw-material/<portal>/transcripts/<slug>/clean/<index>-<id>.txt
  raw-material/<portal>/transcripts/<slug>/cues/<index>-<id>.json
  raw-material/<portal>/transcripts/<slug>/transcript-index.json
  raw-material/<portal>/transcripts/<slug>/summary.json
  raw-material/<portal>/metadata/<slug>/<index>-<id>.json
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any


TIME_RE = re.compile(
    r"(?P<start>(?:\d{2}:)?\d{2}:\d{2}[.,]\d{3})\s*-->\s*(?P<end>(?:\d{2}:)?\d{2}:\d{2}[.,]\d{3})"
)


def parse_timestamp(ts: str) -> float:
    ts = ts.replace(",", ".")
    parts = ts.split(":")
    if len(parts) == 2:
        return int(parts[0]) * 60 + float(parts[1])
    return int(parts[0]) * 3600 + int(parts[1]) * 60 + float(parts[2])


def parse_vtt_or_srt(text: str) -> tuple[str, list[dict[str, Any]]]:
    cues: list[dict[str, Any]] = []
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        m = TIME_RE.search(lines[i])
        if not m:
            i += 1
            continue
        start = parse_timestamp(m.group("start"))
        end = parse_timestamp(m.group("end"))
        i += 1
        chunk: list[str] = []
        while i < len(lines) and lines[i].strip():
            clean_line = re.sub(r"<[^>]+>", "", lines[i]).strip()
            if clean_line:
                chunk.append(clean_line)
            i += 1
        cue_text = " ".join(chunk).strip()
        if cue_text:
            cues.append({"start": round(start, 3), "end": round(end, 3), "text": cue_text})
    clean_text = "\n".join(c["text"] for c in cues) + ("\n" if cues else "")
    return clean_text, cues


def parse_input_file(path: Path) -> tuple[str, list[dict[str, Any]]]:
    suffix = path.suffix.lower()
    raw = path.read_text(encoding="utf-8")
    if suffix in (".vtt", ".srt"):
        return parse_vtt_or_srt(raw)
    if suffix == ".json":
        payload = json.loads(raw)
        if isinstance(payload, list):
            cues = [
                {
                    "start": float(item.get("start", 0.0)),
                    "end": float(item.get("end", 0.0)),
                    "text": str(item.get("text", "")).strip(),
                }
                for item in payload
                if str(item.get("text", "")).strip()
            ]
            clean = "\n".join(c["text"] for c in cues) + ("\n" if cues else "")
            return clean, cues
        text = str(payload.get("text", "")).strip()
        return (text + "\n" if text else ""), ([{"start": 0.0, "end": 0.0, "text": text}] if text else [])
    # Plain text fallback: split into paragraph cues
    paras = [re.sub(r"\s+", " ", p).strip() for p in raw.split("\n\n") if p.strip()]
    cues = [{"start": 0.0, "end": 0.0, "text": p} for p in paras]
    clean = "\n".join(paras) + ("\n" if paras else "")
    return clean, cues


def import_portal_dir(
    repo_root: Path,
    portal: str,
    slug: str,
    input_dir: Path,
    title: str,
    source_url: str = "",
) -> dict[str, Any]:
    raw_portal = repo_root / "raw-material" / portal
    base = raw_portal / "transcripts" / slug
    clean_dir = base / "clean"
    cues_dir = base / "cues"
    meta_dir = raw_portal / "metadata" / slug
    for d in (clean_dir, cues_dir, meta_dir):
        d.mkdir(parents=True, exist_ok=True)

    files = sorted(
        p for p in input_dir.iterdir() if p.is_file() and p.suffix.lower() in (".vtt", ".srt", ".txt", ".json")
    )
    records: list[dict[str, Any]] = []
    for idx, src in enumerate(files, 1):
        item_id = re.sub(r"[^a-zA-Z0-9_-]+", "-", src.stem).strip("-") or f"item-{idx}"
        clean_text, cues = parse_input_file(src)
        clean_path = clean_dir / f"{idx:03d}-{item_id}.txt"
        cue_path = cues_dir / f"{idx:03d}-{item_id}.json"
        meta_path = meta_dir / f"{idx:03d}-{item_id}.json"

        clean_path.write_text(clean_text, encoding="utf-8")
        cue_path.write_text(json.dumps(cues, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        meta = {
            "id": item_id,
            "portal": portal,
            "slug": slug,
            "title": src.stem.replace("-", " ").replace("_", " ").strip(),
            "source_url": source_url,
            "source_file": src.name,
            "_metadata_profile": "slim_v1",
        }
        meta_path.write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        records.append(
            {
                "id": item_id,
                "portal": portal,
                "slug": slug,
                "index": idx,
                "title": meta["title"],
                "url": source_url,
                "clean_txt": str(clean_path.relative_to(repo_root)),
                "cue_json": str(cue_path.relative_to(repo_root)),
                "word_count": len(clean_text.split()),
                "cue_count": len(cues),
                "transcript_status": "available" if clean_text.strip() else "missing",
            }
        )

    summary = {
        "portal": portal,
        "slug": slug,
        "title": title,
        "items": len(records),
        "available_transcripts": sum(r["transcript_status"] == "available" for r in records),
        "total_words": sum(r["word_count"] for r in records),
        "total_cues": sum(r["cue_count"] for r in records),
    }
    (base / "transcript-index.json").write_text(json.dumps(records, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (base / "summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return summary


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--portal", required=True, help="Portal slug, e.g. podcast, debate, keynote, earnings")
    parser.add_argument("--slug", required=True, help="Wave slug, e.g. oxford-union-wave-3")
    parser.add_argument("--input-dir", type=Path, required=True, help="Directory containing .vtt/.srt/.txt/.json transcripts")
    parser.add_argument("--title", required=True, help="Human-readable corpus title")
    parser.add_argument("--source-url", default="", help="Optional portal/channel URL")
    parser.add_argument("--repo-root", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()

    summary = import_portal_dir(
        repo_root=args.repo_root.resolve(),
        portal=args.portal,
        slug=args.slug,
        input_dir=args.input_dir.resolve(),
        title=args.title,
        source_url=args.source_url,
    )
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
