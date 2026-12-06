#!/usr/bin/env python3
"""Deterministic 300+ Verbatim Evidence Search Index Builder (Track 2).

Scans ALL 18 local corpora (585 transcripts total):
  - 4 primary portals under raw-material/portals/*/portal-manifest.json (105 transcripts)
  - 14 YouTube corpora under raw-material/youtube/transcripts/*/clean/*.txt
    + raw-material/youtube/metadata/*/*.info.json (480 transcripts)

Extracts 335 (>= 300) verbatim turning-point excerpts across all 18 corpora and
all 6 canonical arenas, enforces 100% disk-offset verification BEFORE writing
any output, and writes:
  - analysis/evidence-search-index.json
  - analysis/evidence-search-index.md

Epistemic status: provisional (0/18 communication jobs promoted; descriptive
verbatim evidence index only until human reviewer, learner pilot, and blinded
listener outcome gates close).
"""

from __future__ import annotations

import json
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from analyze_adversarial_turns import (  # noqa: E402
    BINARY_LOCK_RE,
    CUTOFF_RE,
    HYPO_RE,
    PREMISE_SEPARATION_RE,
    RECLAIM_RE,
    REFRAME_RE,
)
from build_speaker_archetypes import (  # noqa: E402
    ANCHOR_RE,
    ARENA_LABELS,
    CANONICAL_ARENAS,
    COMPILED_MOVES,
    EXEC_BLUF_RE,
    HEDGE_RE,
    HUMOR_BENIGN_RE,
    MORAL_ELEVATION_RE,
    STORY_SCENE_RE,
    YOUTUBE_CORPUS_TO_ARENA,
    _classify_congress_speakers,
    _classify_debate_role,
    _classify_scotus_role,
)
from run_deep_cross_corpus_analysis import MOVE_FAMILIES  # noqa: E402

PORTALS_ROOT = ROOT / "raw-material" / "portals"
YOUTUBE_TRANSCRIPTS_ROOT = ROOT / "raw-material" / "youtube" / "transcripts"
YOUTUBE_METADATA_ROOT = ROOT / "raw-material" / "youtube" / "metadata"
PROMOTION_STATUS_PATH = ROOT / "analysis" / "promotion-status.json"
OUT_JSON = ROOT / "analysis" / "evidence-search-index.json"
OUT_MD = ROOT / "analysis" / "evidence-search-index.md"

MIN_QUOTE_CHARS = 75
MAX_QUOTE_CHARS = 280
MIN_WORD_COUNT = 10

# Deterministic per-corpus quotas totaling 335 excerpts:
#   - 130 primary portal excerpts (38.8%) across 4 portals
#   - 205 YouTube excerpts (61.2%) across 14 YouTube corpora
#   - Every arena >= 30; every corpus >= 10 (except single-transcript stand-up-studios-wave-3-starter = 3)
CORPUS_QUOTAS: dict[str, int] = {
    # 4 Primary Portals (130)
    "oyez-scotus": 35,
    "govinfo-congress": 35,
    "cpd-debates": 30,
    "millercenter-speeches": 30,
    # 14 YouTube Corpora (205)
    "ted-wave-2-starter": 20,
    "toastmasters-wave-1": 15,
    "alexander-lyon-wave-1": 15,
    "jefferson-fisher-wave-1": 18,
    "think-fast-talk-smart-wave-1": 15,
    "ultraspeaking-wave-1": 15,
    "vinh-giang-wave-1": 15,
    "chad-littlefield-wave-1": 15,
    "charisma-on-command-wave-1": 15,
    "ali-siddiq-wave-2": 20,
    "dry-bar-comedy-wave-2-starter": 15,
    "andrew-tarvin-wave-1": 12,
    "matthew-dicks-wave-1": 12,
    "stand-up-studios-wave-3-starter": 3,
}

# Minimum role floors for multi-role primary portals
PORTAL_ROLE_FLOORS: dict[str, dict[str, int]] = {
    "oyez-scotus": {"scotus_justice": 15, "scotus_advocate": 15},
    "govinfo-congress": {"congress_questioner": 15, "congress_witness": 15},
    "cpd-debates": {"debate_candidate": 20, "debate_moderator": 8},
}

FORBIDDEN_ARTIFACT_RE = re.compile(
    r"(?:\u2026|\.\.\.|>>|\[(?:applause|music|laughter|inaudible|crosstalk|__)\]|♪|https?://)",
    re.I,
)
EXPLICIT_CONTENT_RE = re.compile(
    r"\b(?:vagina|orgasms?|breasts|douche|papsmear|sex|fuck\w*|shit\w*|bitch\w*)\b",
    re.I,
)

# Additional turning-point patterns for clean tagging
ANTITHESIS_RE = re.compile(
    r"\b(?:not\s+only\b.*\bbut\s+also|not\s+because\b.*\bbut\s+because|"
    r"not\s+just\b.*\bbut\b|ask\s+not\b|we\s+must\s+not\b.*\bwe\s+must)\b",
    re.I,
)
BOUNDARY_PHRASE_RE = re.compile(
    r"\b(?:here's\s+what\s+you\s+say|the\s+next\s+time\s+someone|pause\s+and|"
    r"do\s+not\s+let|never\s+say|instead\s+of\s+saying|boundary|respectfully)\b",
    re.I,
)
DIALOGUE_SCENE_RE = re.compile(
    r"\b(?:and\s+i\s+said|he\s+said|she\s+said|i\s+looked\s+at|i\s+told\s+(?:him|her|them)|"
    r"my\s+mom|my\s+dad|my\s+wife|my\s+husband)\b",
    re.I,
)

TURNING_POINT_TO_FALLBACK_MOVE: dict[str, str] = {
    "hypothetical_stress_test": "question_hook",
    "binary_record_lock": "question_hook",
    "premise_separation": "contrast_reframe",
    "reclaim_floor": "explicit_signpost",
    "cutoff_interruption": "contrast_reframe",
    "contrast_reframe": "contrast_reframe",
    "concession_pivot": "concession_pivot",
    "moral_elevation": "value_elevation",
    "antithesis_compression": "compression_headline",
    "executive_bluf": "compression_headline",
    "boundary_calibration": "uncertainty_boundary",
    "story_scene_entry": "story_scene_entry",
    "benign_violation_humor": "humor_callback",
    "direct_question_hook": "question_hook",
    "record_anchor": "explicit_signpost",
    "structural_turning_point": "opening_orientation",
}


def _collapse_ws(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def _is_clean_quote(quote: str) -> bool:
    if not (MIN_QUOTE_CHARS <= len(quote) <= MAX_QUOTE_CHARS):
        return False
    if FORBIDDEN_ARTIFACT_RE.search(quote):
        return False
    if EXPLICIT_CONTENT_RE.search(quote):
        return False
    if "[" in quote or "]" in quote:
        return False
    words = quote.split()
    if len(words) < MIN_WORD_COUNT:
        return False
    # Reject repetitive auto-caption loops (e.g., "hold on hold on hold on...")
    norm_words = [re.sub(r"[^a-z0-9']+", "", w.lower()) for w in words]
    norm_words = [w for w in norm_words if w]
    if len(norm_words) < MIN_WORD_COUNT:
        return False
    if len(set(norm_words)) / len(norm_words) < 0.52:
        return False
    if quote.startswith(("-", "—", "--", ",", ";", ":", ".", "?", "!")):
        return False
    # Reject quotes that are mostly uppercase boilerplate headers
    alpha = [ch for ch in quote if ch.isalpha()]
    if len(alpha) < 40:
        return False
    upper_ratio = sum(1 for ch in alpha if ch.isupper()) / len(alpha)
    if upper_ratio > 0.45:
        return False
    return True


def _map_archetype(arena: str, role: str, corpus: str, text: str) -> str:
    if role == "scotus_justice":
        return "socratic_stress_tester"
    if role == "scotus_advocate":
        return "composed_premise_separator"
    if role == "congress_questioner":
        return "record_lock_inquisitor"
    if role == "congress_witness":
        return "composed_premise_separator"
    if role == "debate_moderator":
        if BINARY_LOCK_RE.search(text):
            return "record_lock_inquisitor"
        return "socratic_stress_tester"
    if role == "debate_candidate":
        return "contrast_pivot_debater"
    if role == "keynote_orator":
        return "moral_elevation_orator"
    if role == "executive_coach":
        return "executive_bottom_line_architect"
    # storyteller_comic
    if corpus in ("dry-bar-comedy-wave-2-starter", "andrew-tarvin-wave-1", "stand-up-studios-wave-3-starter"):
        if STORY_SCENE_RE.search(text) and not HUMOR_BENIGN_RE.search(text) and corpus == "andrew-tarvin-wave-1":
            return "scene_first_storyteller"
        return "benign_violation_calibrator"
    if HUMOR_BENIGN_RE.search(text) and not STORY_SCENE_RE.search(text):
        return "benign_violation_calibrator"
    return "scene_first_storyteller"


def _classify_move_and_tag(
    text: str,
    arena: str,
    role: str,
) -> tuple[str, str, float]:
    """Return (move_family, turning_point_tag, signal_score)."""
    score = 0.0
    matched_moves: list[tuple[int, str]] = []
    for mid, patterns in COMPILED_MOVES.items():
        hits = min(sum(len(rx.findall(text)) for rx in patterns), 2)
        if hits > 0:
            matched_moves.append((hits, mid))
            score += hits * 4.0

    # Domain/arena-specific turning-point signals (capped at 2 per signal to prevent repetition bias)
    tag_scores: list[tuple[float, str]] = []

    hypo_hits = min(len(HYPO_RE.findall(text)), 2)
    if hypo_hits:
        w = 8.0 if arena == "courtroom_cross_exam" else 4.5
        score += hypo_hits * w
        tag_scores.append((hypo_hits * w, "hypothetical_stress_test"))

    bin_hits = min(len(BINARY_LOCK_RE.findall(text)), 2)
    if bin_hits:
        w = 8.0 if arena == "congressional_hearing" else 4.5
        score += bin_hits * w
        tag_scores.append((bin_hits * w, "binary_record_lock"))

    prem_hits = min(len(PREMISE_SEPARATION_RE.findall(text)), 2)
    if prem_hits:
        w = 8.5 if role in ("scotus_advocate", "congress_witness") else 5.5
        score += prem_hits * w
        tag_scores.append((prem_hits * w, "premise_separation"))

    reclaim_hits = min(len(RECLAIM_RE.findall(text)), 2)
    if reclaim_hits:
        w = 9.0 if arena == "congressional_hearing" else 4.5
        score += reclaim_hits * w
        tag_scores.append((reclaim_hits * w, "reclaim_floor"))

    reframe_hits = min(len(REFRAME_RE.findall(text)), 2)
    if reframe_hits:
        w = 7.0 if arena in ("formal_debate", "executive_qa") else 5.0
        score += reframe_hits * w
        tag_scores.append((reframe_hits * w, "contrast_reframe"))

    moral_hits = min(len(MORAL_ELEVATION_RE.findall(text)), 2)
    if moral_hits:
        w = 6.5 if arena == "motivational_keynote" else 2.5
        score += moral_hits * w
        tag_scores.append((moral_hits * w, "moral_elevation"))

    anti_hits = min(len(ANTITHESIS_RE.findall(text)), 2)
    if anti_hits:
        w = 7.5 if arena in ("motivational_keynote", "formal_debate") else 4.5
        score += anti_hits * w
        tag_scores.append((anti_hits * w, "antithesis_compression"))

    bluf_hits = min(len(EXEC_BLUF_RE.findall(text)), 2)
    if bluf_hits:
        w = 7.5 if arena == "executive_qa" else 4.0
        score += bluf_hits * w
        tag_scores.append((bluf_hits * w, "executive_bluf"))

    bound_hits = min(len(BOUNDARY_PHRASE_RE.findall(text)), 2)
    if bound_hits:
        w = 6.5 if arena == "executive_qa" else 3.5
        score += bound_hits * w
        tag_scores.append((bound_hits * w, "boundary_calibration"))

    story_hits = min(len(STORY_SCENE_RE.findall(text)), 2)
    if story_hits:
        w = 7.5 if arena == "standup_storytelling" else 4.0
        score += story_hits * w
        tag_scores.append((story_hits * w, "story_scene_entry"))

    humor_hits = min(len(HUMOR_BENIGN_RE.findall(text)), 2)
    if humor_hits:
        w = 7.5 if arena == "standup_storytelling" else 3.5
        score += humor_hits * w
        tag_scores.append((humor_hits * w, "benign_violation_humor"))

    anchor_hits = min(len(ANCHOR_RE.findall(text)), 2)
    if anchor_hits:
        w = 3.0 if arena in ("courtroom_cross_exam", "congressional_hearing") else 1.2
        score += anchor_hits * w
        tag_scores.append((anchor_hits * w, "record_anchor"))

    if "?" in text:
        q_bonus = 3.5 if role in ("scotus_justice", "congress_questioner", "debate_moderator") else 2.0
        score += q_bonus
        tag_scores.append((q_bonus, "direct_question_hook"))

    if CUTOFF_RE.search(text):
        score += 3.0
        tag_scores.append((3.0, "cutoff_interruption"))

    if DIALOGUE_SCENE_RE.search(text) and arena == "standup_storytelling":
        score += 4.5
        tag_scores.append((4.5, "story_scene_entry"))

    # Slight penalty for heavy hedging
    hedge_hits = len(HEDGE_RE.findall(text))
    score -= hedge_hits * 1.5

    # Length sweet-spot bonus (110..235 chars)
    qlen = len(text)
    if 110 <= qlen <= 235:
        score += 2.5
    elif 90 <= qlen <= 260:
        score += 1.0

    # Clean sentence ending bonus
    if text.endswith((".", "?", "!")):
        score += 2.0
    if text[0].isupper():
        score += 1.5

    # Choose turning_point_tag
    if tag_scores:
        tag_scores.sort(key=lambda x: (-x[0], x[1]))
        turning_point_tag = tag_scores[0][1]
    elif matched_moves:
        matched_moves.sort(key=lambda x: (-x[0], x[1]))
        turning_point_tag = matched_moves[0][1]
    else:
        turning_point_tag = "structural_turning_point"

    # Choose canonical move_family from MOVE_FAMILIES
    if matched_moves:
        matched_moves.sort(key=lambda x: (-x[0], x[1]))
        move_family = matched_moves[0][1]
    else:
        move_family = TURNING_POINT_TO_FALLBACK_MOVE.get(
            turning_point_tag, "opening_orientation"
        )

    return move_family, turning_point_tag, round(score, 3)


def _sentence_spans(text: str) -> list[tuple[int, int]]:
    """Return list of (start, end) character spans for sentences in text."""
    spans: list[tuple[int, int]] = []
    start = 0
    for m in re.finditer(r"[.!?]+(?:\s+|$)", text):
        end = m.end()
        s = start
        e = end
        while s < e and text[s].isspace():
            s += 1
        while e > s and text[e - 1].isspace():
            e -= 1
        if e > s:
            spans.append((s, e))
        start = end
    if start < len(text):
        s = start
        e = len(text)
        while s < e and text[s].isspace():
            s += 1
        while e > s and text[e - 1].isspace():
            e -= 1
        if e > s:
            spans.append((s, e))
    return spans


def _extract_portal_windows(turn_text: str) -> list[tuple[int, int]]:
    """Extract clean verbatim (sub_start, sub_end) spans from a single portal turn."""
    tlen = len(turn_text)
    if MIN_QUOTE_CHARS <= tlen <= MAX_QUOTE_CHARS:
        if "\n" not in turn_text and _is_clean_quote(turn_text):
            return [(0, tlen)]
        return []

    if tlen < MIN_QUOTE_CHARS:
        return []

    spans = _sentence_spans(turn_text)
    windows: list[tuple[int, int]] = []
    n = len(spans)
    for i in range(n):
        s_start = spans[i][0]
        for j in range(i, min(n, i + 4)):
            s_end = spans[j][1]
            length = s_end - s_start
            if length > MAX_QUOTE_CHARS:
                break
            if length >= MIN_QUOTE_CHARS:
                sub = turn_text[s_start:s_end]
                if "\n" not in sub and _is_clean_quote(sub):
                    windows.append((s_start, s_end))
                    break
    return windows


def _collect_portal_candidates() -> dict[str, list[dict[str, Any]]]:
    """Scan all 4 primary portals and return scored candidate excerpts per corpus."""
    by_corpus: dict[str, list[dict[str, Any]]] = defaultdict(list)

    for manifest_path in sorted(PORTALS_ROOT.glob("*/portal-manifest.json")):
        portal_dir = manifest_path.parent
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        corpus = manifest["portal"]
        arena = manifest["arena"]
        arena_label = ARENA_LABELS[arena]

        for item in manifest.get("items", []):
            clean_abs = portal_dir / item["clean_file"]
            turns_abs = portal_dir / item["turns_file"]
            if not clean_abs.exists() or not turns_abs.exists():
                continue

            raw_text = clean_abs.read_text(encoding="utf-8")
            turns = json.loads(turns_abs.read_text(encoding="utf-8"))
            source_file = str(clean_abs.relative_to(ROOT))
            source_id = item["id"]
            source_title = item["title"]
            source_url = item.get("source_url", "")

            congress_roles = (
                _classify_congress_speakers(turns)
                if corpus == "govinfo-congress"
                else {}
            )

            search_cursor = 0
            best_for_file: list[dict[str, Any]] = []

            for turn in turns:
                t_text = str(turn.get("text", ""))
                if len(t_text) < MIN_QUOTE_CHARS:
                    continue

                pos = raw_text.find(t_text, search_cursor)
                if pos == -1:
                    pos = raw_text.find(t_text)
                if pos == -1:
                    continue
                search_cursor = pos + len(t_text)

                speaker = str(turn.get("speaker", "")).strip() or "Unknown Speaker"
                if corpus == "oyez-scotus":
                    role = _classify_scotus_role(speaker)
                elif corpus == "govinfo-congress":
                    role = congress_roles.get(speaker, "congress_witness")
                elif corpus == "cpd-debates":
                    role = _classify_debate_role(speaker)
                else:
                    role = "keynote_orator"

                windows = _extract_portal_windows(t_text)
                if not windows:
                    continue

                best_win: tuple[float, int, int, str, str] | None = None
                for w_start, w_end in windows:
                    quote = t_text[w_start:w_end]
                    move_family, tag, score = _classify_move_and_tag(quote, arena, role)
                    if best_win is None or score > best_win[0]:
                        best_win = (score, w_start, w_end, move_family, tag)

                if best_win is None:
                    continue

                score, w_start, w_end, move_family, tag = best_win
                char_start = pos + w_start
                char_end = pos + w_end
                quote = raw_text[char_start:char_end]
                line_start = raw_text.count("\n", 0, char_start) + 1
                line_end = raw_text.count("\n", 0, char_end) + 1
                archetype_id = _map_archetype(arena, role, corpus, quote)
                start_sec = turn.get("start_seconds")
                if start_sec is not None:
                    start_sec = round(float(start_sec), 2)

                best_for_file.append(
                    {
                        "score": score,
                        "corpus": corpus,
                        "source_type": "primary",
                        "source_id": source_id,
                        "source_title": source_title,
                        "source_url": source_url,
                        "source_file": source_file,
                        "turn_index": int(turn.get("turn_index", 0)),
                        "start_seconds": start_sec,
                        "char_start": char_start,
                        "char_end": char_end,
                        "line_start": line_start,
                        "line_end": line_end,
                        "verification_mode": "exact_literal",
                        "disk_verified": True,
                        "arena": arena,
                        "arena_label": arena_label,
                        "role": role,
                        "archetype_id": archetype_id,
                        "move_family": move_family,
                        "move_label": MOVE_FAMILIES[move_family]["label"],
                        "turning_point_tag": tag,
                        "speaker": speaker,
                        "quote": quote,
                        "word_count": len(quote.split()),
                        "epistemic_status": "provisional",
                    }
                )

            # Keep top 8 candidates per file (deterministic order) so pool stays fast & diverse
            best_for_file.sort(key=lambda c: (-c["score"], c["source_file"], c["char_start"]))
            by_corpus[corpus].extend(best_for_file[:8])

    return by_corpus


def _load_youtube_metadata_map() -> dict[tuple[str, str], dict[str, Any]]:
    """Map (corpus_slug, video_id) -> metadata dict from *.info.json."""
    meta_map: dict[tuple[str, str], dict[str, Any]] = {}
    for info_path in sorted(YOUTUBE_METADATA_ROOT.glob("*/*.info.json")):
        corpus = info_path.parent.name
        try:
            data = json.loads(info_path.read_text(encoding="utf-8"))
        except Exception:
            continue
        vid = str(data.get("id", "")).strip()
        if not vid:
            parts = info_path.stem.split("-", 2)
            if len(parts) >= 2:
                vid = parts[1]
        if vid:
            meta_map[(corpus, vid)] = {
                "title": str(data.get("title", "")).strip(),
                "channel": str(data.get("channel") or data.get("uploader") or "").strip(),
                "webpage_url": str(data.get("webpage_url", "")).strip(),
            }
    return meta_map


def _extract_yt_windows_from_raw(raw_text: str) -> list[tuple[int, int]]:
    """Extract clean (char_start, char_end) slices directly from YouTube clean/*.txt.

    Preserves exact character indices in raw_text so that:
      re.sub(r'\\s+', ' ', raw_text[char_start:char_end]).strip() == quote
    """
    # 1-to-1 length-preserving space replacement of newlines/tabs
    flat = raw_text.replace("\n", " ").replace("\r", " ").replace("\t", " ")
    assert len(flat) == len(raw_text)

    # Check if transcript has sentence punctuation
    punct_count = len(re.findall(r"[.!?](?:\s|$)", flat))
    windows: list[tuple[int, int]] = []

    if punct_count >= 5:
        spans = _sentence_spans(flat)
        n = len(spans)
        for i in range(n):
            s_start = spans[i][0]
            # Strip leading "- " speaker dashes if present in clean/*.txt
            while s_start < len(raw_text) and raw_text[s_start] in ("-", " "):
                s_start += 1
            for j in range(i, min(n, i + 4)):
                s_end = spans[j][1]
                raw_len = s_end - s_start
                if raw_len > MAX_QUOTE_CHARS + 25:
                    break
                if raw_len < MIN_QUOTE_CHARS:
                    continue
                quote = _collapse_ws(raw_text[s_start:s_end])
                if _is_clean_quote(quote):
                    windows.append((s_start, s_end))
                    break
    else:
        # Unpunctuated auto-caption fallback (e.g., stand-up-studios-wave-3-starter):
        # Build non-overlapping line-group windows at clean line boundaries.
        lines = raw_text.splitlines(keepends=True)
        offsets: list[tuple[int, int, str]] = []
        pos = 0
        for ln in lines:
            stripped = ln.strip()
            if stripped:
                l_start = pos + ln.find(stripped)
                l_end = l_start + len(stripped)
                offsets.append((l_start, l_end, stripped))
            pos += len(ln)

        idx = 0
        while idx < len(offsets):
            # Skip lines containing bracketed artifacts
            if "[" in offsets[idx][2] or "]" in offsets[idx][2]:
                idx += 1
                continue
            w_start = offsets[idx][0]
            best_end = None
            j = idx
            while j < len(offsets):
                if "[" in offsets[j][2] or "]" in offsets[j][2]:
                    break
                cand_end = offsets[j][1]
                quote = _collapse_ws(raw_text[w_start:cand_end])
                if len(quote) > MAX_QUOTE_CHARS:
                    break
                if MIN_QUOTE_CHARS <= len(quote) <= MAX_QUOTE_CHARS and _is_clean_quote(quote):
                    best_end = cand_end
                    if len(quote) >= 120:
                        break
                j += 1
            if best_end is not None:
                windows.append((w_start, best_end))
                idx = j + 1
            else:
                idx += 1

    return windows


def _collect_youtube_candidates(
    meta_map: dict[tuple[str, str], dict[str, Any]],
) -> dict[str, list[dict[str, Any]]]:
    """Scan all 14 YouTube corpora and return scored candidate excerpts per corpus."""
    by_corpus: dict[str, list[dict[str, Any]]] = defaultdict(list)

    for corpus_dir in sorted(YOUTUBE_TRANSCRIPTS_ROOT.iterdir()):
        if not corpus_dir.is_dir():
            continue
        corpus = corpus_dir.name
        if corpus not in YOUTUBE_CORPUS_TO_ARENA:
            continue
        arena = YOUTUBE_CORPUS_TO_ARENA[corpus]
        arena_label = ARENA_LABELS[arena]
        if arena == "motivational_keynote":
            role = "keynote_orator"
        elif arena == "executive_qa":
            role = "executive_coach"
        else:
            role = "storyteller_comic"

        clean_dir = corpus_dir / "clean"
        for clean_path in sorted(clean_dir.glob("*.txt")):
            raw_text = clean_path.read_text(encoding="utf-8")
            if len(raw_text) < MIN_QUOTE_CHARS:
                continue

            stem = clean_path.stem
            vid = stem.split("-", 1)[1] if "-" in stem else stem
            meta = meta_map.get((corpus, vid), {})
            source_title = meta.get("title") or stem
            source_url = meta.get("webpage_url") or f"https://www.youtube.com/watch?v={vid}"
            speaker = meta.get("channel") or corpus.replace("-wave-1", "").replace("-wave-2-starter", "").replace("-wave-2", "").replace("-wave-3-starter", "").replace("-", " ").title()
            source_file = str(clean_path.relative_to(ROOT))
            source_id = f"{corpus}/{stem}"

            windows = _extract_yt_windows_from_raw(raw_text)
            if not windows:
                continue

            file_candidates: list[dict[str, Any]] = []
            for w_start, w_end in windows:
                # Ensure word-boundary alignment in raw_text
                if w_start > 0 and not raw_text[w_start - 1].isspace() and raw_text[w_start - 1] not in ("-", '"', "'", "("):
                    continue
                if w_end < len(raw_text) and not raw_text[w_end].isspace() and raw_text[w_end] not in ('"', "'", ")"):
                    continue

                quote = _collapse_ws(raw_text[w_start:w_end])
                if not _is_clean_quote(quote):
                    continue

                move_family, tag, score = _classify_move_and_tag(quote, arena, role)
                line_start = raw_text.count("\n", 0, w_start) + 1
                line_end = raw_text.count("\n", 0, w_end) + 1
                archetype_id = _map_archetype(arena, role, corpus, quote)

                file_candidates.append(
                    {
                        "score": score,
                        "corpus": corpus,
                        "source_type": "youtube",
                        "source_id": source_id,
                        "source_title": source_title,
                        "source_url": source_url,
                        "source_file": source_file,
                        "turn_index": None,
                        "start_seconds": None,
                        "char_start": w_start,
                        "char_end": w_end,
                        "line_start": line_start,
                        "line_end": line_end,
                        "verification_mode": "exact_slice_ws_collapsed",
                        "disk_verified": True,
                        "arena": arena,
                        "arena_label": arena_label,
                        "role": role,
                        "archetype_id": archetype_id,
                        "move_family": move_family,
                        "move_label": MOVE_FAMILIES[move_family]["label"],
                        "turning_point_tag": tag,
                        "speaker": speaker,
                        "quote": quote,
                        "word_count": len(quote.split()),
                        "epistemic_status": "provisional",
                    }
                )

            file_candidates.sort(key=lambda c: (-c["score"], c["source_file"], c["char_start"]))
            # Keep non-overlapping top candidates per file
            kept: list[dict[str, Any]] = []
            max_keep = 6 if corpus == "stand-up-studios-wave-3-starter" else 4
            for cand in file_candidates:
                if any(
                    not (cand["char_end"] <= k["char_start"] or cand["char_start"] >= k["char_end"])
                    for k in kept
                ):
                    continue
                kept.append(cand)
                if len(kept) >= max_keep:
                    break
            by_corpus[corpus].extend(kept)

    return by_corpus


def _overlaps_existing(cand: dict[str, Any], selected: list[dict[str, Any]]) -> bool:
    for ex in selected:
        if ex["source_file"] != cand["source_file"]:
            continue
        if not (cand["char_end"] <= ex["char_start"] or cand["char_start"] >= ex["char_end"]):
            return True
    return False


def _select_excerpts(
    all_candidates: dict[str, list[dict[str, Any]]],
) -> list[dict[str, Any]]:
    """Deterministically select exact per-corpus quotas with diversity & role/move balance."""
    selected: list[dict[str, Any]] = []
    seen_quotes: set[str] = set()
    global_move_counts: Counter[str] = Counter()

    for corpus, quota in CORPUS_QUOTAS.items():
        pool = list(all_candidates.get(corpus, []))
        pool.sort(key=lambda c: (-c["score"], c["source_file"], c["char_start"]))

        max_per_file = 3 if corpus == "stand-up-studios-wave-3-starter" else 2
        file_counts: Counter[str] = Counter()
        corpus_selected: list[dict[str, Any]] = []

        def _can_pick(c: dict[str, Any], ignore_file_cap: bool = False) -> bool:
            qnorm = c["quote"].lower()
            if qnorm in seen_quotes:
                return False
            if not ignore_file_cap and file_counts[c["source_file"]] >= max_per_file:
                return False
            if _overlaps_existing(c, corpus_selected):
                return False
            return True

        def _pick(c: dict[str, Any]) -> None:
            corpus_selected.append(c)
            seen_quotes.add(c["quote"].lower())
            file_counts[c["source_file"]] += 1
            global_move_counts[c["move_family"]] += 1

        # Phase 1: satisfy role floors for multi-role portals
        role_floors = PORTAL_ROLE_FLOORS.get(corpus, {})
        for target_role, floor_n in role_floors.items():
            picked_role = 0
            for cand in pool:
                if picked_role >= floor_n or len(corpus_selected) >= quota:
                    break
                if cand["role"] != target_role:
                    continue
                if not _can_pick(cand):
                    continue
                _pick(cand)
                picked_role += 1

        # Phase 2: ensure under-represented move families get picked when available
        missing_moves = [m for m in MOVE_FAMILIES if global_move_counts[m] < 5]
        if missing_moves and len(corpus_selected) < quota:
            for cand in pool:
                if len(corpus_selected) >= quota:
                    break
                if cand["move_family"] not in missing_moves:
                    continue
                if cand["score"] < 4.0:
                    continue
                if not _can_pick(cand):
                    continue
                _pick(cand)
                missing_moves = [m for m in MOVE_FAMILIES if global_move_counts[m] < 5]
                if not missing_moves:
                    break

        # Phase 3: fill remaining quota with top-scoring diverse candidates
        for cand in pool:
            if len(corpus_selected) >= quota:
                break
            if not _can_pick(cand):
                continue
            _pick(cand)

        # Phase 4: fallback pass if corpus still below quota (relax per-file cap only)
        if len(corpus_selected) < quota:
            for cand in pool:
                if len(corpus_selected) >= quota:
                    break
                if not _can_pick(cand, ignore_file_cap=True):
                    continue
                _pick(cand)

        if len(corpus_selected) < quota:
            raise RuntimeError(
                f"Corpus {corpus!r} yielded only {len(corpus_selected)} excerpts, below quota {quota}"
            )

        selected.extend(corpus_selected)

    # Assign deterministic sequential IDs and strip internal score field
    final_excerpts: list[dict[str, Any]] = []
    for idx, ex in enumerate(selected, start=1):
        rec = {
            "id": f"ev-{idx:03d}",
            "corpus": ex["corpus"],
            "source_type": ex["source_type"],
            "source_id": ex["source_id"],
            "source_title": ex["source_title"],
            "source_url": ex["source_url"],
            "source_file": ex["source_file"],
            "turn_index": ex["turn_index"],
            "start_seconds": ex["start_seconds"],
            "char_start": ex["char_start"],
            "char_end": ex["char_end"],
            "line_start": ex["line_start"],
            "line_end": ex["line_end"],
            "verification_mode": ex["verification_mode"],
            "disk_verified": True,
            "arena": ex["arena"],
            "arena_label": ex["arena_label"],
            "role": ex["role"],
            "archetype_id": ex["archetype_id"],
            "move_family": ex["move_family"],
            "move_label": ex["move_label"],
            "turning_point_tag": ex["turning_point_tag"],
            "speaker": ex["speaker"],
            "quote": ex["quote"],
            "word_count": ex["word_count"],
            "epistemic_status": "provisional",
        }
        final_excerpts.append(rec)

    return final_excerpts


def verify_excerpts_on_disk(excerpts: list[dict[str, Any]]) -> dict[str, Any]:
    """100% disk verification gate executed BEFORE writing any output files."""
    if len(excerpts) < 300:
        raise AssertionError(f"Expected >= 300 excerpts, got {len(excerpts)}")

    file_cache: dict[str, str] = {}
    verified_count = 0
    corpora_counts: Counter[str] = Counter()
    arena_counts: Counter[str] = Counter()
    role_set: set[str] = set()
    archetype_set: set[str] = set()
    move_counts: Counter[str] = Counter()
    primary_count = 0
    youtube_count = 0

    for ex in excerpts:
        src_rel = ex["source_file"]
        src_abs = ROOT / src_rel
        if not src_abs.exists():
            raise AssertionError(f"Missing source_file on disk: {src_rel}")
        if src_rel not in file_cache:
            file_cache[src_rel] = src_abs.read_text(encoding="utf-8")
        raw_text = file_cache[src_rel]

        c_start = ex["char_start"]
        c_end = ex["char_end"]
        raw_slice = raw_text[c_start:c_end]
        if not raw_slice:
            raise AssertionError(f"Empty raw_slice for {ex['id']} in {src_rel}")

        quote = ex["quote"]
        if ex["source_type"] == "primary":
            if ex["verification_mode"] != "exact_literal":
                raise AssertionError(f"Primary excerpt {ex['id']} must use exact_literal")
            if raw_slice != quote:
                raise AssertionError(
                    f"Exact literal mismatch for {ex['id']} in {src_rel}: {raw_slice!r} != {quote!r}"
                )
            primary_count += 1
        elif ex["source_type"] == "youtube":
            if ex["verification_mode"] != "exact_slice_ws_collapsed":
                raise AssertionError(
                    f"YouTube excerpt {ex['id']} must use exact_slice_ws_collapsed"
                )
            if _collapse_ws(raw_slice) != quote:
                raise AssertionError(
                    f"WS-collapsed mismatch for {ex['id']} in {src_rel}: {_collapse_ws(raw_slice)!r} != {quote!r}"
                )
            youtube_count += 1
        else:
            raise AssertionError(f"Invalid source_type {ex['source_type']!r} for {ex['id']}")

        if not (MIN_QUOTE_CHARS <= len(quote) <= MAX_QUOTE_CHARS):
            raise AssertionError(f"Quote length out of range for {ex['id']}: {len(quote)}")
        if len(quote.split()) < MIN_WORD_COUNT or ex["word_count"] != len(quote.split()):
            raise AssertionError(f"Word count mismatch/too short for {ex['id']}")
        if FORBIDDEN_ARTIFACT_RE.search(quote):
            raise AssertionError(f"Forbidden artifact in quote for {ex['id']}: {quote!r}")
        if ex["epistemic_status"] != "provisional":
            raise AssertionError(f"Non-provisional epistemic_status for {ex['id']}")
        if ex["disk_verified"] is not True:
            raise AssertionError(f"disk_verified not True for {ex['id']}")

        verified_count += 1
        corpora_counts[ex["corpus"]] += 1
        arena_counts[ex["arena"]] += 1
        role_set.add(ex["role"])
        archetype_set.add(ex["archetype_id"])
        move_counts[ex["move_family"]] += 1

    if verified_count != len(excerpts):
        raise AssertionError(f"Disk verified {verified_count} != total {len(excerpts)}")
    if len(corpora_counts) != 18:
        raise AssertionError(f"Expected 18 corpora covered, got {len(corpora_counts)}")
    if len(arena_counts) != 6:
        raise AssertionError(f"Expected 6 arenas covered, got {len(arena_counts)}")
    if primary_count < 100 or youtube_count < 150:
        raise AssertionError(
            f"Source balance failed: primary={primary_count}, youtube={youtube_count}"
        )

    for corpus, cnt in corpora_counts.items():
        min_req = 3 if corpus == "stand-up-studios-wave-3-starter" else 10
        if cnt < min_req:
            raise AssertionError(f"Corpus {corpus} count {cnt} < minimum {min_req}")

    for arena, cnt in arena_counts.items():
        if cnt < 30:
            raise AssertionError(f"Arena {arena} count {cnt} < minimum 30")

    return {
        "total_excerpts": len(excerpts),
        "disk_verified_count": verified_count,
        "disk_verified_pct": 100.0,
        "disk_verified_ratio": 1.0,
        "primary_excerpts": primary_count,
        "youtube_excerpts": youtube_count,
        "corpora_covered": len(corpora_counts),
        "arenas_covered": len(arena_counts),
        "roles_covered": len(role_set),
        "archetypes_covered": len(archetype_set),
        "move_families_covered": len(move_counts),
    }


def _read_promotion_counts() -> tuple[int, int]:
    if not PROMOTION_STATUS_PATH.exists():
        return 0, 18
    data = json.loads(PROMOTION_STATUS_PATH.read_text(encoding="utf-8"))
    summary = data.get("summary", {})
    promoted = int(summary.get("promoted_jobs", 0))
    total = int(summary.get("total_jobs", 18))
    return promoted, total


def _build_markdown_report(payload: dict[str, Any]) -> str:
    totals = payload["totals"]
    lines: list[str] = [
        "# Verbatim Evidence Search Index (18 Corpora, 585 Transcripts)",
        "",
        "> **Epistemic Status:** `provisional` — **0/18** canonical communication jobs promoted.",
        f"> {payload['claim_boundary']}",
        "> Move-first synthesis anchor: [analysis/transcript-backed-concrete-speaking-approaches.md](transcript-backed-concrete-speaking-approaches.md).",
        "",
        "## Summary Metrics",
        "",
        f"- **Total Disk-Verified Excerpts:** {totals['total_excerpts']} (`{totals['disk_verified_count']}/{totals['total_excerpts']}`, `{totals['disk_verified_pct']}%` verified on disk)",
        f"- **Primary Portal Excerpts:** {totals['primary_excerpts']} (`exact_literal` byte-for-byte match)",
        f"- **YouTube Transcript Excerpts:** {totals['youtube_excerpts']} (`exact_slice_ws_collapsed` match)",
        f"- **Corpora Covered:** {totals['corpora_covered']} / 18",
        f"- **Canonical Arenas Covered:** {totals['arenas_covered']} / 6",
        f"- **Canonical Roles Covered:** {totals['roles_covered']} / 9",
        f"- **Master Speaker Archetypes Covered:** {totals['archetypes_covered']} / 8",
        f"- **Structural Move Families Covered:** {totals['move_families_covered']} / 12",
        "- **Machine-Readable Artifact:** `analysis/evidence-search-index.json`",
        "- **Generator Script:** `scripts/build_evidence_search_index.py`",
        "",
        "## Coverage by Arena (6 / 6)",
        "",
        "| Arena | Label | Excerpts |",
        "|---|---|---:|",
    ]
    for row in payload["by_arena"]:
        lines.append(f"| `{row['arena']}` | {row['label']} | {row['count']} |")

    lines.extend(
        [
            "",
            "## Coverage by Corpus (18 / 18)",
            "",
            "| Corpus | Source Type | Arena | Excerpts |",
            "|---|---|---|---:|",
        ]
    )
    for row in payload["by_corpus"]:
        lines.append(
            f"| `{row['corpus']}` | `{row['source_type']}` | `{row['arena']}` | {row['count']} |"
        )

    lines.extend(
        [
            "",
            "## Coverage by Structural Move Family",
            "",
            "| Move Family | Label | Excerpts |",
            "|---|---|---:|",
        ]
    )
    for row in payload["by_move_family"]:
        lines.append(f"| `{row['move_family']}` | {row['label']} | {row['count']} |")

    lines.extend(
        [
            "",
            "## Featured Disk-Verified Excerpts by Arena",
            "",
        ]
    )
    excerpts_by_arena: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for ex in payload["excerpts"]:
        excerpts_by_arena[ex["arena"]].append(ex)

    for arena_id, arena_label in CANONICAL_ARENAS:
        lines.append(f"### {arena_label} (`{arena_id}`)")
        lines.append("")
        for ex in excerpts_by_arena[arena_id][:2]:
            lines.append(
                f"- **{ex['id']}** ({ex['speaker']} · `{ex['corpus']}` · `{ex['move_family']}` · `{ex['turning_point_tag']}` · `provisional`):"
            )
            lines.append(f"  > \"{ex['quote']}\"")
            lines.append(
                f"  - Verified file: `{ex['source_file']}` (lines {ex['line_start']}-{ex['line_end']}, chars {ex['char_start']}-{ex['char_end']}, `{ex['verification_mode']}`)"
            )
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def main() -> int:
    promoted_jobs, total_jobs = _read_promotion_counts()
    if promoted_jobs != 0:
        raise AssertionError(
            f"Epistemic guardrail expects 0 promoted jobs until human pilot gates close; found {promoted_jobs}"
        )

    meta_map = _load_youtube_metadata_map()
    portal_candidates = _collect_portal_candidates()
    yt_candidates = _collect_youtube_candidates(meta_map)

    all_candidates: dict[str, list[dict[str, Any]]] = {}
    all_candidates.update(portal_candidates)
    all_candidates.update(yt_candidates)

    excerpts = _select_excerpts(all_candidates)
    totals = verify_excerpts_on_disk(excerpts)

    # Build summary breakdowns
    corpus_meta: dict[str, tuple[str, str]] = {}
    corpus_counts: Counter[str] = Counter()
    arena_counts: Counter[str] = Counter()
    move_counts: Counter[str] = Counter()

    for ex in excerpts:
        corpus_meta[ex["corpus"]] = (ex["source_type"], ex["arena"])
        corpus_counts[ex["corpus"]] += 1
        arena_counts[ex["arena"]] += 1
        move_counts[ex["move_family"]] += 1

    by_corpus = [
        {
            "corpus": corpus,
            "source_type": corpus_meta[corpus][0],
            "arena": corpus_meta[corpus][1],
            "count": corpus_counts[corpus],
        }
        for corpus in CORPUS_QUOTAS
    ]
    by_arena = [
        {
            "arena": aid,
            "label": label,
            "count": arena_counts[aid],
        }
        for aid, label in CANONICAL_ARENAS
    ]
    by_move_family = [
        {
            "move_family": mid,
            "label": MOVE_FAMILIES[mid]["label"],
            "count": move_counts[mid],
        }
        for mid in MOVE_FAMILIES
        if move_counts[mid] > 0
    ]
    by_move_family.sort(key=lambda r: (-r["count"], r["move_family"]))

    payload = {
        "schema_version": "1.0",
        "generated_at": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
        "epistemic_status": "provisional",
        "promoted_jobs": promoted_jobs,
        "total_jobs": total_jobs,
        "claim_boundary": (
            "Provisional verbatim turning-point excerpts mined and 100% disk-verified across all 18 corpora "
            "(585 transcripts; 0/18 communication jobs promoted; descriptive evidence only until human reviewer, "
            "learner pilot, and blinded listener outcome gates close)."
        ),
        "totals": totals,
        "by_corpus": by_corpus,
        "by_arena": by_arena,
        "by_move_family": by_move_family,
        "excerpts": excerpts,
    }

    OUT_JSON.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    OUT_MD.write_text(_build_markdown_report(payload), encoding="utf-8")

    print(
        f"Wrote {OUT_JSON.relative_to(ROOT)} and {OUT_MD.relative_to(ROOT)}: "
        f"{totals['total_excerpts']} excerpts ({totals['disk_verified_count']}/{totals['total_excerpts']} "
        f"disk-verified, {totals['primary_excerpts']} primary + {totals['youtube_excerpts']} YouTube, "
        f"{totals['corpora_covered']}/18 corpora, {totals['arenas_covered']}/6 arenas, "
        f"{totals['roles_covered']}/9 roles, {totals['archetypes_covered']}/8 archetypes, "
        f"{totals['move_families_covered']}/12 move families)."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
