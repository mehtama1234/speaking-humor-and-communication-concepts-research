#!/usr/bin/env python3
"""Quantitative Arena & Role Behavioral Signatures + 8 Master Speaker Archetypes.

Scans ALL 585 local transcripts:
  - 480 YouTube transcripts under raw-material/youtube/transcripts/*/clean/*.txt (+ cues/*.json)
  - 105 primary-source transcripts under raw-material/portals/*/turns/*.json

Maps all 14 YouTube corpora and 4 primary portals onto the 6 canonical arenas from
analysis/master-speaking-architecture.json, computes empirical Arena Behavioral
Signatures (6 arenas) and Role Behavioral Signatures (9 speaker roles), and
synthesizes 8 provisional Master Speaker Archetypes grounded in real corpus
metrics and verbatim transcript excerpts.

Outputs:
  - analysis/speaker-archetypes.json
  - analysis/speaker-archetypes.md

Epistemic status: provisional (0/18 communication jobs promoted; descriptive
behavioral signatures only — no causal effectiveness claims until human pilot
gates close).
"""

from __future__ import annotations

import json
import re
import statistics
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
    REFRAME_RE,
)
from run_deep_cross_corpus_analysis import MOVE_FAMILIES  # noqa: E402

YOUTUBE_ROOT = ROOT / "raw-material" / "youtube" / "transcripts"
PORTALS_ROOT = ROOT / "raw-material" / "portals"
PROMOTION_STATUS_PATH = ROOT / "analysis" / "promotion-status.json"
OUT_JSON = ROOT / "analysis" / "speaker-archetypes.json"
OUT_MD = ROOT / "analysis" / "speaker-archetypes.md"

CANONICAL_ARENAS: list[tuple[str, str]] = [
    ("courtroom_cross_exam", "Courtroom Cross-Exam"),
    ("congressional_hearing", "Congressional Hearing"),
    ("formal_debate", "Formal Debate"),
    ("motivational_keynote", "Motivational Keynote"),
    ("executive_qa", "Executive Q&A"),
    ("standup_storytelling", "Stand-up & Storytelling"),
]
ARENA_LABELS: dict[str, str] = dict(CANONICAL_ARENAS)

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

CANONICAL_ROLES: list[tuple[str, str, str]] = [
    ("scotus_justice", "SCOTUS Justice (Questioner)", "courtroom_cross_exam"),
    ("scotus_advocate", "SCOTUS Advocate (Responder)", "courtroom_cross_exam"),
    ("congress_questioner", "Congressional Questioner", "congressional_hearing"),
    ("congress_witness", "Congressional Witness", "congressional_hearing"),
    ("debate_moderator", "Debate Moderator", "formal_debate"),
    ("debate_candidate", "Debate Candidate", "formal_debate"),
    ("keynote_orator", "Keynote & Landmark Orator", "motivational_keynote"),
    ("executive_coach", "Executive & Tactical Coach", "executive_qa"),
    ("storyteller_comic", "Storyteller & Stand-Up Comic", "standup_storytelling"),
]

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

DEBATE_CANDIDATE_TOKENS: frozenset[str] = frozenset(
    {
        "trump",
        "biden",
        "obama",
        "obam",
        "pence",
        "romney",
        "romnehy",
        "mccain",
        "clinton",
        "kaine",
        "ryan",
        "harris",
        "palin",
        "carter",
        "reagan",
        "anderson",
        "ford",
        "kennedy",
        "nixon",
    }
)

CONGRESS_QUESTIONER_PREFIX_RE = re.compile(
    r"^(?:chairman|chairwoman|chair|senator|representative|rep\.|congressman|congresswoman|ranking\s+member)\b",
    re.I,
)
CONGRESS_WITNESS_PREFIX_RE = re.compile(
    r"^(?:secretary|director|dr\.|general|admiral|ambassador|commissioner|administrator|"
    r"inspector|chief|professor|judge|attorney|assistant\s+secretary|deputy|under\s+secretary|"
    r"comptroller|auditor|governor|mayor|superintendent)\b",
    re.I,
)

HEDGE_RE = re.compile(
    r"\b(?:um|uh|basically|sort\s+of|kind\s+of|honestly|to\s+be\s+honest|i\s+guess|"
    r"maybe|perhaps|probably|somewhat)\b",
    re.I,
)
ANCHOR_RE = re.compile(
    r"\b(?:\d+(?:[.,]\d+)?%?|section|article|statute|amendment|page|record|exhibit|"
    r"percent|million|billion|thousand|dollar|report|audit|study|data|evidence|"
    r"january|february|march|april|may|june|july|august|september|october|november|december)\b",
    re.I,
)
WE_PRONOUN_RE = re.compile(r"\b(?:we|us|our|ours|ourselves)\b", re.I)
I_PRONOUN_RE = re.compile(r"\b(?:i|me|my|mine|myself)\b", re.I)
SENTENCE_SPLIT_RE = re.compile(r"[.!?]+")

COMPILED_MOVES: dict[str, list[re.Pattern[str]]] = {
    mid: [re.compile(pat, re.I) for pat in spec["patterns"]]
    for mid, spec in MOVE_FAMILIES.items()
}

STORY_SCENE_RE = re.compile(
    r"\b(?:i\s+remember\s+when|i\s+was\s+sitting|i\s+walked\s+into|one\s+day|last\s+week|"
    r"years\s+ago|at\s+the\s+moment|standing\s+in|i\s+looked\s+at)\b",
    re.I,
)
HUMOR_BENIGN_RE = re.compile(
    r"\b(?:you\s+know\s+that\s+feeling|we\s+all\s+do\s+this|i'm\s+kidding|true\s+story|"
    r"funny\s+thing|laughter|laugh|hilarious|joke|comedian|punchline|awkward)\b",
    re.I,
)
EXEC_BLUF_RE = re.compile(
    r"\b(?:the\s+bottom\s+line|in\s+one\s+sentence|put\s+simply|here's\s+the\s+key|"
    r"number\s+one|first\s+of\s+all|three\s+things|step\s+one|here's\s+what\s+you\s+say)\b",
    re.I,
)
MORAL_ELEVATION_RE = re.compile(
    r"\b(?:freedom|liberty|justice|courage|generation|nation|democracy|dignity|hope|"
    r"what\s+really\s+matters|more\s+importantly|together\s+we)\b",
    re.I,
)


def _clean_whitespace(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def _trim_quote(text: str, max_len: int = 240) -> str:
    cleaned = _clean_whitespace(text)
    if len(cleaned) <= max_len:
        return cleaned
    cut = cleaned[: max_len - 1]
    last_space = cut.rfind(" ")
    if last_space > max_len // 2:
        cut = cut[:last_space]
    return cut.rstrip(" ,;:") + "…"


def _sentence_lengths_and_spikes(text: str) -> tuple[list[int], int]:
    lengths: list[int] = []
    spikes = 0
    prev_len = 0
    for raw_s in SENTENCE_SPLIT_RE.split(text):
        words = raw_s.strip().split()
        slen = len(words)
        if slen < 2:
            continue
        lengths.append(slen)
        if prev_len >= 20 and 2 <= slen <= 8:
            spikes += 1
        prev_len = slen
    return lengths, spikes


def _count_move_families(text: str) -> Counter[str]:
    counts: Counter[str] = Counter()
    for mid, patterns in COMPILED_MOVES.items():
        hits = 0
        for rx in patterns:
            hits += len(rx.findall(text))
        if hits:
            counts[mid] = hits
    return counts


def _classify_scotus_role(speaker: str) -> str:
    tokens = set(re.findall(r"[a-z]+", speaker.lower()))
    if tokens & SCOTUS_JUSTICE_TOKENS:
        return "scotus_justice"
    return "scotus_advocate"


def _classify_debate_role(speaker: str) -> str:
    tokens = set(re.findall(r"[a-z]+", speaker.lower()))
    if tokens & DEBATE_CANDIDATE_TOKENS:
        return "debate_candidate"
    return "debate_moderator"


def _classify_congress_speakers(turns: list[dict[str, Any]]) -> dict[str, str]:
    by_speaker: dict[str, list[str]] = defaultdict(list)
    for t in turns:
        spk = str(t.get("speaker", "")).strip()
        txt = str(t.get("text", "")).strip()
        if spk and txt:
            by_speaker[spk].append(txt)

    roles: dict[str, str] = {}
    for spk, texts in by_speaker.items():
        if CONGRESS_QUESTIONER_PREFIX_RE.search(spk):
            roles[spk] = "congress_questioner"
        elif CONGRESS_WITNESS_PREFIX_RE.search(spk):
            roles[spk] = "congress_witness"
        else:
            q_turns = sum(1 for txt in texts if "?" in txt)
            q_ratio = q_turns / max(1, len(texts))
            avg_wc = sum(len(txt.split()) for txt in texts) / max(1, len(texts))
            if q_ratio >= 0.30 and avg_wc <= 160:
                roles[spk] = "congress_questioner"
            else:
                roles[spk] = "congress_witness"
    return roles


def _new_arena_acc() -> dict[str, Any]:
    return {
        "source_types": set(),
        "transcript_count": 0,
        "turn_count": 0,
        "word_count": 0,
        "turn_words": [],
        "sentence_words": [],
        "wpm_values": [],
        "cue_timestamped_words": 0,
        "pauses_ge_600ms": 0,
        "compression_spikes": 0,
        "hedges": 0,
        "anchors": 0,
        "questions": 0,
        "frame_pivots": 0,
        "interruptions": 0,
        "we_count": 0,
        "i_count": 0,
        "move_counts": Counter(),
    }


def _new_role_acc() -> dict[str, Any]:
    return {
        "turn_count": 0,
        "word_count": 0,
        "turn_words": [],
        "questions": 0,
        "hypotheticals": 0,
        "binary_locks": 0,
        "premise_separations": 0,
        "hedges": 0,
        "anchors": 0,
        "move_counts": Counter(),
    }


def _per_1k(count: int, words: int) -> float:
    return round((count / max(1, words)) * 1000.0, 2)


def _per_10k(count: int, words: int) -> float:
    return round((count / max(1, words)) * 10000.0, 2)


def _select_diverse_excerpts(
    candidates: list[dict[str, Any]], limit: int = 2
) -> list[dict[str, str]]:
    candidates.sort(key=lambda x: (-x["score"], x["source_id"], x["speaker"]))
    chosen: list[dict[str, str]] = []
    seen_sources: set[str] = set()
    seen_quotes: set[str] = set()
    for item in candidates:
        if item["source_id"] in seen_sources:
            continue
        q = _trim_quote(item["quote"])
        if q in seen_quotes or len(q) < 40:
            continue
        seen_sources.add(item["source_id"])
        seen_quotes.add(q)
        chosen.append(
            {
                "source_id": item["source_id"],
                "speaker": item["speaker"],
                "arena": item["arena"],
                "quote": q,
            }
        )
        if len(chosen) >= limit:
            break
    return chosen


def _extract_yt_excerpt_window(text: str, rx: re.Pattern[str]) -> str | None:
    cleaned = _clean_whitespace(text)
    m = rx.search(cleaned)
    if not m:
        return None
    start = max(0, m.start() - 40)
    # Snap start to sentence boundary if nearby
    for sep in (". ", "? ", "! "):
        idx = cleaned.rfind(sep, max(0, m.start() - 120), m.start())
        if idx != -1:
            start = idx + 2
            break
    else:
        if start > 0:
            sp = cleaned.find(" ", start)
            if sp != -1 and sp < m.start():
                start = sp + 1
    end = min(len(cleaned), start + 235)
    snippet = cleaned[start:end]
    # Prefer ending on a sentence boundary if one appears after match
    rel_end = m.end() - start
    for sep in (". ", "? ", "! "):
        idx = snippet.find(sep, max(rel_end, 80))
        if idx != -1:
            snippet = snippet[: idx + 1]
            break
    return _trim_quote(snippet, 240)


def analyze_corpus() -> dict[str, Any]:
    arena_acc: dict[str, dict[str, Any]] = {aid: _new_arena_acc() for aid, _ in CANONICAL_ARENAS}
    role_acc: dict[str, dict[str, Any]] = {rid: _new_role_acc() for rid, _, _ in CANONICAL_ROLES}

    excerpt_pools: dict[str, list[dict[str, Any]]] = defaultdict(list)

    primary_transcripts = 0
    youtube_transcripts = 0
    total_words = 0

    # 1. Process all primary-source portals (105 transcripts)
    for manifest_path in sorted(PORTALS_ROOT.glob("*/portal-manifest.json")):
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        portal = manifest["portal"]
        arena_id = manifest["arena"]
        if arena_id not in arena_acc:
            continue
        a_acc = arena_acc[arena_id]
        a_acc["source_types"].add("primary")

        for item in manifest.get("items", []):
            turns_path = manifest_path.parent / item["turns_file"]
            turns = json.loads(turns_path.read_text(encoding="utf-8"))
            if not turns:
                continue

            primary_transcripts += 1
            a_acc["transcript_count"] += 1
            source_id = item["id"]

            congress_roles = (
                _classify_congress_speakers(turns) if portal == "govinfo-congress" else {}
            )

            item_words = 0
            ts_starts: list[float] = []
            ts_ends: list[float] = []
            prev_end: float | None = None
            item_pauses_600 = 0

            for turn in turns:
                txt = _clean_whitespace(str(turn.get("text", "")))
                if not txt:
                    continue
                speaker = str(turn.get("speaker", "Unknown")).strip() or "Unknown"
                words = txt.split()
                wc = len(words)
                if wc == 0:
                    continue

                item_words += wc
                total_words += wc
                a_acc["turn_count"] += 1
                a_acc["word_count"] += wc
                a_acc["turn_words"].append(wc)

                s_lens, spikes = _sentence_lengths_and_spikes(txt)
                a_acc["sentence_words"].extend(s_lens)
                a_acc["compression_spikes"] += spikes

                hedges = len(HEDGE_RE.findall(txt))
                anchors = len(ANCHOR_RE.findall(txt))
                questions = txt.count("?")
                frame_pivots = len(REFRAME_RE.findall(txt)) + len(PREMISE_SEPARATION_RE.findall(txt))
                interruptions = 1 if CUTOFF_RE.search(txt) else 0
                we_cnt = len(WE_PRONOUN_RE.findall(txt))
                i_cnt = len(I_PRONOUN_RE.findall(txt))
                move_hits = _count_move_families(txt)

                a_acc["hedges"] += hedges
                a_acc["anchors"] += anchors
                a_acc["questions"] += questions
                a_acc["frame_pivots"] += frame_pivots
                a_acc["interruptions"] += interruptions
                a_acc["we_count"] += we_cnt
                a_acc["i_count"] += i_cnt
                a_acc["move_counts"].update(move_hits)

                # Timestamps (only oyez-scotus has real timestamps; others remain None)
                s_sec = turn.get("start_seconds")
                e_sec = turn.get("end_seconds")
                if isinstance(s_sec, (int, float)) and isinstance(e_sec, (int, float)):
                    ts_starts.append(float(s_sec))
                    ts_ends.append(float(e_sec))
                    if prev_end is not None and (float(s_sec) - prev_end) >= 0.6:
                        item_pauses_600 += 1
                    prev_end = float(e_sec)

                # Role assignment
                if portal == "oyez-scotus":
                    role_id = _classify_scotus_role(speaker)
                elif portal == "govinfo-congress":
                    role_id = congress_roles.get(speaker, "congress_witness")
                elif portal == "cpd-debates":
                    role_id = _classify_debate_role(speaker)
                else:
                    role_id = "keynote_orator"

                r_acc = role_acc[role_id]
                r_acc["turn_count"] += 1
                r_acc["word_count"] += wc
                r_acc["turn_words"].append(wc)
                r_acc["questions"] += questions
                hypo_cnt = len(HYPO_RE.findall(txt))
                bin_cnt = len(BINARY_LOCK_RE.findall(txt))
                prem_cnt = len(PREMISE_SEPARATION_RE.findall(txt))
                r_acc["hypotheticals"] += hypo_cnt
                r_acc["binary_locks"] += bin_cnt
                r_acc["premise_separations"] += prem_cnt
                r_acc["hedges"] += hedges
                r_acc["anchors"] += anchors
                r_acc["move_counts"].update(move_hits)

                # Mine verbatim archetype excerpt candidates directly from primary turns
                if role_id == "scotus_justice" and 18 <= wc <= 55 and hypo_cnt >= 1 and "?" in txt:
                    score = 10.0 + hypo_cnt * 3.0 + min(questions, 3) + (1.0 if anchors else 0.0)
                    excerpt_pools["socratic_stress_tester"].append(
                        {"score": score, "source_id": source_id, "speaker": speaker, "arena": arena_id, "quote": txt}
                    )
                elif role_id == "congress_questioner" and 16 <= wc <= 60 and bin_cnt >= 1 and "?" in txt:
                    score = 10.0 + bin_cnt * 3.5 + min(anchors, 3) + min(questions, 3)
                    excerpt_pools["record_lock_inquisitor"].append(
                        {"score": score, "source_id": source_id, "speaker": speaker, "arena": arena_id, "quote": txt}
                    )
                elif role_id == "scotus_advocate" and 18 <= wc <= 65 and (prem_cnt >= 1 or len(REFRAME_RE.findall(txt)) >= 1):
                    score = 10.0 + prem_cnt * 4.0 + len(REFRAME_RE.findall(txt)) * 2.0 + min(anchors, 2)
                    excerpt_pools["composed_premise_separator"].append(
                        {"score": score, "source_id": source_id, "speaker": speaker, "arena": arena_id, "quote": txt}
                    )
                elif role_id == "debate_candidate" and 20 <= wc <= 65 and (
                    len(REFRAME_RE.findall(txt)) >= 1 or move_hits.get("contrast_reframe", 0) >= 1
                ):
                    score = 10.0 + move_hits.get("contrast_reframe", 0) * 3.0 + len(REFRAME_RE.findall(txt)) * 2.5 + min(anchors, 2)
                    excerpt_pools["contrast_pivot_debater"].append(
                        {"score": score, "source_id": source_id, "speaker": speaker, "arena": arena_id, "quote": txt}
                    )
                elif role_id == "keynote_orator" and portal == "millercenter-speeches" and 20 <= wc <= 65:
                    moral_hits = len(MORAL_ELEVATION_RE.findall(txt))
                    if moral_hits >= 2 and we_cnt >= 2:
                        score = 10.0 + moral_hits * 2.5 + min(we_cnt, 5) + spikes * 2.0
                        excerpt_pools["moral_elevation_orator"].append(
                            {"score": score, "source_id": source_id, "speaker": speaker, "arena": arena_id, "quote": txt}
                        )

            if ts_starts and ts_ends:
                dur_sec = max(ts_ends) - min(ts_starts)
                if dur_sec > 30:
                    wpm = item_words / (dur_sec / 60.0)
                    if 60.0 <= wpm <= 260.0:
                        a_acc["wpm_values"].append(wpm)

    # 2. Process all 480 YouTube transcripts
    for corpus_dir in sorted(YOUTUBE_ROOT.iterdir()):
        if not corpus_dir.is_dir():
            continue
        corpus_slug = corpus_dir.name
        arena_id = YOUTUBE_CORPUS_TO_ARENA.get(corpus_slug)
        if not arena_id:
            continue

        a_acc = arena_acc[arena_id]
        a_acc["source_types"].add("youtube")

        if arena_id == "motivational_keynote":
            role_id = "keynote_orator"
        elif arena_id == "executive_qa":
            role_id = "executive_coach"
        else:
            role_id = "storyteller_comic"
        r_acc = role_acc[role_id]

        clean_dir = corpus_dir / "clean"
        cues_dir = corpus_dir / "cues"
        for clean_path in sorted(clean_dir.glob("*.txt")):
            raw_text = clean_path.read_text(encoding="utf-8", errors="ignore")
            txt = _clean_whitespace(raw_text)
            words = txt.split()
            wc = len(words)
            if wc == 0:
                continue

            youtube_transcripts += 1
            total_words += wc
            a_acc["transcript_count"] += 1
            a_acc["turn_count"] += 1
            a_acc["word_count"] += wc
            a_acc["turn_words"].append(wc)

            s_lens, spikes = _sentence_lengths_and_spikes(txt)
            a_acc["sentence_words"].extend(s_lens)
            a_acc["compression_spikes"] += spikes

            hedges = len(HEDGE_RE.findall(txt))
            anchors = len(ANCHOR_RE.findall(txt))
            questions = txt.count("?")
            frame_pivots = len(REFRAME_RE.findall(txt)) + len(PREMISE_SEPARATION_RE.findall(txt))
            we_cnt = len(WE_PRONOUN_RE.findall(txt))
            i_cnt = len(I_PRONOUN_RE.findall(txt))
            move_hits = _count_move_families(txt)

            a_acc["hedges"] += hedges
            a_acc["anchors"] += anchors
            a_acc["questions"] += questions
            a_acc["frame_pivots"] += frame_pivots
            a_acc["we_count"] += we_cnt
            a_acc["i_count"] += i_cnt
            a_acc["move_counts"].update(move_hits)

            r_acc["turn_count"] += 1
            r_acc["word_count"] += wc
            r_acc["turn_words"].append(wc)
            r_acc["questions"] += questions
            r_acc["hypotheticals"] += len(HYPO_RE.findall(txt))
            r_acc["binary_locks"] += len(BINARY_LOCK_RE.findall(txt))
            r_acc["premise_separations"] += len(PREMISE_SEPARATION_RE.findall(txt))
            r_acc["hedges"] += hedges
            r_acc["anchors"] += anchors
            r_acc["move_counts"].update(move_hits)

            # Cue-based WPM & pauses
            cue_path = cues_dir / f"{clean_path.stem}.json"
            if cue_path.is_file():
                try:
                    cues = json.loads(cue_path.read_text(encoding="utf-8"))
                except Exception:
                    cues = []
                if isinstance(cues, list) and cues:
                    dedup_cues = []
                    prev_t = None
                    for c in cues:
                        ct = str(c.get("text", "")).strip()
                        if not ct or ct == prev_t:
                            continue
                        prev_t = ct
                        dedup_cues.append(c)
                    if dedup_cues:
                        first_s = dedup_cues[0].get("start_seconds")
                        last_e = dedup_cues[-1].get("end_seconds")
                        if (
                            isinstance(first_s, (int, float))
                            and isinstance(last_e, (int, float))
                            and last_e > first_s + 30
                        ):
                            wpm = wc / ((last_e - first_s) / 60.0)
                            if 60.0 <= wpm <= 260.0:
                                a_acc["wpm_values"].append(wpm)
                                a_acc["cue_timestamped_words"] += wc
                                prev_end_c: float | None = None
                                p600 = 0
                                for c in dedup_cues:
                                    cs = c.get("start_seconds")
                                    ce = c.get("end_seconds")
                                    if isinstance(cs, (int, float)) and isinstance(prev_end_c, (int, float)):
                                        if (cs - prev_end_c) >= 0.6:
                                            p600 += 1
                                    if isinstance(ce, (int, float)):
                                        prev_end_c = float(ce)
                                a_acc["pauses_ge_600ms"] += p600

            # Mine verbatim YouTube excerpts for Executive, Storyteller, and Humor archetypes
            source_id = f"{corpus_slug}/{clean_path.stem}"
            speaker_label = corpus_slug.replace("-wave-1", "").replace("-wave-2-starter", "").replace("-wave-2", "").replace("-wave-3-starter", "").replace("-", " ").title()

            if arena_id == "executive_qa":
                snippet = _extract_yt_excerpt_window(txt, EXEC_BLUF_RE)
                if snippet and ">>" not in snippet and snippet[0].isupper():
                    score = 10.0 + len(EXEC_BLUF_RE.findall(snippet)) * 3.0 + (1.5 if len(snippet) >= 90 else 0.0)
                    excerpt_pools["executive_bottom_line_architect"].append(
                        {"score": score, "source_id": source_id, "speaker": speaker_label, "arena": arena_id, "quote": snippet}
                    )
            elif arena_id == "standup_storytelling":
                if corpus_slug in ("matthew-dicks-wave-1", "ali-siddiq-wave-2"):
                    snippet = _extract_yt_excerpt_window(txt, STORY_SCENE_RE)
                    if snippet and ">>" not in snippet and snippet[0].isupper():
                        bonus = 2.0 if corpus_slug == "matthew-dicks-wave-1" else 1.0
                        score = 10.0 + bonus + len(STORY_SCENE_RE.findall(snippet)) * 2.5
                        excerpt_pools["scene_first_storyteller"].append(
                            {"score": score, "source_id": source_id, "speaker": speaker_label, "arena": arena_id, "quote": snippet}
                        )
                if corpus_slug in ("dry-bar-comedy-wave-2-starter", "andrew-tarvin-wave-1", "ali-siddiq-wave-2"):
                    snippet = _extract_yt_excerpt_window(txt, HUMOR_BENIGN_RE)
                    if snippet and ">>" not in snippet and snippet[0].isupper() and "[laughter]" not in snippet.lower():
                        bonus = 3.0 if corpus_slug in ("dry-bar-comedy-wave-2-starter", "andrew-tarvin-wave-1") else 1.0
                        score = 10.0 + bonus + len(HUMOR_BENIGN_RE.findall(snippet)) * 2.5
                        excerpt_pools["benign_violation_calibrator"].append(
                            {"score": score, "source_id": source_id, "speaker": speaker_label, "arena": arena_id, "quote": snippet}
                        )

    # 3. Build Arena Signatures (6 arenas)
    arena_signatures: list[dict[str, Any]] = []
    arena_by_id: dict[str, dict[str, Any]] = {}
    for aid, label in CANONICAL_ARENAS:
        acc = arena_acc[aid]
        wc = acc["word_count"]
        med_turn = round(statistics.median(acc["turn_words"]), 1) if acc["turn_words"] else 0.0
        med_sent = round(statistics.median(acc["sentence_words"]), 1) if acc["sentence_words"] else 0.0
        med_wpm = round(statistics.median(acc["wpm_values"]), 1) if acc["wpm_values"] else None
        pauses_1k = (
            round((acc["pauses_ge_600ms"] / acc["cue_timestamped_words"]) * 1000.0, 2)
            if acc["cue_timestamped_words"] > 0
            else None
        )
        comp_10k = _per_10k(acc["compression_spikes"], wc)
        hedge_1k = _per_1k(acc["hedges"], wc)
        anchor_1k = _per_1k(acc["anchors"], wc)
        q_1k = _per_1k(acc["questions"], wc)
        fp_1k = _per_1k(acc["frame_pivots"], wc)
        intr_1k = _per_1k(acc["interruptions"], wc)
        we_denom = acc["we_count"] + acc["i_count"]
        we_ratio = round(acc["we_count"] / we_denom, 4) if we_denom > 0 else 0.0

        top_moves = [
            {
                "family": mid,
                "label": MOVE_FAMILIES[mid]["label"],
                "per_10k": _per_10k(cnt, wc),
            }
            for mid, cnt in acc["move_counts"].most_common(5)
        ]

        wpm_note = f"{med_wpm} WPM median" if med_wpm is not None else "no audio timestamps (WPM null)"
        top_move_str = top_moves[0]["family"] if top_moves else "none"
        sig_summary = (
            f"{acc['transcript_count']} transcripts ({wc:,} words): median {med_turn}w/turn, "
            f"{med_sent}w/sentence, {q_1k} questions/1k, {anchor_1k} anchors/1k, "
            f"{fp_1k} frame-pivots/1k, {comp_10k} compression-spikes/10k, "
            f"we-ratio {we_ratio:.2f} ({wpm_note}; top move: {top_move_str})."
        )

        entry = {
            "arena_id": aid,
            "label": label,
            "source_types": sorted(acc["source_types"]),
            "transcript_count": acc["transcript_count"],
            "turn_count": acc["turn_count"],
            "word_count": wc,
            "median_turn_words": med_turn,
            "median_sentence_words": med_sent,
            "median_wpm": med_wpm,
            "pauses_ge_600ms_per_1k": pauses_1k,
            "compression_spikes_per_10k": comp_10k,
            "hedge_rate_per_1k": hedge_1k,
            "anchor_rate_per_1k": anchor_1k,
            "question_rate_per_1k": q_1k,
            "frame_pivot_rate_per_1k": fp_1k,
            "interruption_rate_per_1k": intr_1k,
            "pronoun_we_ratio": we_ratio,
            "top_move_families": top_moves,
            "signature_summary": sig_summary,
        }
        arena_signatures.append(entry)
        arena_by_id[aid] = entry

    # 4. Build Role Signatures (9 roles)
    role_signatures: list[dict[str, Any]] = []
    role_by_id: dict[str, dict[str, Any]] = {}
    for rid, rlabel, aid in CANONICAL_ROLES:
        acc = role_acc[rid]
        wc = acc["word_count"]
        med_turn = round(statistics.median(acc["turn_words"]), 1) if acc["turn_words"] else 0.0
        q_1k = _per_1k(acc["questions"], wc)
        hypo_1k = _per_1k(acc["hypotheticals"], wc)
        bin_1k = _per_1k(acc["binary_locks"], wc)
        prem_1k = _per_1k(acc["premise_separations"], wc)
        hedge_1k = _per_1k(acc["hedges"], wc)
        anchor_1k = _per_1k(acc["anchors"], wc)

        sig_summary = (
            f"{acc['turn_count']:,} turns ({wc:,} words, median {med_turn}w/turn): "
            f"{q_1k} questions/1k, {hypo_1k} hypotheticals/1k, {bin_1k} binary-locks/1k, "
            f"{prem_1k} premise-separations/1k, {anchor_1k} anchors/1k."
        )
        entry = {
            "role_id": rid,
            "label": rlabel,
            "arena_id": aid,
            "turn_count": acc["turn_count"],
            "word_count": wc,
            "median_turn_words": med_turn,
            "question_rate_per_1k": q_1k,
            "hypothetical_rate_per_1k": hypo_1k,
            "binary_lock_rate_per_1k": bin_1k,
            "premise_separation_rate_per_1k": prem_1k,
            "hedge_rate_per_1k": hedge_1k,
            "anchor_rate_per_1k": anchor_1k,
            "signature_summary": sig_summary,
        }
        role_signatures.append(entry)
        role_by_id[rid] = entry

    # 5. Synthesize 8 Master Speaker Archetypes grounded in computed signatures + verbatim excerpts
    def _dominant_move(aid: str, fallback: str) -> str:
        moves = arena_by_id[aid]["top_move_families"]
        return moves[0]["family"] if moves else fallback

    archetypes: list[dict[str, Any]] = [
        {
            "id": "socratic_stress_tester",
            "name": "The Socratic Stress-Tester",
            "arena_fit": "courtroom_cross_exam",
            "arena_label": ARENA_LABELS["courtroom_cross_exam"],
            "role_fit": "scotus_justice",
            "primary_engine": "adversarial_interrogation",
            "persona_id": "scotus_counsel",
            "status": "provisional",
            "signature_metrics": {
                "source_transcripts": arena_by_id["courtroom_cross_exam"]["transcript_count"],
                "median_turn_words": role_by_id["scotus_justice"]["median_turn_words"],
                "dominant_move_family": _dominant_move("courtroom_cross_exam", "question_hook"),
                "key_metric_label": "Hypothetical Stress-Test Rate (per 1k words)",
                "key_metric_value": role_by_id["scotus_justice"]["hypothetical_rate_per_1k"],
            },
            "core_mechanism": (
                "Tests a speaker's rule to its breaking point via rapid, compact hypothetical edge cases "
                "and boundary questions, closing abstract escape ramps before the responder can settle."
            ),
            "observable_markers": [
                f"Compact questioning turns (median {role_by_id['scotus_justice']['median_turn_words']} words/turn across {role_by_id['scotus_justice']['turn_count']:,} Justice turns).",
                f"High question density ({role_by_id['scotus_justice']['question_rate_per_1k']}/1k words) paired with elevated hypothetical stress-testing ({role_by_id['scotus_justice']['hypothetical_rate_per_1k']}/1k words).",
                f"High courtroom interruption cadence ({arena_by_id['courtroom_cross_exam']['interruption_rate_per_1k']} cutoffs/1k words) forcing immediate rule clarification.",
            ],
            "example_excerpts": _select_diverse_excerpts(excerpt_pools["socratic_stress_tester"], 2),
            "non_fit_boundary": (
                "Backfires in collaborative coaching, emotional crisis briefings, or early brainstorming "
                "where rapid boundary-testing triggers defensiveness instead of exploration."
            ),
            "recommended_moves": [
                "Lead with a single crisp edge-case hypothetical ('Suppose X...') instead of multi-part lectures.",
                "Hold to one limiting principle per turn; ask where the opponent's rule stops.",
                "Use short follow-ups (<30 words) to close ambiguity immediately after an evasive answer.",
            ],
        },
        {
            "id": "record_lock_inquisitor",
            "name": "The Record-Lock Inquisitor",
            "arena_fit": "congressional_hearing",
            "arena_label": ARENA_LABELS["congressional_hearing"],
            "role_fit": "congress_questioner",
            "primary_engine": "adversarial_interrogation",
            "persona_id": "congress_chair",
            "status": "provisional",
            "signature_metrics": {
                "source_transcripts": arena_by_id["congressional_hearing"]["transcript_count"],
                "median_turn_words": role_by_id["congress_questioner"]["median_turn_words"],
                "dominant_move_family": _dominant_move("congressional_hearing", "explicit_signpost"),
                "key_metric_label": "Binary Record-Lock Rate (per 1k words)",
                "key_metric_value": role_by_id["congress_questioner"]["binary_lock_rate_per_1k"],
            },
            "core_mechanism": (
                "Anchors every question to dated documents, statutes, or prior testimony under strict "
                "clock control, using closed yes/no commitments to prevent filibustering."
            ),
            "observable_markers": [
                f"Elevated binary-lock questioning ({role_by_id['congress_questioner']['binary_lock_rate_per_1k']}/1k words) backed by concrete record anchors ({role_by_id['congress_questioner']['anchor_rate_per_1k']}/1k words).",
                f"Low hedge density ({role_by_id['congress_questioner']['hedge_rate_per_1k']}/1k words) across {role_by_id['congress_questioner']['turn_count']:,} questioner turns.",
                "Sequences exhibit/date citation -> closed commitment -> escalation follow-up within a 5-minute clock.",
            ],
            "example_excerpts": _select_diverse_excerpts(excerpt_pools["record_lock_inquisitor"], 2),
            "non_fit_boundary": (
                "Damages trust in peer executive alignment or customer discovery where binary traps "
                "feel prosecutorial and shut down candid risk surfacing."
            ),
            "recommended_moves": [
                "Cite the exact document, date, or metric before asking the closed commitment question.",
                "Avoid open 'why' questions when you need a verifiable yes/no record admission.",
                "Reclaim the floor calmly ('Reclaiming my time') if the responder pivots off-topic.",
            ],
        },
        {
            "id": "composed_premise_separator",
            "name": "The Composed Premise-Separator",
            "arena_fit": "courtroom_cross_exam",
            "arena_label": ARENA_LABELS["courtroom_cross_exam"],
            "role_fit": "scotus_advocate",
            "primary_engine": "frame_reality_control",
            "persona_id": "scotus_counsel",
            "status": "provisional",
            "signature_metrics": {
                "source_transcripts": arena_by_id["courtroom_cross_exam"]["transcript_count"],
                "median_turn_words": role_by_id["scotus_advocate"]["median_turn_words"],
                "dominant_move_family": _dominant_move("courtroom_cross_exam", "contrast_reframe"),
                "key_metric_label": "Premise-Separation Rate (per 1k words)",
                "key_metric_value": role_by_id["scotus_advocate"]["premise_separation_rate_per_1k"],
            },
            "core_mechanism": (
                "Defuses loaded binary traps by splitting two conflated premises cleanly ('two distinct "
                "questions'), conceding the narrow factual point while resetting the governing legal or "
                "decision standard."
            ),
            "observable_markers": [
                f"Highest premise-separation density among primary responders ({role_by_id['scotus_advocate']['premise_separation_rate_per_1k']}/1k words) with low hedging ({role_by_id['scotus_advocate']['hedge_rate_per_1k']}/1k words).",
                f"Sustained substantive turns (median {role_by_id['scotus_advocate']['median_turn_words']} words/turn) anchored in statutory/record citations ({role_by_id['scotus_advocate']['anchor_rate_per_1k']}/1k words).",
                "Answers the core question in sentence one before drawing the two-track distinction.",
            ],
            "example_excerpts": _select_diverse_excerpts(excerpt_pools["composed_premise_separator"], 2),
            "non_fit_boundary": (
                "Reads as legalistic evasion if overused on simple factual questions that deserve a "
                "direct 'yes' or 'no' without qualification."
            ),
            "recommended_moves": [
                "Answer the narrow factual core first, then separate the conflated premise ('Two distinct issues...').",
                "Keep vocal composure and avoid mirroring the questioner's hostility or speed.",
                "Anchor your distinction to an objective criterion, statute, or dated record.",
            ],
        },
        {
            "id": "contrast_pivot_debater",
            "name": "The Contrast-Pivot Debater",
            "arena_fit": "formal_debate",
            "arena_label": ARENA_LABELS["formal_debate"],
            "role_fit": "debate_candidate",
            "primary_engine": "frame_reality_control",
            "persona_id": "oxford_debate",
            "status": "provisional",
            "signature_metrics": {
                "source_transcripts": arena_by_id["formal_debate"]["transcript_count"],
                "median_turn_words": role_by_id["debate_candidate"]["median_turn_words"],
                "dominant_move_family": _dominant_move("formal_debate", "contrast_reframe"),
                "key_metric_label": "Arena Frame-Pivot Rate (per 1k words)",
                "key_metric_value": arena_by_id["formal_debate"]["frame_pivot_rate_per_1k"],
            },
            "core_mechanism": (
                "Wins contested multi-audience exchanges by naming the opponent's frame explicitly, "
                "drawing a sharp binary contrast ('instead of X, the real choice is Y'), and pivoting "
                "to concrete voter/stakeholder outcomes before the clock expires."
            ),
            "observable_markers": [
                f"High frame-pivot density ({arena_by_id['formal_debate']['frame_pivot_rate_per_1k']}/1k words) and compression spikes ({arena_by_id['formal_debate']['compression_spikes_per_10k']}/10k words) across {arena_by_id['formal_debate']['transcript_count']} formal debates.",
                f"Substantive candidate responses (median {role_by_id['debate_candidate']['median_turn_words']} words/turn) paired with concrete numbers/dates ({role_by_id['debate_candidate']['anchor_rate_per_1k']}/1k words).",
                f"High inclusive-identity framing (we-ratio {arena_by_id['formal_debate']['pronoun_we_ratio']:.2f}) under moderator time pressure.",
            ],
            "example_excerpts": _select_diverse_excerpts(excerpt_pools["contrast_pivot_debater"], 2),
            "non_fit_boundary": (
                "Alienates technical or judicial audiences when contrast slogans substitute for "
                "answering the specific evidence question on the table."
            ),
            "recommended_moves": [
                "Use crisp 'Not X, but Y' contrast frames to redefine the scoreboard in one sentence.",
                "Grant a narrow point cleanly before pivoting to the higher-leverage criterion.",
                "Land a short punchline sentence (<=8 words) right after a longer evidence setup.",
            ],
        },
        {
            "id": "moral_elevation_orator",
            "name": "The Moral-Elevation Orator",
            "arena_fit": "motivational_keynote",
            "arena_label": ARENA_LABELS["motivational_keynote"],
            "role_fit": "keynote_orator",
            "primary_engine": "emotional_transport_elevation",
            "persona_id": "oxford_debate",
            "status": "provisional",
            "signature_metrics": {
                "source_transcripts": arena_by_id["motivational_keynote"]["transcript_count"],
                "median_turn_words": role_by_id["keynote_orator"]["median_turn_words"],
                "dominant_move_family": _dominant_move("motivational_keynote", "value_elevation"),
                "key_metric_label": "Inclusive 'We' Pronoun Ratio",
                "key_metric_value": arena_by_id["motivational_keynote"]["pronoun_we_ratio"],
            },
            "core_mechanism": (
                "Elevates a room from tactical dispute to shared civic or collective identity through "
                "inclusive 'we' framing, rhythmic sentence-length compression spikes, and concrete "
                "moral stakes."
            ),
            "observable_markers": [
                f"Strong inclusive identity framing (we-ratio {arena_by_id['motivational_keynote']['pronoun_we_ratio']:.2f}) across {arena_by_id['motivational_keynote']['transcript_count']} landmark speeches & keynotes.",
                f"High sentence-length compression spikes ({arena_by_id['motivational_keynote']['compression_spikes_per_10k']}/10k words) pairing expansive build-ups with short declarative landings.",
                f"Measured delivery cadence ({arena_by_id['motivational_keynote']['median_wpm']} WPM median on timestamped keynotes; {arena_by_id['motivational_keynote']['pauses_ge_600ms_per_1k']} pauses >=600ms/1k words).",
            ],
            "example_excerpts": _select_diverse_excerpts(excerpt_pools["moral_elevation_orator"], 2),
            "non_fit_boundary": (
                "Sounds performative or hollow in operational status reviews, incident postmortems, "
                "or cross-examinations where listeners want immediate root-cause facts."
            ),
            "recommended_moves": [
                "Shift from 'I' to shared 'we' when naming the stakes and collective identity.",
                "Follow a long contextual build-up (>=20 words) with a 4–8 word declarative landing.",
                "Anchor high values to one concrete historical or lived human detail.",
            ],
        },
        {
            "id": "executive_bottom_line_architect",
            "name": "The Executive Bottom-Line Architect",
            "arena_fit": "executive_qa",
            "arena_label": ARENA_LABELS["executive_qa"],
            "role_fit": "executive_coach",
            "primary_engine": "attention_predictive_control",
            "persona_id": "board_cfo",
            "status": "provisional",
            "signature_metrics": {
                "source_transcripts": arena_by_id["executive_qa"]["transcript_count"],
                "median_turn_words": role_by_id["executive_coach"]["median_turn_words"],
                "dominant_move_family": _dominant_move("executive_qa", "explicit_signpost"),
                "key_metric_label": "Median Speaking Cadence (WPM)",
                "key_metric_value": arena_by_id["executive_qa"]["median_wpm"] or 0.0,
            },
            "core_mechanism": (
                "Protects scarce executive working memory by front-loading the decision headline "
                "(BLUF), numbering the 2–3 supporting pillars explicitly, and stating honest uncertainty "
                "boundaries before objections arise."
            ),
            "observable_markers": [
                f"High explicit signposting & contrast-reframe density across {arena_by_id['executive_qa']['transcript_count']} executive/communication coaching transcripts ({arena_by_id['executive_qa']['word_count']:,} words).",
                f"Crisp median sentence length ({arena_by_id['executive_qa']['median_sentence_words']} words/sentence) and deliberate pacing ({arena_by_id['executive_qa']['median_wpm']} WPM median).",
                f"Elevated question-hook & direct-framing rate ({arena_by_id['executive_qa']['question_rate_per_1k']} questions/1k words) to keep rooms oriented.",
            ],
            "example_excerpts": _select_diverse_excerpts(excerpt_pools["executive_bottom_line_architect"], 2),
            "non_fit_boundary": (
                "Can feel cold or overly transactional in grief, conflict repair, or narrative "
                "keynotes where listeners need emotional resonance before a numbered framework."
            ),
            "recommended_moves": [
                "State the bottom-line recommendation in sentence one (15–55 crisp words).",
                "Number your route explicitly ('Three constraints: first..., second..., third...').",
                "Name the exact tradeoff or uncertainty boundary upfront to preempt skepticism.",
            ],
        },
        {
            "id": "scene_first_storyteller",
            "name": "The Scene-First Storyteller",
            "arena_fit": "standup_storytelling",
            "arena_label": ARENA_LABELS["standup_storytelling"],
            "role_fit": "storyteller_comic",
            "primary_engine": "emotional_transport_elevation",
            "persona_id": "hostile_journalist",
            "status": "provisional",
            "signature_metrics": {
                "source_transcripts": arena_by_id["standup_storytelling"]["transcript_count"],
                "median_turn_words": role_by_id["storyteller_comic"]["median_turn_words"],
                "dominant_move_family": _dominant_move("standup_storytelling", "story_scene_entry"),
                "key_metric_label": "Compression Spikes (per 10k words)",
                "key_metric_value": arena_by_id["standup_storytelling"]["compression_spikes_per_10k"],
            },
            "core_mechanism": (
                "Drops listeners directly into a specific time, place, and sensory moment without "
                "throat-clearing, building prediction tension until a tight, high-contrast turn "
                "reveals the human stake."
            ),
            "observable_markers": [
                f"Grounded in {arena_by_id['standup_storytelling']['transcript_count']} storytelling & stand-up transcripts ({arena_by_id['standup_storytelling']['word_count']:,} words).",
                f"Strong first-person narrative perspective (we-ratio {arena_by_id['standup_storytelling']['pronoun_we_ratio']:.2f}) with frequent compression spikes ({arena_by_id['standup_storytelling']['compression_spikes_per_10k']}/10k words).",
                f"Conversational cadence ({arena_by_id['standup_storytelling']['median_wpm']} WPM median) with rhythmic pauses ({arena_by_id['standup_storytelling']['pauses_ge_600ms_per_1k']} pauses >=600ms/1k words).",
            ],
            "example_excerpts": _select_diverse_excerpts(excerpt_pools["scene_first_storyteller"], 2),
            "non_fit_boundary": (
                "Loses impatient boardrooms or hostile questioners if the scene runs past 20–30 "
                "seconds without connecting to the decision or question asked."
            ),
            "recommended_moves": [
                "Open at a concrete place and moment ('I was sitting in...') rather than summarizing the theme.",
                "Withhold the lesson until the listener has felt the 5-second turning point.",
                "Trim backstory ruthlessly so every detail serves the turn.",
            ],
        },
        {
            "id": "benign_violation_calibrator",
            "name": "The Benign-Violation Room Calibrator",
            "arena_fit": "standup_storytelling",
            "arena_label": ARENA_LABELS["standup_storytelling"],
            "role_fit": "storyteller_comic",
            "primary_engine": "humor_status_recovery",
            "persona_id": "hostile_journalist",
            "status": "provisional",
            "signature_metrics": {
                "source_transcripts": arena_by_id["standup_storytelling"]["transcript_count"],
                "median_turn_words": role_by_id["storyteller_comic"]["median_turn_words"],
                "dominant_move_family": _dominant_move("standup_storytelling", "humor_callback"),
                "key_metric_label": "Pauses >= 600ms (per 1k words)",
                "key_metric_value": arena_by_id["standup_storytelling"]["pauses_ge_600ms_per_1k"] or 0.0,
            },
            "core_mechanism": (
                "Releases room tension and lowers threat defenses by naming an unspoken shared "
                "violation playfully, letting a deliberate pause carry the laugh or recognition, "
                "and calling back earlier details to make the audience co-authors."
            ),
            "observable_markers": [
                f"Deliberate pause timing ({arena_by_id['standup_storytelling']['pauses_ge_600ms_per_1k']} pauses >=600ms/1k words) and short punchline landings (median {arena_by_id['standup_storytelling']['median_sentence_words']} words/sentence).",
                f"High conversational energy ({arena_by_id['standup_storytelling']['median_wpm']} WPM median) paired with shared-reality markers and callbacks.",
                "Punches at shared absurdities or self-status rather than punching down at listeners.",
            ],
            "example_excerpts": _select_diverse_excerpts(excerpt_pools["benign_violation_calibrator"], 2),
            "non_fit_boundary": (
                "Fails sharply in solemn crisis communications, regulatory accountability hearings, "
                "or when used to deflect responsibility for harm."
            ),
            "recommended_moves": [
                "Name the unspoken tension in the room as a shared observation before pivoting to substance.",
                "Hold a clean 0.6s–1.2s pause after the turn so the room registers the beat.",
                "Callback an earlier concrete image in your close to reward attentive listeners.",
            ],
        },
    ]

    # Verify every archetype has verbatim excerpts and valid persona_id
    valid_personas = {"congress_chair", "scotus_counsel", "oxford_debate", "board_cfo", "hostile_journalist"}
    for arch in archetypes:
        assert arch["persona_id"] in valid_personas, f"Invalid persona_id on {arch['id']}"
        assert arch["status"] == "provisional", f"Non-provisional archetype {arch['id']}"
        assert len(arch["example_excerpts"]) >= 1, f"Missing verbatim excerpts for {arch['id']}"

    promo = json.loads(PROMOTION_STATUS_PATH.read_text(encoding="utf-8")) if PROMOTION_STATUS_PATH.is_file() else {}
    promoted_jobs = int(promo.get("summary", {}).get("promoted_jobs", 0))
    total_jobs = int(promo.get("summary", {}).get("total_jobs", 18))

    total_transcripts = primary_transcripts + youtube_transcripts
    assert total_transcripts >= 585, f"Expected >=585 total transcripts, got {total_transcripts}"
    assert primary_transcripts >= 105, f"Expected >=105 primary transcripts, got {primary_transcripts}"
    assert youtube_transcripts == 480, f"Expected 480 YouTube transcripts, got {youtube_transcripts}"
    assert len(arena_signatures) == 6
    assert len(role_signatures) == 9
    assert len(archetypes) == 8

    return {
        "schema_version": "1.0",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "epistemic_status": "provisional",
        "promoted_jobs": promoted_jobs,
        "total_jobs": total_jobs,
        "claim_boundary": (
            f"Provisional descriptive behavioral signatures across {total_transcripts} transcripts "
            f"({primary_transcripts} primary-source + {youtube_transcripts} YouTube; "
            f"{promoted_jobs}/{total_jobs} communication jobs promoted; no causal effectiveness claims "
            "until real human reviewer, learner pilot, and blinded listener gates close)."
        ),
        "totals": {
            "total_transcripts": total_transcripts,
            "primary_transcripts": primary_transcripts,
            "youtube_transcripts": youtube_transcripts,
            "total_words": total_words,
            "arenas_count": len(arena_signatures),
            "roles_count": len(role_signatures),
            "archetypes_count": len(archetypes),
        },
        "arena_signatures": arena_signatures,
        "role_signatures": role_signatures,
        "archetypes": archetypes,
    }


def render_markdown(payload: dict[str, Any]) -> str:
    t = payload["totals"]
    lines: list[str] = [
        "# Quantitative Arena & Role Behavioral Signatures + 8 Master Speaker Archetypes",
        "",
        f"> **Epistemic Status: `provisional` ({payload['promoted_jobs']}/{payload['total_jobs']} communication jobs promoted).**  ",
        f"> {payload['claim_boundary']}",
        "",
        "Grounded in the move-first practice catalog at "
        "[analysis/transcript-backed-concrete-speaking-approaches.md](transcript-backed-concrete-speaking-approaches.md) "
        "and aligned with `analysis/master-speaking-architecture.json`, `analysis/adversarial-turn-analysis.json`, "
        "and `analysis/deep-cross-corpus-synthesis.json`. Generated deterministically by "
        "`scripts/build_speaker_archetypes.py`.",
        "",
        "## Corpus Coverage",
        "",
        f"- **Total transcripts analyzed:** **{t['total_transcripts']}** "
        f"(**{t['primary_transcripts']}** primary-source portal transcripts + **{t['youtube_transcripts']}** YouTube transcripts)",
        f"- **Total words analyzed:** **{t['total_words']:,}**",
        f"- **Canonical arenas:** **{t['arenas_count']}** | **Speaker roles:** **{t['roles_count']}** | **Master archetypes:** **{t['archetypes_count']}**",
        "- **Timestamp integrity rule:** `median_wpm` and `pauses_ge_600ms_per_1k` are reported as `null` (rendered as `—`) whenever audio timestamps are absent (GovInfo Congressional hearings, CPD Presidential/VP debates, and Miller Center speeches).",
        "",
        "## 1. Quantitative Arena Behavioral Signatures (6 Canonical Arenas)",
        "",
        "| Arena | Sources | Transcripts | Words | Med Turn (w) | Med Sent (w) | Med WPM | Pauses >=600ms /1k | Comp Spikes /10k | Questions /1k | Anchors /1k | Frame Pivots /1k | Cutoffs /1k | We-Ratio |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]

    for a in payload["arena_signatures"]:
        wpm_s = f"{a['median_wpm']:.1f}" if a["median_wpm"] is not None else "—"
        pause_s = f"{a['pauses_ge_600ms_per_1k']:.2f}" if a["pauses_ge_600ms_per_1k"] is not None else "—"
        lines.append(
            f"| **{a['label']}** | {', '.join(a['source_types'])} | {a['transcript_count']} | {a['word_count']:,} | "
            f"{a['median_turn_words']:.1f} | {a['median_sentence_words']:.1f} | {wpm_s} | {pause_s} | "
            f"{a['compression_spikes_per_10k']:.2f} | {a['question_rate_per_1k']:.2f} | "
            f"{a['anchor_rate_per_1k']:.2f} | {a['frame_pivot_rate_per_1k']:.2f} | "
            f"{a['interruption_rate_per_1k']:.2f} | {a['pronoun_we_ratio']:.2f} |"
        )

    lines.extend(
        [
            "",
            "## 2. Quantitative Role Behavioral Signatures (9 Speaker Roles)",
            "",
            "| Role | Arena | Turns | Words | Med Turn (w) | Questions /1k | Hypotheticals /1k | Binary Locks /1k | Premise Sep /1k | Hedges /1k | Anchors /1k |",
            "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
        ]
    )

    for r in payload["role_signatures"]:
        lines.append(
            f"| **{r['label']}** | {ARENA_LABELS.get(r['arena_id'], r['arena_id'])} | {r['turn_count']:,} | "
            f"{r['word_count']:,} | {r['median_turn_words']:.1f} | {r['question_rate_per_1k']:.2f} | "
            f"{r['hypothetical_rate_per_1k']:.2f} | {r['binary_lock_rate_per_1k']:.2f} | "
            f"{r['premise_separation_rate_per_1k']:.2f} | {r['hedge_rate_per_1k']:.2f} | {r['anchor_rate_per_1k']:.2f} |"
        )

    lines.extend(["", "## 3. Eight Master Speaker Archetypes (Provisional)", ""])

    for idx, arch in enumerate(payload["archetypes"], start=1):
        sm = arch["signature_metrics"]
        lines.extend(
            [
                f"### {idx}. {arch['name']} (`{arch['id']}`)",
                "",
                f"- **Status:** `{arch['status']}` | **Arena Fit:** {arch['arena_label']} | **Role Fit:** `{arch['role_fit']}` | **Primary Engine:** `{arch['primary_engine']}` | **Sparring Persona:** `{arch['persona_id']}`",
                f"- **Signature Metric:** {sm['key_metric_label']}: **{sm['key_metric_value']}** (across {sm['source_transcripts']} arena transcripts; median {sm['median_turn_words']}w/turn; dominant move family: `{sm['dominant_move_family']}`)",
                f"- **Core Mechanism:** {arch['core_mechanism']}",
                "- **Observable Behavioral Markers:**",
            ]
        )
        for m in arch["observable_markers"]:
            lines.append(f"  - {m}")
        lines.append("- **Verbatim Transcript Excerpts (Mined Directly From Local Corpus):**")
        for ex in arch["example_excerpts"]:
            lines.append(f"  - *{ex['speaker']}* (`{ex['source_id']}`, {ARENA_LABELS.get(ex['arena'], ex['arena'])}): \"{ex['quote']}\"")
        lines.append(f"- **Non-Fit Boundary:** {arch['non_fit_boundary']}")
        lines.append("- **Recommended Practice Moves:**")
        for mv in arch["recommended_moves"]:
            lines.append(f"  - {mv}")
        lines.append("")

    lines.extend(
        [
            "## Verification & Provenance",
            "",
            "- Machine-readable artifact: `analysis/speaker-archetypes.json`",
            "- Generator script: `scripts/build_speaker_archetypes.py`",
            "- Studio bundle integration: `scripts/build_speaking_studio_bundle.py` (schema `1.9`)",
            "- Move-first practice foundation: [analysis/transcript-backed-concrete-speaking-approaches.md](transcript-backed-concrete-speaking-approaches.md)",
            "",
        ]
    )
    return "\n".join(lines)


def main() -> int:
    payload = analyze_corpus()
    OUT_JSON.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    OUT_MD.write_text(render_markdown(payload), encoding="utf-8")
    t = payload["totals"]
    print(
        f"Built Speaker Archetypes & Signatures: {t['total_transcripts']} transcripts "
        f"({t['primary_transcripts']} primary + {t['youtube_transcripts']} YouTube, {t['total_words']:,} words), "
        f"{t['arenas_count']} arenas, {t['roles_count']} roles, {t['archetypes_count']} provisional archetypes "
        f"({payload['promoted_jobs']}/{payload['total_jobs']} promoted) -> "
        f"{OUT_JSON.relative_to(ROOT)} & {OUT_MD.relative_to(ROOT)}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
