#!/usr/bin/env python3
"""Cross-Arena Move-Transition & Escalation Atlas Builder (Campaign 6, Track 2).

Scans ALL 585 local transcripts across 18 corpora and 6 canonical arenas:
  - 4 primary portals under raw-material/portals/*/portal-manifest.json (105 transcripts)
  - 14 YouTube corpora under raw-material/youtube/transcripts/*/clean/*.txt (480 transcripts)

Computes empirical Move -> Next-Move Markov transition matrices (global, per-arena across
all 6 canonical arenas, and cross-speaker escalation across the 3 multi-speaker portals:
oyez-scotus, govinfo-congress, cpd-debates), extracts >= 48 (target 54, >= 6 per arena)
clean verbatim transition examples, and enforces a fail-closed 100% disk-offset
verification gate BEFORE writing any output files:
  - analysis/transition-escalation-atlas.json
  - analysis/transition-escalation-atlas.md

Epistemic status: provisional (0/18 communication jobs promoted; descriptive lexical
co-sequence only — not causal proof of persuasion effectiveness).
"""

from __future__ import annotations

import json
import re
import sys
import time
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
    HYPO_RE,
    PREMISE_SEPARATION_RE,
    RECLAIM_RE,
)
from build_evidence_search_index import (  # noqa: E402
    EXPLICIT_CONTENT_RE,
    FORBIDDEN_ARTIFACT_RE,
    _collapse_ws,
    _load_youtube_metadata_map,
    _sentence_spans,
)
from build_speaker_archetypes import (  # noqa: E402
    ARENA_LABELS,
    CANONICAL_ARENAS,
    HUMOR_BENIGN_RE,
    STORY_SCENE_RE,
    YOUTUBE_CORPUS_TO_ARENA,
)
from run_deep_cross_corpus_analysis import MOVE_FAMILIES  # noqa: E402

PORTALS_ROOT = ROOT / "raw-material" / "portals"
YOUTUBE_TRANSCRIPTS_ROOT = ROOT / "raw-material" / "youtube" / "transcripts"
PROMOTION_STATUS_PATH = ROOT / "analysis" / "promotion-status.json"
OUT_JSON = ROOT / "analysis" / "transition-escalation-atlas.json"
OUT_MD = ROOT / "analysis" / "transition-escalation-atlas.md"

MULTI_SPEAKER_PORTALS: tuple[str, ...] = (
    "oyez-scotus",
    "govinfo-congress",
    "cpd-debates",
)

MOVE_IDS: list[str] = list(MOVE_FAMILIES.keys())

MAX_TRANSITION_CHARS = 1500
MAX_PORTAL_TURN_GAP = 2
MAX_EXAMPLE_GAP_CHARS = 600
MIN_EXAMPLE_QUOTE_CHARS = 45
MAX_EXAMPLE_QUOTE_CHARS = 280
MIN_EXAMPLE_WORDS = 7
TARGET_EXAMPLES_PER_ARENA = 9  # 9 * 6 arenas = 54 verified examples (target 48-60, >= 6/arena)
MIN_EXAMPLES_TOTAL = 48
MIN_EXAMPLES_PER_ARENA = 6

CLAIM_BOUNDARY = (
    "Provisional descriptive Move -> Next-Move Markov transition atlas mined across all "
    "585 local transcripts (18 corpora, 6 arenas; 0/18 communication jobs promoted). "
    "Reflects empirical lexical co-sequence only — not causal proof of persuasion effectiveness."
)

# High-precision enrichment patterns from existing repo modules mapped cleanly onto the
# 12 canonical MOVE_FAMILIES IDs.
ENRICHMENT_PATTERNS: dict[str, list[str]] = {
    "question_hook": [
        HYPO_RE.pattern,
        BINARY_LOCK_RE.pattern,
    ],
    "contrast_reframe": [
        PREMISE_SEPARATION_RE.pattern,
        r"\b(?:not\s+a\s+question\s+of|rather\s+than|the\s+real\s+(?:question|issue))\b",
    ],
    "story_scene_entry": [
        STORY_SCENE_RE.pattern,
    ],
    "humor_callback": [
        HUMOR_BENIGN_RE.pattern,
    ],
    "explicit_signpost": [
        RECLAIM_RE.pattern,
    ],
    "compression_headline": [
        r"\b(?:here's\s+what\s+you\s+say|in\s+short|the\s+key\s+takeaway|to\s+sum\s+up)\b",
    ],
    "value_elevation": [
        r"\b(?:together\s+we|what\s+is\s+at\s+stake|our\s+fundamental|the\s+heart\s+of)\b",
    ],
}


def _compile_bounded_move_regexes() -> tuple[dict[str, re.Pattern[str]], re.Pattern[str]]:
    """Compile one bounded combined regex per move family plus a single-pass master regex."""
    compiled_ci: dict[str, re.Pattern[str]] = {}
    master_parts: list[str] = []
    for move_id in MOVE_IDS:
        raw_pats = list(MOVE_FAMILIES[move_id]["patterns"])
        raw_pats.extend(ENRICHMENT_PATTERNS.get(move_id, []))
        bounded: list[str] = []
        for pat in raw_pats:
            # Replace unbounded .* with bounded non-sentence-crossing span to prevent
            # catastrophic backtracking on long transcripts.
            safe_pat = pat.replace(".*", r"[^.!?\n]{0,80}")
            bounded.append(f"(?:{safe_pat})")
        combined = "|".join(bounded)
        compiled_ci[move_id] = re.compile(combined, re.I)
        master_parts.append(f"(?P<{move_id}>{combined})")
    # Scanning pre-lowercased text with a single master regex (no re.I) avoids 12x passes
    # and lets CPython's regex engine use fast ASCII matching (~10x speedup).
    master_lower = re.compile("|".join(master_parts))
    return compiled_ci, master_lower


COMPILED_MOVE_REGEXES, MASTER_MOVE_REGEX_LOWER = _compile_bounded_move_regexes()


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


def _is_clean_transition_quote(quote: str) -> bool:
    """Hygiene filter for verbatim transition quotes (rejects artifacts/profanity/loops)."""
    if not (MIN_EXAMPLE_QUOTE_CHARS <= len(quote) <= MAX_EXAMPLE_QUOTE_CHARS):
        return False
    if FORBIDDEN_ARTIFACT_RE.search(quote):
        return False
    if EXPLICIT_CONTENT_RE.search(quote):
        return False
    if "[" in quote or "]" in quote:
        return False
    words = quote.split()
    if len(words) < MIN_EXAMPLE_WORDS:
        return False
    norm_words = [re.sub(r"[^a-z0-9']+", "", w.lower()) for w in words]
    norm_words = [w for w in norm_words if w]
    if len(norm_words) < MIN_EXAMPLE_WORDS:
        return False
    if len(set(norm_words)) / len(norm_words) < 0.52:
        return False
    if quote.startswith(("-", "—", "--", ",", ";", ":", ".", "?", "!")):
        return False
    alpha = [ch for ch in quote if ch.isalpha()]
    if len(alpha) < 28:
        return False
    if sum(1 for ch in alpha if ch.isupper()) / len(alpha) > 0.45:
        return False
    return True


def _detect_events_in_span(
    text: str,
    base_offset: int,
    speaker: str,
    turn_index: int | None,
    turn_start: int | None = None,
    turn_end: int | None = None,
) -> list[dict[str, Any]]:
    """Detect all move-family matches inside a text span with exact raw_text offsets."""
    events: list[dict[str, Any]] = []
    lowered = text.lower()
    if len(lowered) == len(text):
        for m in MASTER_MOVE_REGEX_LOWER.finditer(lowered):
            move_id = m.lastgroup
            if move_id is None:
                continue
            events.append(
                {
                    "move_id": move_id,
                    "char_start": base_offset + m.start(),
                    "char_end": base_offset + m.end(),
                    "speaker": speaker,
                    "turn_index": turn_index,
                    "turn_start": turn_start,
                    "turn_end": turn_end,
                }
            )
        return events

    # Rare Unicode length-changing lowercase fallback: scan original text with re.I
    for move_id in MOVE_IDS:
        rx = COMPILED_MOVE_REGEXES[move_id]
        for m in rx.finditer(text):
            events.append(
                {
                    "move_id": move_id,
                    "char_start": base_offset + m.start(),
                    "char_end": base_offset + m.end(),
                    "speaker": speaker,
                    "turn_index": turn_index,
                    "turn_start": turn_start,
                    "turn_end": turn_end,
                }
            )
    return events


def _collapse_consecutive_moves(events: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Sort events by (char_start, move_id) and collapse consecutive identical move IDs."""
    if not events:
        return []
    ordered = sorted(events, key=lambda e: (e["char_start"], e["char_end"], e["move_id"]))
    collapsed: list[dict[str, Any]] = [ordered[0]]
    for ev in ordered[1:]:
        if ev["move_id"] == collapsed[-1]["move_id"]:
            continue
        collapsed.append(ev)
    return collapsed


def _extract_portal_quote_for_event(
    raw_text: str,
    ev: dict[str, Any],
    min_bound: int,
    max_bound: int,
) -> tuple[int, int, str] | None:
    """Extract an exact_literal clean quote covering ev within [min_bound, max_bound]."""
    t_start = max(ev["turn_start"], min_bound)
    t_end = min(ev["turn_end"], max_bound)
    if t_end <= t_start or not (t_start <= ev["char_start"] and ev["char_end"] <= t_end):
        return None

    turn_sub = raw_text[t_start:t_end]
    rel_start = ev["char_start"] - t_start
    rel_end = ev["char_end"] - t_start

    spans = _sentence_spans(turn_sub)
    target_idx = None
    for idx, (s_start, s_end) in enumerate(spans):
        if s_start <= rel_start and rel_end <= s_end:
            target_idx = idx
            break
        if s_start <= rel_start < s_end:
            target_idx = idx
            break
    if target_idx is None:
        return None

    # Try single sentence first, then 2-sentence expansion if too short
    candidates: list[tuple[int, int]] = [spans[target_idx]]
    if target_idx + 1 < len(spans):
        candidates.append((spans[target_idx][0], spans[target_idx + 1][1]))
    if target_idx > 0:
        candidates.append((spans[target_idx - 1][0], spans[target_idx][1]))

    for s_start, s_end in candidates:
        abs_start = t_start + s_start
        abs_end = t_start + s_end
        if abs_start < min_bound or abs_end > max_bound:
            continue
        if not (abs_start <= ev["char_start"] and ev["char_end"] <= abs_end):
            continue
        quote = raw_text[abs_start:abs_end]
        if "\n" in quote or "\r" in quote:
            continue
        if _is_clean_transition_quote(quote):
            return abs_start, abs_end, quote
    return None


def _extract_youtube_quote_for_event(
    raw_text: str,
    ev: dict[str, Any],
    min_bound: int,
    max_bound: int,
) -> tuple[int, int, str] | None:
    """Extract a clean exact_slice_ws_collapsed quote covering ev within [min_bound, max_bound]."""
    ev_start = ev["char_start"]
    ev_end = ev["char_end"]
    if ev_start < min_bound or ev_end > max_bound:
        return None

    win_lo = max(min_bound, ev_start - 220)
    win_hi = min(max_bound, ev_end + 220)
    sub_raw = raw_text[win_lo:win_hi]
    flat = sub_raw.replace("\n", " ").replace("\r", " ").replace("\t", " ")
    rel_start = ev_start - win_lo
    rel_end = ev_end - win_lo

    spans = _sentence_spans(flat)
    target_idx = None
    for idx, (s_start, s_end) in enumerate(spans):
        if s_start <= rel_start < s_end:
            target_idx = idx
            break

    candidates: list[tuple[int, int]] = []
    if target_idx is not None:
        candidates.append(spans[target_idx])
        if target_idx + 1 < len(spans):
            candidates.append((spans[target_idx][0], spans[target_idx + 1][1]))
        if target_idx > 0:
            candidates.append((spans[target_idx - 1][0], spans[target_idx][1]))

    # Fallback word-boundary window if transcript lacks sentence punctuation
    lo_fb = max(0, rel_start - 70)
    while lo_fb > 0 and not flat[lo_fb - 1].isspace():
        lo_fb -= 1
    hi_fb = min(len(flat), rel_end + 90)
    while hi_fb < len(flat) and not flat[hi_fb].isspace():
        hi_fb += 1
    candidates.append((lo_fb, hi_fb))

    for s_start, s_end in candidates:
        abs_start = win_lo + s_start
        abs_end = win_lo + s_end
        while abs_start < abs_end and raw_text[abs_start] in (" ", "\n", "\r", "\t", "-"):
            abs_start += 1
        while abs_end > abs_start and raw_text[abs_end - 1] in (" ", "\n", "\r", "\t"):
            abs_end -= 1
        if abs_start < min_bound or abs_end > max_bound:
            continue
        if not (abs_start <= ev_start and ev_end <= abs_end):
            continue
        quote = _collapse_ws(raw_text[abs_start:abs_end])
        if _is_clean_transition_quote(quote):
            return abs_start, abs_end, quote
    return None


def _build_markov_matrix(
    trans_counts: Counter[tuple[str, str]],
) -> tuple[dict[str, dict[str, Any]], dict[str, list[dict[str, Any]]]]:
    """Build empirical row-normalized Markov transition matrix and top-3 recommendations."""
    total_trans = sum(trans_counts.values())
    incoming_counts: Counter[str] = Counter()
    for (_, to_m), cnt in trans_counts.items():
        incoming_counts[to_m] += cnt

    matrix: dict[str, dict[str, Any]] = {}
    recommendations: dict[str, list[dict[str, Any]]] = {}

    for from_m in MOVE_IDS:
        outgoing = {
            to_m: trans_counts[(from_m, to_m)]
            for to_m in MOVE_IDS
            if trans_counts[(from_m, to_m)] > 0
        }
        outgoing_total = sum(outgoing.values())
        transitions_obj: dict[str, dict[str, Any]] = {}
        recs: list[dict[str, Any]] = []

        if outgoing_total > 0:
            for to_m, cnt in sorted(outgoing.items(), key=lambda kv: (-kv[1], kv[0])):
                raw_prob = cnt / outgoing_total
                prob = round(raw_prob, 4)
                p_marg = incoming_counts[to_m] / total_trans if total_trans > 0 else 0.0
                lift = round(raw_prob / p_marg, 2) if p_marg > 0 else 1.0
                transitions_obj[to_m] = {
                    "count": cnt,
                    "prob": prob,
                    "lift": lift,
                }
                recs.append(
                    {
                        "to_move": to_m,
                        "to_label": MOVE_FAMILIES[to_m]["label"],
                        "count": cnt,
                        "prob": prob,
                        "lift": lift,
                    }
                )
            row_prob_sum = sum(cell["prob"] for cell in transitions_obj.values())
            if not all(0.0 <= cell["prob"] <= 1.0 for cell in transitions_obj.values()):
                raise AssertionError(f"Markov probability out of [0, 1] for {from_m}")
            if abs(row_prob_sum - 1.0) > 1e-2:
                raise AssertionError(
                    f"Markov row sum for {from_m} is {row_prob_sum:.6f} (expected 1.0 +/- 1e-2)"
                )
            recs.sort(key=lambda r: (-r["prob"], -r["count"], r["to_move"]))

        matrix[from_m] = {
            "outgoing_total": outgoing_total,
            "transitions": transitions_obj,
        }
        recommendations[from_m] = recs[:3]

    return matrix, recommendations


def _select_verified_examples(
    candidates_by_arena: dict[str, list[dict[str, Any]]],
) -> list[dict[str, Any]]:
    """Deterministically select 54 diverse, clean verbatim transition examples (9/arena)."""
    selected: list[dict[str, Any]] = []

    for arena_id, _ in CANONICAL_ARENAS:
        pool = candidates_by_arena.get(arena_id, [])
        # Deterministic sort: prefer cross-speaker diversity in multi-speaker arenas,
        # compact gap, clean quote length near 120 chars, then file/offset.
        pool.sort(
            key=lambda c: (
                c["gap_chars"],
                abs(len(c["quote_from"]) - 120) + abs(len(c["quote_to"]) - 120),
                c["source_file"],
                c["char_start_from"],
                c["char_start_to"],
            )
        )

        arena_picks: list[dict[str, Any]] = []
        used_pairs: Counter[tuple[str, str]] = Counter()
        used_files: Counter[str] = Counter()
        used_keys: set[tuple[str, int, int]] = set()

        # Pass 1: In multi-speaker arenas, ensure at least 4 cross-speaker examples first
        if arena_id in ("courtroom_cross_exam", "congressional_hearing", "formal_debate"):
            for cand in pool:
                if len(arena_picks) >= 4:
                    break
                if cand["same_speaker"]:
                    continue
                pair = (cand["from_move"], cand["to_move"])
                key = (cand["source_file"], cand["char_start_from"], cand["char_start_to"])
                if key in used_keys or used_pairs[pair] >= 1 or used_files[cand["source_file"]] >= 2:
                    continue
                arena_picks.append(cand)
                used_pairs[pair] += 1
                used_files[cand["source_file"]] += 1
                used_keys.add(key)

        # Pass 2: Unique (from_move, to_move) pairs & diverse files
        for max_pair, max_file in ((1, 1), (1, 2), (2, 2), (3, 3), (99, 99)):
            if len(arena_picks) >= TARGET_EXAMPLES_PER_ARENA:
                break
            for cand in pool:
                if len(arena_picks) >= TARGET_EXAMPLES_PER_ARENA:
                    break
                pair = (cand["from_move"], cand["to_move"])
                key = (cand["source_file"], cand["char_start_from"], cand["char_start_to"])
                if key in used_keys:
                    continue
                if used_pairs[pair] >= max_pair or used_files[cand["source_file"]] >= max_file:
                    continue
                arena_picks.append(cand)
                used_pairs[pair] += 1
                used_files[cand["source_file"]] += 1
                used_keys.add(key)

        if len(arena_picks) < MIN_EXAMPLES_PER_ARENA:
            raise RuntimeError(
                f"Arena {arena_id} yielded only {len(arena_picks)} clean transition examples "
                f"(minimum {MIN_EXAMPLES_PER_ARENA})"
            )

        selected.extend(arena_picks)

    # Format final records with deterministic sequential IDs
    final_examples: list[dict[str, Any]] = []
    for idx, ex in enumerate(selected, start=1):
        final_examples.append(
            {
                "id": f"tr-{idx:03d}",
                "from_move": ex["from_move"],
                "to_move": ex["to_move"],
                "from_label": MOVE_FAMILIES[ex["from_move"]]["label"],
                "to_label": MOVE_FAMILIES[ex["to_move"]]["label"],
                "arena": ex["arena"],
                "arena_label": ex["arena_label"],
                "corpus": ex["corpus"],
                "source_type": ex["source_type"],
                "source_id": ex["source_id"],
                "source_title": ex["source_title"],
                "source_url": ex["source_url"],
                "source_file": ex["source_file"],
                "same_speaker": ex["same_speaker"],
                "speaker_from": ex["speaker_from"],
                "speaker_to": ex["speaker_to"],
                "quote_from": ex["quote_from"],
                "quote_to": ex["quote_to"],
                "char_start_from": ex["char_start_from"],
                "char_end_from": ex["char_end_from"],
                "line_start_from": ex["line_start_from"],
                "char_start_to": ex["char_start_to"],
                "char_end_to": ex["char_end_to"],
                "line_start_to": ex["line_start_to"],
                "verification_mode": ex["verification_mode"],
                "disk_verified": True,
                "epistemic_status": "provisional",
            }
        )
    return final_examples


def verify_transition_examples_on_disk(payload: dict[str, Any]) -> None:
    """Fail-closed verification gate executed BEFORE writing any output files."""
    if payload.get("epistemic_status") != "provisional":
        raise AssertionError(f"epistemic_status must be 'provisional', got {payload.get('epistemic_status')!r}")
    if type(payload.get("promoted_jobs")) is not int or payload["promoted_jobs"] != 0:
        raise AssertionError(f"promoted_jobs must be int 0, got {payload.get('promoted_jobs')!r}")
    if type(payload.get("total_jobs")) is not int or payload["total_jobs"] != 18:
        raise AssertionError(f"total_jobs must be int 18, got {payload.get('total_jobs')!r}")

    totals = payload["totals"]
    if totals["transcripts_scanned"] != 585:
        raise AssertionError(f"Expected 585 transcripts_scanned, got {totals['transcripts_scanned']}")
    if totals["primary_transcripts"] != 105:
        raise AssertionError(f"Expected 105 primary_transcripts, got {totals['primary_transcripts']}")
    if totals["youtube_transcripts"] != 480:
        raise AssertionError(f"Expected 480 youtube_transcripts, got {totals['youtube_transcripts']}")
    if totals["corpora_covered"] != 18:
        raise AssertionError(f"Expected 18 corpora_covered, got {totals['corpora_covered']}")
    if totals["arenas_covered"] != 6:
        raise AssertionError(f"Expected 6 arenas_covered, got {totals['arenas_covered']}")
    if totals["move_families"] != 12:
        raise AssertionError(f"Expected 12 move_families, got {totals['move_families']}")

    # Verify Markov probability row sums on global_matrix
    global_matrix = payload["global_matrix"]
    for from_m, row in global_matrix.items():
        out_total = row["outgoing_total"]
        if out_total > 0:
            probs = [cell["prob"] for cell in row["transitions"].values()]
            for p in probs:
                if not (0.0 <= p <= 1.0):
                    raise AssertionError(f"global_matrix[{from_m}] prob out of bounds: {p}")
            s = sum(probs)
            if abs(s - 1.0) > 1e-2:
                raise AssertionError(f"global_matrix[{from_m}] prob sum {s:.6f} != 1.0")

    # Verify all 6 arenas present
    by_arena = payload["by_arena"]
    for arena_id, _ in CANONICAL_ARENAS:
        if arena_id not in by_arena:
            raise AssertionError(f"Missing arena in by_arena: {arena_id}")
        if by_arena[arena_id].get("epistemic_status") != "provisional":
            raise AssertionError(f"Arena {arena_id} missing provisional epistemic_status")

    examples = payload["verified_examples"]
    if len(examples) < MIN_EXAMPLES_TOTAL:
        raise AssertionError(f"Expected >= {MIN_EXAMPLES_TOTAL} verified_examples, got {len(examples)}")

    file_cache: dict[str, str] = {}
    arena_counts: Counter[str] = Counter()
    verified_count = 0

    for ex in examples:
        if ex["from_move"] == ex["to_move"]:
            raise AssertionError(f"Self-transition in verified example {ex['id']}: {ex['from_move']}")
        if ex["disk_verified"] is not True:
            raise AssertionError(f"Example {ex['id']} disk_verified != True")
        if ex["epistemic_status"] != "provisional":
            raise AssertionError(f"Example {ex['id']} epistemic_status != 'provisional'")

        src_rel = ex["source_file"]
        src_abs = ROOT / src_rel
        if not src_abs.exists():
            raise AssertionError(f"Missing source_file on disk for {ex['id']}: {src_rel}")
        if src_rel not in file_cache:
            file_cache[src_rel] = src_abs.read_text(encoding="utf-8")
        raw_text = file_cache[src_rel]

        a_start, a_end = ex["char_start_from"], ex["char_end_from"]
        b_start, b_end = ex["char_start_to"], ex["char_end_to"]
        if not (0 <= a_start < a_end <= b_start < b_end <= len(raw_text)):
            raise AssertionError(
                f"Invalid/overlapping offsets for {ex['id']} in {src_rel}: "
                f"[{a_start}:{a_end}] -> [{b_start}:{b_end}] (len={len(raw_text)})"
            )

        slice_from = raw_text[a_start:a_end]
        slice_to = raw_text[b_start:b_end]

        if ex["source_type"] == "primary":
            if ex["verification_mode"] != "exact_literal":
                raise AssertionError(f"Primary example {ex['id']} must use exact_literal")
            if slice_from != ex["quote_from"]:
                raise AssertionError(f"Exact literal mismatch (from) for {ex['id']} in {src_rel}")
            if slice_to != ex["quote_to"]:
                raise AssertionError(f"Exact literal mismatch (to) for {ex['id']} in {src_rel}")
        elif ex["source_type"] == "youtube":
            if ex["verification_mode"] != "exact_slice_ws_collapsed":
                raise AssertionError(f"YouTube example {ex['id']} must use exact_slice_ws_collapsed")
            if _collapse_ws(slice_from) != ex["quote_from"]:
                raise AssertionError(f"WS-collapsed mismatch (from) for {ex['id']} in {src_rel}")
            if _collapse_ws(slice_to) != ex["quote_to"]:
                raise AssertionError(f"WS-collapsed mismatch (to) for {ex['id']} in {src_rel}")
        else:
            raise AssertionError(f"Invalid source_type {ex['source_type']!r} for {ex['id']}")

        expected_line_from = raw_text.count("\n", 0, a_start) + 1
        expected_line_to = raw_text.count("\n", 0, b_start) + 1
        if ex["line_start_from"] != expected_line_from or ex["line_start_to"] != expected_line_to:
            raise AssertionError(f"Line number mismatch for {ex['id']} in {src_rel}")

        verified_count += 1
        arena_counts[ex["arena"]] += 1

    if verified_count != len(examples):
        raise AssertionError(f"disk_verified_count {verified_count} != len(verified_examples) {len(examples)}")
    if totals["disk_verified_count"] != len(examples) or totals["disk_verified_ratio"] != 1.0:
        raise AssertionError("totals disk_verified_count / disk_verified_ratio mismatch")
    for arena_id, _ in CANONICAL_ARENAS:
        if arena_counts[arena_id] < MIN_EXAMPLES_PER_ARENA:
            raise AssertionError(
                f"Arena {arena_id} has {arena_counts[arena_id]} verified examples (< {MIN_EXAMPLES_PER_ARENA})"
            )


def _render_markdown(payload: dict[str, Any]) -> str:
    """Render analysis/transition-escalation-atlas.md with valid refs and epistemic guardrails."""
    totals = payload["totals"]
    lines: list[str] = [
        "# Cross-Arena Move-Transition & Escalation Atlas (585 Transcripts)",
        "",
        "> **Canonical Move Anchor:** All 12 move families in this atlas ground back to the",
        "> concrete speaking moves catalog in `analysis/transcript-backed-concrete-speaking-approaches.md`.",
        "",
        "## Provisional Epistemic Boundary",
        "",
        f"- **Epistemic Status:** `{payload['epistemic_status']}` (`{payload['promoted_jobs']}/{payload['total_jobs']}` communication jobs promoted).",
        f"- **Claim Boundary:** {payload['claim_boundary']}",
        f"- **Verification Gate:** `{totals['disk_verified_count']}/{totals['verified_examples_count']}` (`{totals['disk_verified_ratio'] * 100:.1f}%`) verbatim transition examples verified directly against source files on disk via `scripts/build_transition_escalation_atlas.py`.",
        "- **JSON Artifact:** `analysis/transition-escalation-atlas.json`",
        "",
        "## Corpus Coverage Summary",
        "",
        "| Metric | Value |",
        "|---|---:|",
        f"| Total Transcripts Scanned | {totals['transcripts_scanned']} |",
        f"| Primary Portal Transcripts (4 portals) | {totals['primary_transcripts']} |",
        f"| YouTube Transcripts (14 corpora) | {totals['youtube_transcripts']} |",
        f"| Corpora Covered | {totals['corpora_covered']} |",
        f"| Canonical Arenas Covered | {totals['arenas_covered']} |",
        f"| Canonical Move Families | {totals['move_families']} |",
        f"| Transcripts With >=1 Local Transition | {totals['transcripts_with_transitions']} |",
        f"| Total Move Events Detected | {totals['total_move_events']} |",
        f"| Total Local Transitions (`A -> B`, `A != B`) | {totals['total_transitions']} |",
        f"| Same-Speaker Transitions | {totals['same_speaker_transitions']} |",
        f"| Cross-Speaker Transitions | {totals['cross_speaker_transitions']} |",
        f"| Disk-Verified Verbatim Transition Examples | {totals['disk_verified_count']} / {totals['verified_examples_count']} (100.0%) |",
        "",
        "## Global Move Catalog & Recommended Next Moves",
        "",
        "| Move Family | Label | Total Events | Outgoing Transitions | Top Empirical Next Moves (`prob`, `lift`) |",
        "|---|---|---:|---:|---|",
    ]

    for item in payload["move_catalog"]:
        recs = ", ".join(
            f"`{r['to_move']}` ({r['prob'] * 100:.1f}%, n={r['count']}, lift={r['lift']}x)"
            for r in item["recommended_next"]
        ) or "—"
        lines.append(
            f"| `{item['move_id']}` | {item['label']} | {item['total_events']} | "
            f"{item['outgoing_transitions']} | {recs} |"
        )

    lines.extend(
        [
            "",
            "## Per-Arena Top Move Transitions (All 6 Canonical Arenas)",
            "",
        ]
    )

    for arena_id, arena_label in CANONICAL_ARENAS:
        arena_data = payload["by_arena"][arena_id]
        lines.extend(
            [
                f"### {arena_label} (`{arena_id}`)",
                f"- **Transcripts Scanned:** {arena_data['transcripts_scanned']} | **Local Transitions:** {arena_data['total_transitions']} | **Epistemic Status:** `{arena_data['epistemic_status']}`",
                "",
                "| From Move | To Move | Count | P(To \\| From) | Lift | Same-Speaker | Cross-Speaker |",
                "|---|---|---:|---:|---:|---:|---:|",
            ]
        )
        for tr in arena_data["top_transitions"][:8]:
            lines.append(
                f"| `{tr['from_move']}` | `{tr['to_move']}` | {tr['count']} | "
                f"{tr['prob'] * 100:.1f}% | {tr['lift']}x | {tr['same_speaker_count']} | "
                f"{tr['cross_speaker_count']} |"
            )
        lines.append("")

    cse = payload["cross_speaker_escalation"]
    lines.extend(
        [
            "## Cross-Speaker Adversarial Escalation (3 Multi-Speaker Portals)",
            "",
            f"- **Portals Included:** {', '.join(f'`{p}`' for p in cse['portals_included'])}",
            f"- **Total Cross-Speaker Transitions:** {cse['total_cross_speaker_transitions']}",
            f"- **Epistemic Status:** `{cse['epistemic_status']}`",
            "",
            "| Speaker A Move | Speaker B Counter-Move | Count | P(B \\| A) | Lift |",
            "|---|---|---:|---:|---:|",
        ]
    )
    for esc in cse["top_escalations"][:12]:
        lines.append(
            f"| `{esc['from_move']}` | `{esc['to_move']}` | {esc['count']} | "
            f"{esc['prob'] * 100:.1f}% | {esc['lift']}x |"
        )

    lines.extend(
        [
            "",
            "## Representative Disk-Verified Transition Examples (2 per Arena)",
            "",
        ]
    )

    shown_per_arena: Counter[str] = Counter()
    for ex in payload["verified_examples"]:
        if shown_per_arena[ex["arena"]] >= 2:
            continue
        shown_per_arena[ex["arena"]] += 1
        speaker_tag = "Same speaker" if ex["same_speaker"] else f"Cross-speaker (`{ex['speaker_from']}` -> `{ex['speaker_to']}`)"
        lines.extend(
            [
                f"### {ex['id']} — {ex['arena_label']}: `{ex['from_move']}` -> `{ex['to_move']}`",
                f"- **Source:** `{ex['source_file']}` (lines {ex['line_start_from']} -> {ex['line_start_to']}, `{ex['verification_mode']}`, {speaker_tag})",
                f"- **From (`{ex['from_label']}`):** \"{ex['quote_from']}\"",
                f"- **To (`{ex['to_label']}`):** \"{ex['quote_to']}\"",
                "",
            ]
        )

    return "\n".join(lines).rstrip() + "\n"


def build_atlas() -> dict[str, Any]:
    """Walk all 585 transcripts, compute Markov matrices, verify examples, and emit outputs."""
    t0 = time.perf_counter()
    promoted_jobs, total_jobs = load_promotion_status()

    global_trans_counts: Counter[tuple[str, str]] = Counter()
    arena_trans_counts: dict[str, Counter[tuple[str, str]]] = {
        a_id: Counter() for a_id, _ in CANONICAL_ARENAS
    }
    arena_same_counts: dict[str, Counter[tuple[str, str]]] = {
        a_id: Counter() for a_id, _ in CANONICAL_ARENAS
    }
    arena_cross_counts: dict[str, Counter[tuple[str, str]]] = {
        a_id: Counter() for a_id, _ in CANONICAL_ARENAS
    }
    cross_speaker_portal_counts: Counter[tuple[str, str]] = Counter()
    move_event_counts: Counter[str] = Counter()

    arena_transcript_counts: Counter[str] = Counter()
    corpora_seen: set[str] = set()
    primary_transcripts = 0
    youtube_transcripts = 0
    transcripts_with_transitions = 0
    total_move_events = 0
    total_transitions = 0
    same_speaker_transitions = 0
    cross_speaker_transitions = 0

    candidates_by_arena: dict[str, list[dict[str, Any]]] = defaultdict(list)

    # 1. Walk all 4 primary portals (105 transcripts)
    for manifest_path in sorted(PORTALS_ROOT.glob("*/portal-manifest.json")):
        portal_dir = manifest_path.parent
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        corpus = manifest["portal"]
        arena = manifest["arena"]
        arena_label = ARENA_LABELS[arena]
        is_multi_speaker = corpus in MULTI_SPEAKER_PORTALS

        for item in manifest.get("items", []):
            clean_abs = portal_dir / item["clean_file"]
            turns_abs = portal_dir / item["turns_file"]
            if not clean_abs.exists() or not turns_abs.exists():
                raise FileNotFoundError(f"Missing portal transcript files for {item.get('id')}")

            primary_transcripts += 1
            arena_transcript_counts[arena] += 1
            corpora_seen.add(corpus)

            raw_text = clean_abs.read_text(encoding="utf-8")
            turns = json.loads(turns_abs.read_text(encoding="utf-8"))
            source_file = str(clean_abs.relative_to(ROOT))
            source_id = str(item["id"])
            source_title = str(item["title"])
            source_url = str(item.get("source_url", ""))

            search_cursor = 0
            raw_events: list[dict[str, Any]] = []
            for idx, turn in enumerate(turns):
                t_text = str(turn.get("text", ""))
                if not t_text:
                    continue
                pos = raw_text.find(t_text, search_cursor)
                if pos == -1:
                    pos = raw_text.find(t_text)
                if pos == -1:
                    continue
                search_cursor = pos + len(t_text)
                speaker = str(turn.get("speaker", "")).strip() or "Unknown Speaker"
                turn_index = int(turn.get("turn_index", idx))
                raw_events.extend(
                    _detect_events_in_span(
                        t_text,
                        base_offset=pos,
                        speaker=speaker,
                        turn_index=turn_index,
                        turn_start=pos,
                        turn_end=pos + len(t_text),
                    )
                )

            collapsed = _collapse_consecutive_moves(raw_events)
            for ev in collapsed:
                move_event_counts[ev["move_id"]] += 1
            total_move_events += len(collapsed)

            file_has_trans = False
            file_examples_added = 0
            for i in range(len(collapsed) - 1):
                ev_a = collapsed[i]
                ev_b = collapsed[i + 1]
                if ev_a["move_id"] == ev_b["move_id"]:
                    continue
                dist_chars = ev_b["char_start"] - ev_a["char_end"]
                turn_gap = (
                    (ev_b["turn_index"] - ev_a["turn_index"])
                    if (ev_a["turn_index"] is not None and ev_b["turn_index"] is not None)
                    else 999
                )
                if not (dist_chars <= MAX_TRANSITION_CHARS or (0 <= turn_gap <= MAX_PORTAL_TURN_GAP)):
                    continue

                file_has_trans = True
                pair = (ev_a["move_id"], ev_b["move_id"])
                same_spk = (
                    True
                    if not is_multi_speaker
                    else (ev_a["speaker"].lower() == ev_b["speaker"].lower())
                )

                global_trans_counts[pair] += 1
                arena_trans_counts[arena][pair] += 1
                total_transitions += 1
                if same_spk:
                    same_speaker_transitions += 1
                    arena_same_counts[arena][pair] += 1
                else:
                    cross_speaker_transitions += 1
                    arena_cross_counts[arena][pair] += 1
                    if is_multi_speaker:
                        cross_speaker_portal_counts[pair] += 1

                # Extract clean disk-verifiable example candidate when events are close
                if (
                    0 <= dist_chars <= MAX_EXAMPLE_GAP_CHARS
                    and file_examples_added < 12
                ):
                    q_from = _extract_portal_quote_for_event(
                        raw_text, ev_a, min_bound=0, max_bound=ev_b["char_start"]
                    )
                    if q_from is not None:
                        a_s, a_e, quote_from = q_from
                        q_to = _extract_portal_quote_for_event(
                            raw_text, ev_b, min_bound=a_e, max_bound=len(raw_text)
                        )
                        if q_to is not None:
                            b_s, b_e, quote_to = q_to
                            candidates_by_arena[arena].append(
                                {
                                    "from_move": ev_a["move_id"],
                                    "to_move": ev_b["move_id"],
                                    "arena": arena,
                                    "arena_label": arena_label,
                                    "corpus": corpus,
                                    "source_type": "primary",
                                    "source_id": source_id,
                                    "source_title": source_title,
                                    "source_url": source_url,
                                    "source_file": source_file,
                                    "same_speaker": same_spk,
                                    "speaker_from": ev_a["speaker"],
                                    "speaker_to": ev_b["speaker"],
                                    "quote_from": quote_from,
                                    "quote_to": quote_to,
                                    "char_start_from": a_s,
                                    "char_end_from": a_e,
                                    "line_start_from": raw_text.count("\n", 0, a_s) + 1,
                                    "char_start_to": b_s,
                                    "char_end_to": b_e,
                                    "line_start_to": raw_text.count("\n", 0, b_s) + 1,
                                    "verification_mode": "exact_literal",
                                    "gap_chars": b_s - a_e,
                                }
                            )
                            file_examples_added += 1

            if file_has_trans:
                transcripts_with_transitions += 1

    # 2. Walk all 14 YouTube corpora (480 transcripts)
    meta_map = _load_youtube_metadata_map()
    for corpus in sorted(YOUTUBE_CORPUS_TO_ARENA.keys()):
        arena = YOUTUBE_CORPUS_TO_ARENA[corpus]
        arena_label = ARENA_LABELS[arena]
        clean_dir = YOUTUBE_TRANSCRIPTS_ROOT / corpus / "clean"
        for clean_path in sorted(clean_dir.glob("*.txt")):
            youtube_transcripts += 1
            arena_transcript_counts[arena] += 1
            corpora_seen.add(corpus)

            raw_text = clean_path.read_text(encoding="utf-8")
            source_file = str(clean_path.relative_to(ROOT))
            stem = clean_path.stem
            vid = stem.split("-", 1)[1] if "-" in stem else stem
            meta = meta_map.get((corpus, vid), {})
            source_title = meta.get("title") or stem
            source_url = meta.get("webpage_url") or f"https://www.youtube.com/watch?v={vid}"
            speaker = meta.get("channel") or corpus

            raw_events = _detect_events_in_span(
                raw_text,
                base_offset=0,
                speaker=speaker,
                turn_index=None,
            )
            collapsed = _collapse_consecutive_moves(raw_events)
            for ev in collapsed:
                move_event_counts[ev["move_id"]] += 1
            total_move_events += len(collapsed)

            file_has_trans = False
            file_examples_added = 0
            for i in range(len(collapsed) - 1):
                ev_a = collapsed[i]
                ev_b = collapsed[i + 1]
                if ev_a["move_id"] == ev_b["move_id"]:
                    continue
                dist_chars = ev_b["char_start"] - ev_a["char_end"]
                if dist_chars > MAX_TRANSITION_CHARS:
                    continue

                file_has_trans = True
                pair = (ev_a["move_id"], ev_b["move_id"])
                global_trans_counts[pair] += 1
                arena_trans_counts[arena][pair] += 1
                arena_same_counts[arena][pair] += 1
                total_transitions += 1
                same_speaker_transitions += 1

                if (
                    0 <= dist_chars <= MAX_EXAMPLE_GAP_CHARS
                    and file_examples_added < 6
                ):
                    q_from = _extract_youtube_quote_for_event(
                        raw_text, ev_a, min_bound=0, max_bound=ev_b["char_start"]
                    )
                    if q_from is not None:
                        a_s, a_e, quote_from = q_from
                        q_to = _extract_youtube_quote_for_event(
                            raw_text, ev_b, min_bound=a_e, max_bound=len(raw_text)
                        )
                        if q_to is not None:
                            b_s, b_e, quote_to = q_to
                            candidates_by_arena[arena].append(
                                {
                                    "from_move": ev_a["move_id"],
                                    "to_move": ev_b["move_id"],
                                    "arena": arena,
                                    "arena_label": arena_label,
                                    "corpus": corpus,
                                    "source_type": "youtube",
                                    "source_id": vid,
                                    "source_title": source_title,
                                    "source_url": source_url,
                                    "source_file": source_file,
                                    "same_speaker": True,
                                    "speaker_from": speaker,
                                    "speaker_to": speaker,
                                    "quote_from": quote_from,
                                    "quote_to": quote_to,
                                    "char_start_from": a_s,
                                    "char_end_from": a_e,
                                    "line_start_from": raw_text.count("\n", 0, a_s) + 1,
                                    "char_start_to": b_s,
                                    "char_end_to": b_e,
                                    "line_start_to": raw_text.count("\n", 0, b_s) + 1,
                                    "verification_mode": "exact_slice_ws_collapsed",
                                    "gap_chars": b_s - a_e,
                                }
                            )
                            file_examples_added += 1

            if file_has_trans:
                transcripts_with_transitions += 1

    # 3. Compute Markov transition matrices (global, 6 arenas, cross-speaker escalation)
    global_matrix, global_recs = _build_markov_matrix(global_trans_counts)

    move_catalog: list[dict[str, Any]] = []
    for move_id in MOVE_IDS:
        move_catalog.append(
            {
                "move_id": move_id,
                "label": MOVE_FAMILIES[move_id]["label"],
                "total_events": move_event_counts[move_id],
                "outgoing_transitions": global_matrix[move_id]["outgoing_total"],
                "recommended_next": global_recs[move_id],
            }
        )

    by_arena: dict[str, dict[str, Any]] = {}
    for arena_id, arena_label in CANONICAL_ARENAS:
        a_counts = arena_trans_counts[arena_id]
        a_matrix, a_recs = _build_markov_matrix(a_counts)
        top_transitions: list[dict[str, Any]] = []
        for (from_m, to_m), cnt in a_counts.items():
            cell = a_matrix[from_m]["transitions"][to_m]
            top_transitions.append(
                {
                    "from_move": from_m,
                    "to_move": to_m,
                    "count": cnt,
                    "prob": cell["prob"],
                    "lift": cell["lift"],
                    "same_speaker_count": arena_same_counts[arena_id][(from_m, to_m)],
                    "cross_speaker_count": arena_cross_counts[arena_id][(from_m, to_m)],
                }
            )
        top_transitions.sort(
            key=lambda r: (-r["count"], -r["lift"], r["from_move"], r["to_move"])
        )
        by_arena[arena_id] = {
            "arena_id": arena_id,
            "label": arena_label,
            "transcripts_scanned": arena_transcript_counts[arena_id],
            "total_transitions": sum(a_counts.values()),
            "top_transitions": top_transitions[:12],
            "next_move_recommendations": a_recs,
            "epistemic_status": "provisional",
        }

    cse_matrix, _ = _build_markov_matrix(cross_speaker_portal_counts)
    top_escalations: list[dict[str, Any]] = []
    for (from_m, to_m), cnt in cross_speaker_portal_counts.items():
        cell = cse_matrix[from_m]["transitions"][to_m]
        top_escalations.append(
            {
                "from_move": from_m,
                "to_move": to_m,
                "count": cnt,
                "prob": cell["prob"],
                "lift": cell["lift"],
            }
        )
    top_escalations.sort(
        key=lambda r: (-r["count"], -r["lift"], r["from_move"], r["to_move"])
    )

    cross_speaker_escalation = {
        "portals_included": list(MULTI_SPEAKER_PORTALS),
        "total_cross_speaker_transitions": sum(cross_speaker_portal_counts.values()),
        "top_escalations": top_escalations[:15],
        "epistemic_status": "provisional",
    }

    # 4. Select & disk-verify verbatim transition examples
    verified_examples = _select_verified_examples(candidates_by_arena)

    payload: dict[str, Any] = {
        "schema_version": "1.0",
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "epistemic_status": "provisional",
        "promoted_jobs": promoted_jobs,
        "total_jobs": total_jobs,
        "claim_boundary": CLAIM_BOUNDARY,
        "totals": {
            "transcripts_scanned": primary_transcripts + youtube_transcripts,
            "primary_transcripts": primary_transcripts,
            "youtube_transcripts": youtube_transcripts,
            "corpora_covered": len(corpora_seen),
            "arenas_covered": len(by_arena),
            "move_families": len(MOVE_IDS),
            "transcripts_with_transitions": transcripts_with_transitions,
            "total_move_events": total_move_events,
            "total_transitions": total_transitions,
            "same_speaker_transitions": same_speaker_transitions,
            "cross_speaker_transitions": cross_speaker_transitions,
            "verified_examples_count": len(verified_examples),
            "disk_verified_count": len(verified_examples),
            "disk_verified_ratio": 1.0,
        },
        "move_catalog": move_catalog,
        "global_matrix": global_matrix,
        "by_arena": by_arena,
        "cross_speaker_escalation": cross_speaker_escalation,
        "verified_examples": verified_examples,
    }

    # 5. Fail-closed verification gate BEFORE writing any output files
    verify_transition_examples_on_disk(payload)

    # 6. Write JSON & Markdown outputs
    OUT_JSON.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    OUT_MD.write_text(_render_markdown(payload), encoding="utf-8")

    elapsed = time.perf_counter() - t0
    print(
        f"Built transition-escalation-atlas in {elapsed:.2f}s: "
        f"{payload['totals']['transcripts_scanned']} transcripts "
        f"({payload['totals']['primary_transcripts']} primary + {payload['totals']['youtube_transcripts']} YouTube), "
        f"{payload['totals']['corpora_covered']} corpora, "
        f"{payload['totals']['arenas_covered']} arenas, "
        f"{payload['totals']['total_move_events']} move events, "
        f"{payload['totals']['total_transitions']} transitions "
        f"({payload['totals']['same_speaker_transitions']} same-speaker, "
        f"{payload['totals']['cross_speaker_transitions']} cross-speaker), "
        f"{payload['totals']['disk_verified_count']}/{payload['totals']['verified_examples_count']} "
        f"disk-verified examples (100.0%)."
    )
    return payload


if __name__ == "__main__":
    build_atlas()
