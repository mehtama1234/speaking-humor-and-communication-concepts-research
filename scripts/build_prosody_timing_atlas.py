#!/usr/bin/env python3
"""Empirical Prosody & Turn-Timing Atlas across 505 Timestamped Transcripts.

Computes descriptive, non-judgmental prosody and turn-timing percentile bands
from all 505 timestamped local transcripts:
  - 25 sub-second-timestamped Oyez SCOTUS oral arguments
    (raw-material/portals/oyez-scotus/turns/*.json)
  - 480 timestamped YouTube transcripts across 14 corpora
    (raw-material/youtube/transcripts/*/{clean,cues,raw-vtt})

Explicitly records the 3 untimed primary portals (govinfo-congress, cpd-debates,
millercenter-speeches; 80 files, 0 timed turns) as untimed rather than
fabricating timing estimates.

Outputs:
  - analysis/prosody-timing-atlas.json
  - analysis/prosody-timing-atlas.md

Epistemic status: provisional (0/18 communication jobs promoted). Reports
empirical WPM, pause, and turn-duration percentile bands only — never
confidence, charisma, persuasion, authority, or warmth scores.
"""

from __future__ import annotations

import json
import math
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
OYEZ_TURNS_DIR = ROOT / "raw-material" / "portals" / "oyez-scotus" / "turns"
PORTALS_ROOT = ROOT / "raw-material" / "portals"
YOUTUBE_ROOT = ROOT / "raw-material" / "youtube" / "transcripts"
PROMOTION_STATUS_PATH = ROOT / "analysis" / "promotion-status.json"
OUT_JSON = ROOT / "analysis" / "prosody-timing-atlas.json"
OUT_MD = ROOT / "analysis" / "prosody-timing-atlas.md"

SCOTUS_JUSTICE_TOKENS: frozenset[str] = frozenset(
    {
        "roberts",
        "thomas",
        "alito",
        "sotomayor",
        "kagan",
        "gorsuch",
        "kavanaugh",
        "barrett",
        "jackson",
        "breyer",
        "ginsburg",
        "scalia",
        "kennedy",
    }
)

YOUTUBE_CORPUS_TO_ARENA: dict[str, str] = {
    "ted-wave-2-starter": "motivational_keynote",
    "toastmasters-wave-1": "motivational_keynote",
    "alexander-lyon-wave-1": "executive_qa",
    "jefferson-fisher-wave-1": "executive_qa",
    "think-fast-talk-smart-wave-1": "executive_qa",
    "ultraspeaking-wave-1": "executive_qa",
    "vinh-giang-wave-1": "executive_qa",
    "chad-littlefield-wave-1": "executive_qa",
    "charisma-on-command-wave-1": "executive_qa",
    "ali-siddiq-wave-2": "standup_storytelling",
    "dry-bar-comedy-wave-2-starter": "standup_storytelling",
    "stand-up-studios-wave-3-starter": "standup_storytelling",
    "andrew-tarvin-wave-1": "standup_storytelling",
    "matthew-dicks-wave-1": "standup_storytelling",
}

TIMESTAMPED_ARENAS: list[tuple[str, str]] = [
    ("courtroom_cross_exam", "Courtroom Cross-Exam (SCOTUS)"),
    ("motivational_keynote", "Motivational Keynote"),
    ("executive_qa", "Executive Q&A"),
    ("standup_storytelling", "Stand-up & Storytelling"),
]
ARENA_LABELS: dict[str, str] = dict(TIMESTAMPED_ARENAS)

UNTIMED_PORTAL_SLUGS: tuple[str, ...] = (
    "govinfo-congress",
    "cpd-debates",
    "millercenter-speeches",
)

FORBIDDEN_SCORE_KEYS: frozenset[str] = frozenset(
    {
        "confidence_score",
        "charisma_score",
        "persuasion_score",
        "authority_score",
        "warmth_score",
    }
)

VTT_WORD_TAG_RE = re.compile(r"<(\d{2}):(\d{2}):(\d{2}\.\d{3})><c>")
CUTOFF_END_RE = re.compile(r"--\s*$")

MIN_YOUTUBE_SPAN_SEC = 15.0
MIN_YOUTUBE_WORDS = 30
MIN_VTT_TAGS_FOR_WORD_MODE = 20
VTT_PAUSE_MIN_SEC = 1.0
VTT_PAUSE_MAX_SEC = 15.0
CUE_PAUSE_MIN_SEC = 0.6
CUE_PAUSE_MAX_SEC = 15.0
OYEZ_WPM_MIN_DUR_SEC = 2.0
OYEZ_WPM_MIN_WORDS = 5


def percentile(sorted_vals: list[float], pct: float) -> float | None:
    """Linear-interpolation percentile on a pre-sorted list."""
    if not sorted_vals:
        return None
    if len(sorted_vals) == 1:
        return sorted_vals[0]
    k = (len(sorted_vals) - 1) * (pct / 100.0)
    lo = math.floor(k)
    hi = math.ceil(k)
    if lo == hi:
        return sorted_vals[lo]
    return sorted_vals[lo] + (sorted_vals[hi] - sorted_vals[lo]) * (k - lo)


def summarize_percentiles(
    values: list[float],
    pcts: tuple[int, ...] = (10, 25, 50, 75, 90),
    digits: int = 2,
    include_minmax: bool = False,
) -> dict[str, Any]:
    """Build a deterministic percentile summary dict."""
    s = sorted(values)
    out: dict[str, Any] = {"n": len(s)}
    if include_minmax:
        out["min"] = round(s[0], digits) if s else None
    for p in pcts:
        val = percentile(s, float(p))
        out[f"p{p}"] = round(val, digits) if val is not None else None
    if include_minmax:
        out["max"] = round(s[-1], digits) if s else None
    return out


def classify_scotus_role(speaker: str) -> str:
    tokens = set(re.findall(r"[a-z]+", speaker.lower()))
    if tokens & SCOTUS_JUSTICE_TOKENS:
        return "scotus_justice"
    return "scotus_advocate"


def load_promotion_status() -> tuple[int, int]:
    """Read analysis/promotion-status.json and enforce fail-closed 0/18 gate."""
    data = json.loads(PROMOTION_STATUS_PATH.read_text(encoding="utf-8"))
    summary = data.get("summary", {})
    promoted = summary.get("promoted_jobs")
    total = summary.get("total_jobs")
    if type(promoted) is not int or promoted != 0:
        raise ValueError(f"Expected promoted_jobs == 0 (int), got {promoted!r}")
    if type(total) is not int or total != 18:
        raise ValueError(f"Expected total_jobs == 18 (int), got {total!r}")
    return promoted, total


def analyze_oyez() -> tuple[dict[str, Any], dict[str, Any]]:
    """Parse all 25 sub-second Oyez SCOTUS turn files."""
    files = sorted(OYEZ_TURNS_DIR.glob("*.json"))
    if len(files) != 25:
        raise ValueError(f"Expected 25 Oyez turn files, found {len(files)}")

    total_turns = 0
    opening_starts: list[float] = []
    zero_gap_switches = 0
    positive_gap_switches = 0
    negative_overlap_switches = 0

    overall_durations: list[float] = []
    overall_wpms: list[float] = []
    overall_lt_1s = 0
    overall_lt_2s = 0
    overall_cutoffs = 0

    role_data: dict[str, dict[str, Any]] = {
        "scotus_justice": {
            "turns": 0,
            "timed_turns": 0,
            "words": 0,
            "durations": [],
            "wpms": [],
            "lt_1s": 0,
            "lt_2s": 0,
            "cutoffs": 0,
        },
        "scotus_advocate": {
            "turns": 0,
            "timed_turns": 0,
            "words": 0,
            "durations": [],
            "wpms": [],
            "lt_1s": 0,
            "lt_2s": 0,
            "cutoffs": 0,
        },
    }

    for path in files:
        turns = json.loads(path.read_text(encoding="utf-8"))
        if turns and turns[0].get("start_seconds") is not None:
            opening_starts.append(float(turns[0]["start_seconds"]))

        prev_end: float | None = None
        prev_speaker: str | None = None

        for turn in turns:
            total_turns += 1
            speaker = str(turn.get("speaker", "")).strip()
            text = str(turn.get("text", "")).strip()
            role = classify_scotus_role(speaker)
            rd = role_data[role]
            rd["turns"] += 1

            words = len(text.split())
            rd["words"] += words

            is_cutoff = bool(CUTOFF_END_RE.search(text))
            if is_cutoff:
                overall_cutoffs += 1
                rd["cutoffs"] += 1

            start_s = turn.get("start_seconds")
            end_s = turn.get("end_seconds")

            if (
                prev_end is not None
                and prev_speaker is not None
                and speaker != prev_speaker
                and start_s is not None
            ):
                gap = round(float(start_s) - prev_end, 4)
                if gap == 0.0:
                    zero_gap_switches += 1
                elif gap > 0.0:
                    positive_gap_switches += 1
                else:
                    negative_overlap_switches += 1

            if start_s is not None and end_s is not None:
                dur = float(end_s) - float(start_s)
                if dur > 0.0:
                    overall_durations.append(dur)
                    rd["durations"].append(dur)
                    rd["timed_turns"] += 1
                    if dur < 1.0:
                        overall_lt_1s += 1
                        rd["lt_1s"] += 1
                    if dur < 2.0:
                        overall_lt_2s += 1
                        rd["lt_2s"] += 1
                    if dur >= OYEZ_WPM_MIN_DUR_SEC and words >= OYEZ_WPM_MIN_WORDS:
                        wpm = words / (dur / 60.0)
                        overall_wpms.append(wpm)
                        rd["wpms"].append(wpm)
                prev_end = float(end_s)
            else:
                prev_end = None
            prev_speaker = speaker

    timed_turns = len(overall_durations)
    overall_summary = {
        "transcripts": len(files),
        "total_turns": total_turns,
        "turns": timed_turns,
        "duration_sec": summarize_percentiles(
            overall_durations, (10, 25, 50, 75, 90), digits=2, include_minmax=True
        ),
        "wpm": summarize_percentiles(overall_wpms, (10, 25, 50, 75, 90), digits=1),
        "short_turns_lt_1s_pct": round((overall_lt_1s / timed_turns) * 100.0, 2),
        "short_turns_lt_2s_pct": round((overall_lt_2s / timed_turns) * 100.0, 2),
        "cutoff_dash_pct": round((overall_cutoffs / total_turns) * 100.0, 2),
        "cutoff_dash_count": overall_cutoffs,
        "contiguous_zero_gap_switches": zero_gap_switches,
        "positive_gap_switches": positive_gap_switches,
        "negative_overlap_switches": negative_overlap_switches,
        "opening_start_sec": summarize_percentiles(
            opening_starts, (50,), digits=2, include_minmax=True
        ),
    }

    by_role: dict[str, Any] = {}
    for role_id, rd in role_data.items():
        rt = rd["timed_turns"]
        by_role[role_id] = {
            "turns": rd["turns"],
            "timed_turns": rt,
            "words": rd["words"],
            "duration_sec": summarize_percentiles(
                rd["durations"], (10, 25, 50, 75, 90), digits=2
            ),
            "wpm": summarize_percentiles(rd["wpms"], (10, 25, 50, 75, 90), digits=1),
            "short_turns_lt_1s_pct": round((rd["lt_1s"] / rt) * 100.0, 2) if rt else 0.0,
            "short_turns_lt_2s_pct": round((rd["lt_2s"] / rt) * 100.0, 2) if rt else 0.0,
            "cutoff_dash_pct": round((rd["cutoffs"] / rd["turns"]) * 100.0, 2)
            if rd["turns"]
            else 0.0,
            "cutoff_dash_count": rd["cutoffs"],
        }

    oyez_block = {
        "overall": overall_summary,
        "by_role": by_role,
    }
    oyez_raw = {
        "transcript_count": len(files),
        "total_turns": total_turns,
        "timed_turns": timed_turns,
        "durations": overall_durations,
        "wpms": overall_wpms,
    }
    return oyez_block, oyez_raw


def resolve_vtt_path(
    corpus_dir: Path, stem: str, index_entry: dict[str, Any] | None
) -> Path | None:
    """Resolve raw-vtt file for a YouTube transcript."""
    if index_entry and index_entry.get("raw_vtt"):
        cand = ROOT / index_entry["raw_vtt"]
        if cand.exists():
            return cand
    cands = sorted((corpus_dir / "raw-vtt").glob(f"{stem}*.vtt"))
    if not cands:
        return None
    en_cands = [
        c for c in cands if c.name.endswith(".en.vtt") or c.name.endswith(".en-US.vtt")
    ]
    return en_cands[0] if en_cands else cands[0]


def extract_vtt_word_onsets(vtt_path: Path) -> list[float]:
    """Extract sub-second word-onset timestamps from WebVTT <HH:MM:SS.mmm><c> tags."""
    text = vtt_path.read_text(encoding="utf-8", errors="replace")
    tags = VTT_WORD_TAG_RE.findall(text)
    return [int(h) * 3600.0 + int(m) * 60.0 + float(s) for h, m, s in tags]


def analyze_youtube() -> tuple[list[dict[str, Any]], dict[str, dict[str, Any]], dict[str, int]]:
    """Parse all 480 timestamped YouTube transcripts across all 14 corpora."""
    corpus_dirs = sorted(p for p in YOUTUBE_ROOT.iterdir() if p.is_dir())
    if len(corpus_dirs) != 14:
        raise ValueError(f"Expected 14 YouTube corpora, found {len(corpus_dirs)}")

    by_corpus: list[dict[str, Any]] = []
    arena_buckets: dict[str, dict[str, Any]] = {
        arena_id: {
            "corpora": [],
            "transcript_count": 0,
            "wpms": [],
            "pause_durations": [],
            "pauses_per_min": [],
        }
        for arena_id, _ in TIMESTAMPED_ARENAS
        if arena_id != "courtroom_cross_exam"
    }

    totals = {
        "youtube_transcripts": 0,
        "youtube_corpora": len(corpus_dirs),
        "youtube_cues": 0,
        "youtube_word_vtt_files": 0,
        "youtube_cue_gap_files": 0,
        "youtube_wpm_eligible_files": 0,
        "total_pause_events": 0,
    }

    for cdir in corpus_dirs:
        slug = cdir.name
        if slug not in YOUTUBE_CORPUS_TO_ARENA:
            raise ValueError(f"Unmapped YouTube corpus: {slug}")
        arena_id = YOUTUBE_CORPUS_TO_ARENA[slug]
        arena_label = ARENA_LABELS[arena_id]

        index_path = cdir / "transcript-index.json"
        by_stem: dict[str, dict[str, Any]] = {}
        if index_path.exists():
            for item in json.loads(index_path.read_text(encoding="utf-8")):
                if item.get("cue_json"):
                    by_stem[Path(item["cue_json"]).stem] = item

        cue_files = sorted((cdir / "cues").glob("*.json"))
        corpus_wpms: list[float] = []
        corpus_pause_durs: list[float] = []
        corpus_ppm: list[float] = []
        corpus_cues = 0
        corpus_vtt_files = 0
        corpus_cue_files = 0

        for cue_path in cue_files:
            stem = cue_path.stem
            totals["youtube_transcripts"] += 1

            cues = json.loads(cue_path.read_text(encoding="utf-8"))
            corpus_cues += len(cues)
            totals["youtube_cues"] += len(cues)

            clean_path = cdir / "clean" / f"{stem}.txt"
            clean_text = (
                clean_path.read_text(encoding="utf-8", errors="replace")
                if clean_path.exists()
                else ""
            )
            word_count = len(clean_text.split())

            span_sec = 0.0
            if cues:
                start_0 = float(cues[0].get("start_seconds", 0.0))
                end_n = float(cues[-1].get("end_seconds", 0.0))
                span_sec = max(0.0, end_n - start_0)

            eligible = span_sec >= MIN_YOUTUBE_SPAN_SEC and word_count >= MIN_YOUTUBE_WORDS
            if eligible:
                totals["youtube_wpm_eligible_files"] += 1
                wpm = word_count / (span_sec / 60.0)
                corpus_wpms.append(wpm)

            vtt_path = resolve_vtt_path(cdir, stem, by_stem.get(stem))
            pauses: list[float] = []
            used_word_vtt = False

            if vtt_path is not None:
                onsets = extract_vtt_word_onsets(vtt_path)
                if len(onsets) >= MIN_VTT_TAGS_FOR_WORD_MODE:
                    used_word_vtt = True
                    for a, b in zip(onsets, onsets[1:]):
                        delta = b - a
                        if VTT_PAUSE_MIN_SEC <= delta <= VTT_PAUSE_MAX_SEC:
                            pauses.append(delta)

            if used_word_vtt:
                corpus_vtt_files += 1
                totals["youtube_word_vtt_files"] += 1
            else:
                corpus_cue_files += 1
                totals["youtube_cue_gap_files"] += 1
                for c1, c2 in zip(cues, cues[1:]):
                    gap = float(c2["start_seconds"]) - float(c1["end_seconds"])
                    if CUE_PAUSE_MIN_SEC <= gap <= CUE_PAUSE_MAX_SEC:
                        pauses.append(gap)

            corpus_pause_durs.extend(pauses)
            totals["total_pause_events"] += len(pauses)
            if eligible:
                corpus_ppm.append(len(pauses) / (span_sec / 60.0))

        if corpus_vtt_files > 0 and corpus_cue_files > 0:
            mode = "hybrid_vtt_and_cues"
        elif corpus_vtt_files > 0:
            mode = "word_vtt"
        else:
            mode = "cue_gap"

        by_corpus.append(
            {
                "corpus": slug,
                "source_type": "youtube",
                "arena_id": arena_id,
                "arena_label": arena_label,
                "transcript_count": len(cue_files),
                "wpm_eligible_count": len(corpus_wpms),
                "cue_count": corpus_cues,
                "word_vtt_files": corpus_vtt_files,
                "cue_gap_files": corpus_cue_files,
                "pause_extraction_mode": mode,
                "wpm": summarize_percentiles(corpus_wpms, (10, 25, 50, 75, 90), digits=1),
                "pause_duration_sec": summarize_percentiles(
                    corpus_pause_durs, (25, 50, 75, 90), digits=2
                ),
                "pauses_per_min": summarize_percentiles(
                    corpus_ppm, (10, 25, 50, 75, 90), digits=2
                ),
            }
        )

        bucket = arena_buckets[arena_id]
        bucket["corpora"].append(slug)
        bucket["transcript_count"] += len(cue_files)
        bucket["wpms"].extend(corpus_wpms)
        bucket["pause_durations"].extend(corpus_pause_durs)
        bucket["pauses_per_min"].extend(corpus_ppm)

    arena_order = {aid: i for i, (aid, _) in enumerate(TIMESTAMPED_ARENAS)}
    by_corpus.sort(key=lambda r: (arena_order[r["arena_id"]], r["corpus"]))
    return by_corpus, arena_buckets, totals


def inspect_untimed_portals() -> list[dict[str, Any]]:
    """Inspect untimed primary portals on disk and confirm 0 timed turns."""
    records: list[dict[str, Any]] = []
    for portal in UNTIMED_PORTAL_SLUGS:
        pdir = PORTALS_ROOT / portal
        manifest = json.loads((pdir / "portal-manifest.json").read_text(encoding="utf-8"))
        turn_files = sorted((pdir / "turns").glob("*.json"))
        turn_count = 0
        timed_turns = 0
        for tf in turn_files:
            turns = json.loads(tf.read_text(encoding="utf-8"))
            turn_count += len(turns)
            for t in turns:
                if t.get("start_seconds") is not None or t.get("end_seconds") is not None:
                    timed_turns += 1
        if timed_turns != 0:
            raise ValueError(f"Expected 0 timed turns in {portal}, found {timed_turns}")
        records.append(
            {
                "portal": portal,
                "arena_id": manifest.get("arena", "unknown"),
                "transcript_count": len(turn_files),
                "turn_count": turn_count,
                "timed_turns": timed_turns,
                "timestamped": False,
                "reason": "Primary portal source text has null start_seconds/end_seconds; excluded from timing bands rather than fabricating estimates.",
            }
        )
    return records


def build_arena_target_bands(
    oyez_raw: dict[str, Any],
    arena_buckets: dict[str, dict[str, Any]],
) -> list[dict[str, Any]]:
    """Construct the 4 empirical Arena Target Bands."""
    bands: list[dict[str, Any]] = []

    oyez_wpm = summarize_percentiles(oyez_raw["wpms"], (10, 25, 50, 75, 90), digits=1)
    oyez_wpm["unit"] = "WPM"
    oyez_dur = summarize_percentiles(oyez_raw["durations"], (10, 25, 50, 75, 90), digits=2)
    oyez_dur["unit"] = "s"

    bands.append(
        {
            "arena_id": "courtroom_cross_exam",
            "label": ARENA_LABELS["courtroom_cross_exam"],
            "source_summary": (
                f"{oyez_raw['transcript_count']} Oyez SCOTUS oral arguments "
                f"({oyez_raw['timed_turns']:,} timed turns)"
            ),
            "corpora": ["oyez-scotus"],
            "transcript_count": oyez_raw["transcript_count"],
            "wpm_band": oyez_wpm,
            "pause_rate_per_min_band": None,
            "pause_duration_sec_band": None,
            "turn_duration_sec_band": oyez_dur,
            "opening_pause_guidance_sec": {
                "min": 0.6,
                "max": 1.5,
                "source": "practice_convention_not_oyez_gap",
            },
            "dynamic_range_guidance_db": {
                "min": 6.0,
                "max": 16.0,
                "source": "on_device_acoustic_convention",
            },
            "epistemic_status": "provisional",
        }
    )

    guidance_by_arena = {
        "motivational_keynote": (
            {"min": 0.8, "max": 2.0, "source": "on_device_acoustic_convention"},
            {"min": 8.0, "max": 18.0, "source": "on_device_acoustic_convention"},
        ),
        "executive_qa": (
            {"min": 0.6, "max": 1.5, "source": "on_device_acoustic_convention"},
            {"min": 6.0, "max": 15.0, "source": "on_device_acoustic_convention"},
        ),
        "standup_storytelling": (
            {"min": 0.8, "max": 2.2, "source": "on_device_acoustic_convention"},
            {"min": 8.0, "max": 18.0, "source": "on_device_acoustic_convention"},
        ),
    }

    for arena_id in ("motivational_keynote", "executive_qa", "standup_storytelling"):
        b = arena_buckets[arena_id]
        wpm_band = summarize_percentiles(b["wpms"], (10, 25, 50, 75, 90), digits=1)
        wpm_band["unit"] = "WPM"
        ppm_band = summarize_percentiles(b["pauses_per_min"], (10, 25, 50, 75, 90), digits=2)
        ppm_band["unit"] = "pauses/min"
        pdur_band = summarize_percentiles(b["pause_durations"], (25, 50, 75, 90), digits=2)
        pdur_band["unit"] = "s"
        open_g, dyn_g = guidance_by_arena[arena_id]

        bands.append(
            {
                "arena_id": arena_id,
                "label": ARENA_LABELS[arena_id],
                "source_summary": (
                    f"{b['transcript_count']} YouTube transcripts across "
                    f"{len(b['corpora'])} corpora ({len(b['pause_durations']):,} pause events)"
                ),
                "corpora": sorted(b["corpora"]),
                "transcript_count": b["transcript_count"],
                "wpm_band": wpm_band,
                "pause_rate_per_min_band": ppm_band,
                "pause_duration_sec_band": pdur_band,
                "turn_duration_sec_band": None,
                "opening_pause_guidance_sec": open_g,
                "dynamic_range_guidance_db": dyn_g,
                "epistemic_status": "provisional",
            }
        )

    return bands


def assert_no_forbidden_keys(obj: Any, path: str = "$") -> None:
    """Recursively verify no pseudo-acoustic score keys exist anywhere."""
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in FORBIDDEN_SCORE_KEYS:
                raise AssertionError(f"Forbidden key {k!r} found at {path}.{k}")
            assert_no_forbidden_keys(v, f"{path}.{k}")
    elif isinstance(obj, list):
        for idx, item in enumerate(obj):
            assert_no_forbidden_keys(item, f"{path}[{idx}]")


def validate_atlas(atlas: dict[str, Any]) -> None:
    """Fail-closed invariants before writing outputs."""
    assert atlas["schema_version"] == "1.0"
    assert atlas["epistemic_status"] == "provisional"
    assert type(atlas["promoted_jobs"]) is int and atlas["promoted_jobs"] == 0
    assert type(atlas["total_jobs"]) is int and atlas["total_jobs"] == 18
    assert atlas["claim_boundary"].strip()

    totals = atlas["totals"]
    assert totals["oyez_transcripts"] == 25
    assert totals["youtube_transcripts"] == 480
    assert totals["timestamped_transcripts"] == 505
    assert totals["youtube_corpora"] == 14
    assert totals["arenas_covered"] == 4
    assert (
        totals["youtube_word_vtt_files"] + totals["youtube_cue_gap_files"]
        == totals["youtube_transcripts"]
    )
    assert len(atlas["arena_target_bands"]) == 4
    assert len(atlas["by_corpus"]) == 14
    assert len(atlas["untimed_portals"]) == 3

    for band in atlas["arena_target_bands"]:
        assert band["epistemic_status"] == "provisional"
        p50 = band["wpm_band"]["p50"]
        assert p50 is not None and 80.0 <= p50 <= 260.0, (
            f"Unrealistic median WPM {p50} for {band['arena_id']}"
        )

    assert_no_forbidden_keys(atlas)


def render_markdown(atlas: dict[str, Any]) -> str:
    """Render human-readable Markdown atlas conforming to repo validation gates."""
    totals = atlas["totals"]
    oyez = atlas["oyez_turn_timing"]
    oy_all = oyez["overall"]
    oy_j = oyez["by_role"]["scotus_justice"]
    oy_a = oyez["by_role"]["scotus_advocate"]
    notes = atlas["methodology_notes"]

    lines: list[str] = [
        "# Prosody & Turn-Timing Atlas (505 Timestamped Transcripts)",
        "",
        (
            "> **Epistemic Status: `provisional` (`0/18` canonical communication jobs promoted).** "
            "All prosody, WPM, pause, and turn-duration bands remain provisional descriptive baselines "
            "until independent human reviewer, learner pilot, and blinded listener outcome gates close "
            "(see `analysis/promotion-status.json`)."
        ),
        "",
        (
            "For the move-first speaking taxonomy and evidence spine, start with "
            "[analysis/transcript-backed-concrete-speaking-approaches.md]"
            "(transcript-backed-concrete-speaking-approaches.md)."
        ),
        "",
        "## Corpus & Verification Summary",
        "",
        f"- **Timestamped Transcripts Analyzed:** `{totals['timestamped_transcripts']}` (`{totals['oyez_transcripts']}` sub-second Oyez SCOTUS oral arguments + `{totals['youtube_transcripts']}` YouTube transcripts across `{totals['youtube_corpora']}` corpora)",
        f"- **Oyez SCOTUS Turns:** `{totals['oyez_turns']:,}` total (`{totals['oyez_timed_turns']:,}` timed turns; `{oy_all['contiguous_zero_gap_switches']:,}` contiguous `0.000s` inter-speaker switches)",
        f"- **YouTube Cues & Pause Events:** `{totals['youtube_cues']:,}` cues; `{totals['total_pause_events']:,}` hybrid pause events (`{totals['youtube_word_vtt_files']}` auto-VTT word-onset files + `{totals['youtube_cue_gap_files']}` human-captioned cue-gap files)",
        f"- **Timestamped Canonical Arenas Covered:** `{totals['arenas_covered']}` (`courtroom_cross_exam`, `motivational_keynote`, `executive_qa`, `standup_storytelling`)",
        "- **Builder:** `scripts/build_prosody_timing_atlas.py`",
        "- **Structured JSON:** `analysis/prosody-timing-atlas.json`",
        f"- **Claim Boundary:** {atlas['claim_boundary']}",
        "",
        "## Methodology & Data Integrity Guardrails",
        "",
        f"- **Oyez Contiguous Turn Boundaries:** {notes['oyez_turn_boundaries']}",
        f"- **YouTube Deduplicated WPM:** {notes['youtube_wpm_method']}",
        f"- **YouTube Hybrid Pause Extraction:** {notes['youtube_pause_method']}",
        "- **Acoustic Boundary:** Reports empirical WPM, pause-rate, pause-duration, and turn-duration percentiles only — never confidence, charisma, persuasion, authority, or warmth scores.",
        "",
        "## Arena Acoustic Target Bands (4 Timestamped Arenas)",
        "",
        "| Arena | Transcripts | WPM p25 / p50 / p75 (IQR) | WPM p10–p90 | Pauses/min p25 / p50 / p75 | Pause Dur p50 / p90 | Turn Dur p25 / p50 / p75 | Status |",
        "|---|---:|---:|---:|---:|---:|---:|---|",
    ]

    for b in atlas["arena_target_bands"]:
        w = b["wpm_band"]
        w_iqr = f"{w['p25']} / **{w['p50']}** / {w['p75']}"
        w_wide = f"{w['p10']}–{w['p90']}"
        if b["pause_rate_per_min_band"]:
            pr = b["pause_rate_per_min_band"]
            pr_str = f"{pr['p25']} / **{pr['p50']}** / {pr['p75']}"
        else:
            pr_str = "n/a (contiguous)"
        if b["pause_duration_sec_band"]:
            pd = b["pause_duration_sec_band"]
            pd_str = f"{pd['p50']}s / {pd['p90']}s"
        else:
            pd_str = "n/a (contiguous)"
        if b["turn_duration_sec_band"]:
            td = b["turn_duration_sec_band"]
            td_str = f"{td['p25']}s / **{td['p50']}s** / {td['p75']}s"
        else:
            td_str = "n/a (monologue/Q&A)"
        lines.append(
            f"| {b['label']} (`{b['arena_id']}`) | {b['transcript_count']} | {w_iqr} | {w_wide} | {pr_str} | {pd_str} | {td_str} | `{b['epistemic_status']}` |"
        )

    lines.extend(
        [
            "",
            "## Oyez SCOTUS Turn-Timing & Role Asymmetry (`raw-material/portals/oyez-scotus/turns/`)",
            "",
            f"- **Contiguous Switch Verification:** `{oy_all['contiguous_zero_gap_switches']:,}` zero-gap switches, `{oy_all['positive_gap_switches']}` positive gaps, `{oy_all['negative_overlap_switches']}` negative overlaps.",
            f"- **Opening Turn Start Offset (`n={oy_all['opening_start_sec']['n']}`):** `min={oy_all['opening_start_sec']['min']}s`, `p50={oy_all['opening_start_sec']['p50']}s`, `max={oy_all['opening_start_sec']['max']}s`.",
            "",
            "| Segment | Turns (Timed) | Duration p25 / p50 / p75 | Rapid `<1s` | Rapid `<2s` | Cutoff `--` | WPM p25 / p50 / p75 (`n`) |",
            "|---|---:|---:|---:|---:|---:|---:|",
            (
                f"| **Overall SCOTUS** | {oy_all['total_turns']:,} ({oy_all['turns']:,}) | "
                f"{oy_all['duration_sec']['p25']}s / **{oy_all['duration_sec']['p50']}s** / {oy_all['duration_sec']['p75']}s | "
                f"{oy_all['short_turns_lt_1s_pct']}% | {oy_all['short_turns_lt_2s_pct']}% | "
                f"{oy_all['cutoff_dash_pct']}% | "
                f"{oy_all['wpm']['p25']} / **{oy_all['wpm']['p50']}** / {oy_all['wpm']['p75']} ({oy_all['wpm']['n']:,}) |"
            ),
            (
                f"| `scotus_justice` | {oy_j['turns']:,} ({oy_j['timed_turns']:,}) | "
                f"{oy_j['duration_sec']['p25']}s / **{oy_j['duration_sec']['p50']}s** / {oy_j['duration_sec']['p75']}s | "
                f"{oy_j['short_turns_lt_1s_pct']}% | {oy_j['short_turns_lt_2s_pct']}% | "
                f"{oy_j['cutoff_dash_pct']}% | "
                f"{oy_j['wpm']['p25']} / **{oy_j['wpm']['p50']}** / {oy_j['wpm']['p75']} ({oy_j['wpm']['n']:,}) |"
            ),
            (
                f"| `scotus_advocate` | {oy_a['turns']:,} ({oy_a['timed_turns']:,}) | "
                f"{oy_a['duration_sec']['p25']}s / **{oy_a['duration_sec']['p50']}s** / {oy_a['duration_sec']['p75']}s | "
                f"{oy_a['short_turns_lt_1s_pct']}% | {oy_a['short_turns_lt_2s_pct']}% | "
                f"{oy_a['cutoff_dash_pct']}% | "
                f"{oy_a['wpm']['p25']} / **{oy_a['wpm']['p50']}** / {oy_a['wpm']['p75']} ({oy_a['wpm']['n']:,}) |"
            ),
            "",
            "## YouTube 14-Corpus Breakdown (`raw-material/youtube/transcripts/`)",
            "",
            "| Corpus | Arena | Files (WPM n) | WPM p25 / p50 / p75 | Pause Mode (`vtt`/`cue`) | Pauses (`n`) | Pause Dur p50 / p90 | Pauses/min p50 |",
            "|---|---|---:|---:|---|---:|---:|---:|",
        ]
    )

    for row in atlas["by_corpus"]:
        w = row["wpm"]
        pd = row["pause_duration_sec"]
        pm = row["pauses_per_min"]
        lines.append(
            f"| `{row['corpus']}` | `{row['arena_id']}` | {row['transcript_count']} ({w['n']}) | "
            f"{w['p25']} / **{w['p50']}** / {w['p75']} | "
            f"`{row['pause_extraction_mode']}` ({row['word_vtt_files']}/{row['cue_gap_files']}) | "
            f"{pd['n']:,} | {pd['p50']}s / {pd['p90']}s | {pm['p50']} |"
        )

    lines.extend(
        [
            "",
            "## Untimed Primary Portals (Explicitly Excluded from Timing Bands)",
            "",
            "| Portal | Arena | Transcripts | Turns | Timed Turns | Timestamped | Note |",
            "|---|---|---:|---:|---:|---|---|",
        ]
    )

    for u in atlas["untimed_portals"]:
        lines.append(
            f"| `{u['portal']}` | `{u['arena_id']}` | {u['transcript_count']} | {u['turn_count']:,} | {u['timed_turns']} | `false` | {u['reason']} |"
        )

    lines.append("")
    return "\n".join(lines)


def build_atlas() -> dict[str, Any]:
    promoted_jobs, total_jobs = load_promotion_status()
    oyez_block, oyez_raw = analyze_oyez()
    by_corpus, arena_buckets, yt_totals = analyze_youtube()
    untimed_portals = inspect_untimed_portals()
    arena_target_bands = build_arena_target_bands(oyez_raw, arena_buckets)

    generated_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    atlas: dict[str, Any] = {
        "schema_version": "1.0",
        "generated_at": generated_at,
        "epistemic_status": "provisional",
        "promoted_jobs": promoted_jobs,
        "total_jobs": total_jobs,
        "claim_boundary": (
            "Provisional descriptive prosody and turn-timing atlas derived from 25 "
            "sub-second Oyez SCOTUS oral arguments and 480 timestamped YouTube "
            "transcripts (0/18 communication jobs promoted). Reports empirical WPM, "
            "pause, and turn-duration percentile bands only — never confidence, "
            "charisma, persuasion, authority, or warmth scores."
        ),
        "methodology_notes": {
            "oyez_turn_boundaries": (
                f"Oyez API turns are contiguous (next.start_seconds == prev.end_seconds "
                f"across all {oyez_block['overall']['contiguous_zero_gap_switches']:,} "
                f"inter-speaker switches); Oyez timing therefore reports sub-second turn "
                f"durations, rapid-turn bursts (<1.0s and <2.0s), cutoff (--) rates, "
                f"and role-segmented WPM rather than inter-speaker silence gaps."
            ),
            "youtube_wpm_method": (
                "Deduplicated word count from clean/*.txt (cross-checked against "
                "transcript-index.json) divided by cue span (cues[-1].end_seconds - "
                "cues[0].start_seconds) for clips with span >= 15.0s and words >= 30, "
                "avoiding rolling-caption double counting."
            ),
            "youtube_pause_method": (
                "Hybrid extractor: word-onset deltas (1.0s..15.0s, approximating "
                ">= ~0.6-0.75s acoustic silence after subtracting typical ~0.25-0.4s "
                "word duration) from raw-vtt <HH:MM:SS.mmm><c> tags for auto-captioned "
                "files (>=20 tags), and inter-cue silence gaps (0.6s..15.0s) from "
                "cues/*.json for human-captioned files."
            ),
        },
        "totals": {
            "timestamped_transcripts": oyez_raw["transcript_count"]
            + yt_totals["youtube_transcripts"],
            "oyez_transcripts": oyez_raw["transcript_count"],
            "oyez_turns": oyez_raw["total_turns"],
            "oyez_timed_turns": oyez_raw["timed_turns"],
            "youtube_transcripts": yt_totals["youtube_transcripts"],
            "youtube_corpora": yt_totals["youtube_corpora"],
            "youtube_cues": yt_totals["youtube_cues"],
            "youtube_word_vtt_files": yt_totals["youtube_word_vtt_files"],
            "youtube_cue_gap_files": yt_totals["youtube_cue_gap_files"],
            "youtube_wpm_eligible_files": yt_totals["youtube_wpm_eligible_files"],
            "total_pause_events": yt_totals["total_pause_events"],
            "arenas_covered": len(arena_target_bands),
        },
        "untimed_portals": untimed_portals,
        "oyez_turn_timing": oyez_block,
        "by_corpus": by_corpus,
        "arena_target_bands": arena_target_bands,
    }

    validate_atlas(atlas)
    return atlas


def main() -> int:
    atlas = build_atlas()
    OUT_JSON.write_text(
        json.dumps(atlas, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    OUT_MD.write_text(render_markdown(atlas), encoding="utf-8")
    t = atlas["totals"]
    print(
        f"Built {OUT_JSON.relative_to(ROOT)} and {OUT_MD.relative_to(ROOT)}: "
        f"{t['timestamped_transcripts']} timestamped transcripts "
        f"({t['oyez_transcripts']} Oyez + {t['youtube_transcripts']} YouTube across "
        f"{t['youtube_corpora']} corpora), {t['total_pause_events']:,} pause events, "
        f"{t['arenas_covered']} arena target bands, epistemic_status={atlas['epistemic_status']}, "
        f"promoted_jobs={atlas['promoted_jobs']}/{atlas['total_jobs']}."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
