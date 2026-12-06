#!/usr/bin/env python3
"""Speaker-Turn Adversarial Graph & Frame-Control Analyzer.

Analyzes real speaker-diarized primary-source transcripts under raw-material/portals/
(Oyez Supreme Court oral arguments, GovInfo U.S. Senate hearings, Miller Center speeches)
to measure:
- Turn-taking velocity & cutoff/interruption frequency
- Hypothetical stress-tests vs. binary/record-lock questions
- Immediate responder behavior: Direct Answer vs. Two-Track/Premise Refusal vs. Long Pivot
- Frame-Adoption & Frame-Resistance via content-token lexical overlap & 3-way stance classification
- Interruption-Recovery (cutoff -> different speaker -> original speaker substantive completed return)
- Top verbatim multi-turn adversarial turning points (Speaker A -> Speaker B -> Speaker A)

Outputs:
- analysis/adversarial-turn-analysis.json
- analysis/adversarial-turn-analysis.md

Epistemic status: provisional — primary-source structural & turn-taking analysis;
not causal proof of persuasion effectiveness.
"""

from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from pathlib import Path
from statistics import median
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
PORTALS_ROOT = ROOT / "raw-material" / "portals"
OUT_JSON = ROOT / "analysis" / "adversarial-turn-analysis.json"
OUT_MD = ROOT / "analysis" / "adversarial-turn-analysis.md"

HYPO_RE = re.compile(
    r"\b(?:suppose|what\s+if|imagine|assume|hypothetical|let's\s+say)\b", re.I
)
BINARY_LOCK_RE = re.compile(
    r"\b(?:yes\s+or\s+no|correct\?|right\?|isn't\s+it|aren't\s+you|did\s+you|do\s+you\s+agree|would\s+you\s+agree|can\s+a\s+state)\b",
    re.I,
)
DIRECT_START_RE = re.compile(
    r"^(?:well,?\s+)?(?:yes|no|correct|right|absolutely|certainly|that's\s+right|that's\s+correct|we\s+did|we\s+do|we\s+have|it\s+does|it\s+is)\b",
    re.I,
)
PREMISE_SEPARATION_RE = re.compile(
    r"\b(?:two\s+(?:things|separate|different|distinct)|distinction|respectfully|not\s+quite|that's\s+not|i\s+wouldn't\s+say|let\s+me\s+(?:clarify|separate)|on\s+the\s+one\s+hand|i\s+disagree\s+with\s+the\s+premise)\b",
    re.I,
)
CUTOFF_RE = re.compile(r"(?:--|—)\s*$")

REFRAME_RE = re.compile(
    r"\b(?:not\s+a\s+question\s+of|rather\s+than|instead\s+of|distinction|"
    r"two\s+(?:things|separate|different|distinct)|"
    r"i\s+wouldn't\s+(?:call|characterize|say|agree)|"
    r"disagree\s+with\s+the\s+premise|"
    r"that's\s+not\s+(?:the\s+right|what|how)|"
    r"the\s+real\s+(?:question|issue)|actually)\b",
    re.I,
)
ADOPT_CUE_RE = re.compile(
    r"\b(?:yes|right|correct|that's\s+right|that's\s+correct|i\s+agree|we\s+agree|"
    r"exactly|precisely|fair\s+enough|you're\s+right)\b",
    re.I,
)
RECLAIM_RE = re.compile(
    r"\b(?:reclaim(?:ing)?\s+my\s+time|let\s+me\s+finish|if\s+i\s+(?:may|could)\s+finish|"
    r"as\s+i\s+was\s+saying|going\s+back\s+to|to\s+answer\s+your\s+question|"
    r"hold\s+on|one\s+second)\b",
    re.I,
)
CONCESSION_PIVOT_RE = re.compile(
    r"\b(?:but|however|except|yet|though|although|still|nonetheless)\b",
    re.I,
)
WORD_TOKEN_RE = re.compile(r"[a-z]{4,}")

STOPWORDS: frozenset[str] = frozenset(
    {
        # Standard English function words (len >= 4)
        "about", "above", "after", "again", "against", "almost", "along", "already",
        "also", "although", "always", "among", "another", "anything", "around",
        "because", "been", "before", "being", "below", "between", "both", "cannot",
        "could", "couldn", "didn", "does", "doesn", "doing", "done", "down", "during",
        "each", "either", "else", "enough", "even", "ever", "every", "everything",
        "from", "further", "gave", "give", "given", "going", "good", "great", "hadn",
        "hasn", "have", "haven", "having", "here", "hers", "herself", "himself",
        "into", "isn", "itself", "just", "keep", "know", "known", "last", "less",
        "like", "likely", "little", "look", "made", "make", "making", "many", "mean",
        "might", "more", "most", "much", "must", "myself", "need", "neither", "never",
        "next", "none", "nothing", "once", "only", "onto", "other", "others", "ought",
        "ours", "ourselves", "over", "part", "perhaps", "quite", "rather", "really",
        "right", "said", "same", "says", "seem", "seems", "several", "shall", "should",
        "shouldn", "since", "some", "somebody", "someone", "something", "sometimes",
        "still", "such", "sure", "take", "taken", "tell", "than", "that", "their",
        "theirs", "them", "themselves", "then", "there", "therefore", "these", "they",
        "thing", "things", "think", "this", "those", "though", "through", "thus",
        "time", "today", "told", "took", "toward", "towards", "under", "until",
        "upon", "used", "using", "very", "want", "wasn", "well", "were", "weren",
        "what", "whatever", "when", "whenever", "where", "whereas", "wherever",
        "whether", "which", "while", "whichever", "whom", "whose", "will", "with",
        "within", "without", "won", "would", "wouldn", "yeah", "your", "yours",
        "yourself", "yourselves",
        # Procedural courtroom / congressional honorifics & filler
        "justice", "justices", "honor", "senator", "senators", "chairman", "chairwoman",
        "chair", "court", "question", "questions", "counsel", "chief", "judge",
        "thank", "thanks", "please", "madam", "gentleman", "gentlewoman", "committee",
        "subcommittee", "ranking", "member", "members", "witness", "witnesses",
        "congressman", "congresswoman", "representative", "president", "general",
        "solicitor", "attorney", "secretary", "director", "professor", "doctor",
    }
)


def content_tokens(text: str) -> set[str]:
    """Extract lowercase domain content tokens (len >= 4) excluding stopwords & honorifics."""
    return {tok for tok in WORD_TOKEN_RE.findall(text.lower()) if tok not in STOPWORDS}


def classify_frame_pair(q_text: str, r_text: str) -> tuple[float | None, str]:
    """Compute lexical frame overlap and 3-way mutually exclusive stance for a Q->R pair.

    Returns (None, "unclassified") if either turn has < 3 domain content tokens.
    """
    q_toks = content_tokens(q_text)
    r_toks = content_tokens(r_text)
    if len(q_toks) < 3 or len(r_toks) < 3:
        return None, "unclassified"

    overlap = len(q_toks & r_toks) / len(q_toks)
    has_reframe = bool(REFRAME_RE.search(r_text))
    first_12 = " ".join(r_text.split()[:12])
    has_adopt = bool(ADOPT_CUE_RE.search(first_12))

    if (overlap >= 0.25 and not has_reframe) or (has_adopt and overlap >= 0.15 and not has_reframe):
        stance = "frame_adopted"
    elif has_reframe or overlap < 0.10:
        stance = "frame_resisted"
    else:
        stance = "frame_partial_negotiation"

    return round(overlap, 4), stance


def _safe_rate(num: int, den: int) -> float | None:
    return round(num / den, 4) if den > 0 else None


def analyze_portal_item(
    portal: str, arena: str, meta: dict[str, Any], turns: list[dict[str, Any]]
) -> dict[str, Any]:
    word_counts = [len(t["text"].split()) for t in turns if t.get("text")]
    interruptions = sum(1 for t in turns if CUTOFF_RE.search(t["text"]))
    rapid_exchanges = 0
    hypothetical_turns = 0
    binary_lock_turns = 0
    direct_answers = 0
    premise_separations = 0
    long_pivots = 0

    # Frame-Adoption & Frame-Resistance accumulators
    qa_pairs_evaluated = 0
    frame_adopted_turns = 0
    frame_resisted_turns = 0
    frame_partial_turns = 0
    frame_overlap_sum = 0.0

    # Interruption-Recovery accumulators
    interruption_events = 0
    interruption_recoveries = 0
    explicit_floor_reclaims = 0
    recovered_turn_indices: set[int] = set()
    recovery_candidates: list[dict[str, Any]] = []

    # Pre-pass: Interruption-Recovery events (A cut off -> B interrupts -> A returns at i+2 or i+3)
    for i, t in enumerate(turns):
        txt = t["text"]
        if not CUTOFF_RE.search(txt):
            continue
        if i + 1 >= len(turns) or turns[i + 1]["speaker"] == t["speaker"]:
            continue

        interruption_events += 1
        speaker_a = t["speaker"]
        return_idx: int | None = None
        for k in (i + 2, i + 3):
            if k < len(turns) and turns[k]["speaker"] == speaker_a:
                return_idx = k
                break

        if return_idx is None:
            continue

        ret_turn = turns[return_idx]
        ret_txt = ret_turn["text"]
        ret_wc = len(ret_txt.split())
        has_reclaim = bool(RECLAIM_RE.search(ret_txt))
        if has_reclaim:
            explicit_floor_reclaims += 1

        completed_substantive = ret_wc >= 10 and not CUTOFF_RE.search(ret_txt)
        if not completed_substantive:
            continue

        t_i = content_tokens(txt)
        t_k = content_tokens(ret_txt)
        denom = min(len(t_i), len(t_k))
        lex_continuity = (len(t_i & t_k) / denom) if denom > 0 else 0.0
        if lex_continuity >= 0.15 or has_reclaim or ret_wc >= 20:
            interruption_recoveries += 1
            recovered_turn_indices.add(i)
            recovered_turn_indices.add(i + 1)
            recovered_turn_indices.add(return_idx)

            # Capture crisp interruption-recovery exchange for subtheme pool
            b_turn = turns[i + 1]
            wc_a = len(txt.split())
            wc_b = len(b_turn["text"].split())
            if 6 <= wc_a <= 90 and 4 <= wc_b <= 85 and 10 <= ret_wc <= 110:
                ov, st = classify_frame_pair(b_turn["text"], ret_txt)
                rec_score = 12.0 + (3.0 if has_reclaim else 0.0) + (2.0 if lex_continuity >= 0.25 else 0.0)
                if "?" in b_turn["text"]:
                    rec_score += 1.5
                recovery_candidates.append(
                    {
                        "score": round(rec_score, 2),
                        "portal": portal,
                        "arena": arena,
                        "source_id": meta["id"],
                        "title": meta["title"],
                        "source_url": meta["source_url"],
                        "turn_index": i,
                        "question_type": "interruption_floor_reclaim",
                        "response_class": "floor_reclaim_recovery" if has_reclaim else "substantive_interruption_recovery",
                        "frame_lexical_overlap": ov,
                        "frame_stance": st,
                        "interruption_recovery": True,
                        "turns": [
                            {
                                "speaker": t["speaker"],
                                "start_seconds": t.get("start_seconds"),
                                "text": txt[:320],
                            },
                            {
                                "speaker": b_turn["speaker"],
                                "start_seconds": b_turn.get("start_seconds"),
                                "text": b_turn["text"][:320],
                            },
                            {
                                "speaker": ret_turn["speaker"],
                                "start_seconds": ret_turn.get("start_seconds"),
                                "text": ret_txt[:320],
                            },
                        ],
                    }
                )

    candidate_exchanges: list[dict[str, Any]] = []
    pool_candidates: list[dict[str, Any]] = list(recovery_candidates)

    for i, t in enumerate(turns):
        txt = t["text"]
        wc = len(txt.split())
        if i > 0 and turns[i - 1]["speaker"] != t["speaker"] and wc <= 25 and len(turns[i - 1]["text"].split()) <= 25:
            rapid_exchanges += 1

        is_question = "?" in txt
        is_hypo = bool(is_question and HYPO_RE.search(txt))
        is_binary = bool(is_question and BINARY_LOCK_RE.search(txt))
        if is_hypo:
            hypothetical_turns += 1
        if is_binary:
            binary_lock_turns += 1

        has_cross_speaker_response = is_question and i + 1 < len(turns) and turns[i + 1]["speaker"] != t["speaker"]
        pair_overlap: float | None = None
        pair_stance = "unclassified"
        if has_cross_speaker_response:
            nxt = turns[i + 1]
            nxt_txt = nxt["text"]
            pair_overlap, pair_stance = classify_frame_pair(txt, nxt_txt)
            if pair_overlap is not None:
                qa_pairs_evaluated += 1
                frame_overlap_sum += pair_overlap
                if pair_stance == "frame_adopted":
                    frame_adopted_turns += 1
                elif pair_stance == "frame_resisted":
                    frame_resisted_turns += 1
                else:
                    frame_partial_turns += 1

            nxt_wc = len(nxt_txt.split())
            first_14 = " ".join(nxt_txt.split()[:14])
            first_12 = " ".join(nxt_txt.split()[:12])

            response_class = "balanced_explanation"
            if PREMISE_SEPARATION_RE.search(nxt_txt):
                response_class = "premise_separation_or_pushback"
            elif DIRECT_START_RE.search(first_14):
                response_class = "direct_closed_answer"
            elif nxt_wc > 110:
                response_class = "long_pivot_or_filibuster"

            if is_hypo or is_binary:
                if response_class == "premise_separation_or_pushback":
                    premise_separations += 1
                elif response_class == "direct_closed_answer":
                    direct_answers += 1
                elif response_class == "long_pivot_or_filibuster":
                    long_pivots += 1

            is_interruption_rec = (
                (i in recovered_turn_indices)
                or ((i + 1) in recovered_turn_indices)
                or bool(RECLAIM_RE.search(nxt_txt))
            )
            has_followup = (
                i + 2 < len(turns)
                and turns[i + 2]["speaker"] == t["speaker"]
                and 4 <= len(turns[i + 2]["text"].split()) <= 55
            )
            has_concession_pivot = bool(ADOPT_CUE_RE.search(first_12) and CONCESSION_PIVOT_RE.search(nxt_txt))
            has_reframe = bool(REFRAME_RE.search(nxt_txt))

            # Build exchange turns helper
            def _make_exchange(q_type: str, score_val: float) -> dict[str, Any]:
                ex_turns = [
                    {
                        "speaker": t["speaker"],
                        "start_seconds": t.get("start_seconds"),
                        "text": txt[:320],
                    },
                    {
                        "speaker": nxt["speaker"],
                        "start_seconds": nxt.get("start_seconds"),
                        "text": nxt_txt[:320],
                    },
                ]
                if has_followup:
                    fu = turns[i + 2]
                    ex_turns.append(
                        {
                            "speaker": fu["speaker"],
                            "start_seconds": fu.get("start_seconds"),
                            "text": fu["text"][:260],
                        }
                    )
                return {
                    "score": round(score_val, 2),
                    "portal": portal,
                    "arena": arena,
                    "source_id": meta["id"],
                    "title": meta["title"],
                    "source_url": meta["source_url"],
                    "turn_index": i,
                    "question_type": q_type,
                    "response_class": response_class,
                    "frame_lexical_overlap": pair_overlap,
                    "frame_stance": pair_stance,
                    "interruption_recovery": is_interruption_rec,
                    "turns": ex_turns,
                }

            # Score crisp, readable 2-to-3-turn adversarial exchanges for verbatim showcase
            if (is_hypo or is_binary) and 12 <= wc <= 75 and 10 <= nxt_wc <= 85:
                score = 10.0
                if is_hypo:
                    score += 2.5
                if is_binary:
                    score += 2.0
                if response_class in ("premise_separation_or_pushback", "direct_closed_answer"):
                    score += 3.0
                if CUTOFF_RE.search(txt) or CUTOFF_RE.search(nxt_txt):
                    score += 1.5
                if is_interruption_rec:
                    score += 1.5
                if pair_stance == "frame_resisted":
                    score += 1.0
                if has_followup:
                    score += 2.0
                ex_obj = _make_exchange(
                    "hypothetical_stress_test" if is_hypo else "binary_record_lock",
                    score,
                )
                candidate_exchanges.append(ex_obj)
                pool_candidates.append(ex_obj)
            elif (
                10 <= wc <= 95
                and 10 <= nxt_wc <= 160
                and (
                    is_hypo
                    or is_binary
                    or response_class in ("premise_separation_or_pushback", "long_pivot_or_filibuster")
                    or has_concession_pivot
                    or has_reframe
                    or (has_followup and "?" in turns[i + 2]["text"])
                )
            ):
                # Broader high-signal discourse pool for Engine 2 & Engine 3 subtheme matching
                q_type = (
                    "hypothetical_stress_test"
                    if is_hypo
                    else ("binary_record_lock" if is_binary else "adversarial_probe")
                )
                p_score = 9.0
                if is_hypo:
                    p_score += 2.0
                if is_binary:
                    p_score += 2.0
                if response_class == "premise_separation_or_pushback":
                    p_score += 3.0
                if has_concession_pivot:
                    p_score += 2.5
                if has_reframe:
                    p_score += 2.0
                if has_followup and "?" in turns[i + 2]["text"]:
                    p_score += 2.0
                if is_interruption_rec:
                    p_score += 2.0
                pool_candidates.append(_make_exchange(q_type, p_score))

    candidate_exchanges.sort(key=lambda x: (-x["score"], x["turn_index"]))
    pool_candidates.sort(key=lambda x: (-x["score"], x["turn_index"]))

    return {
        "id": meta["id"],
        "portal": portal,
        "arena": arena,
        "title": meta["title"],
        "source_url": meta["source_url"],
        "turns": len(turns),
        "words": sum(word_counts),
        "unique_speakers": meta.get("unique_speakers", 0),
        "median_turn_words": round(median(word_counts), 1) if word_counts else 0.0,
        "interruption_cutoffs": interruptions,
        "rapid_exchanges": rapid_exchanges,
        "hypothetical_stress_tests": hypothetical_turns,
        "binary_record_locks": binary_lock_turns,
        "direct_closed_answers": direct_answers,
        "premise_separations": premise_separations,
        "long_pivots": long_pivots,
        "qa_pairs_evaluated": qa_pairs_evaluated,
        "frame_adopted_turns": frame_adopted_turns,
        "frame_resisted_turns": frame_resisted_turns,
        "frame_partial_turns": frame_partial_turns,
        "frame_adoption_rate": _safe_rate(frame_adopted_turns, qa_pairs_evaluated),
        "frame_resistance_rate": _safe_rate(frame_resisted_turns, qa_pairs_evaluated),
        "mean_frame_lexical_overlap": round(frame_overlap_sum / qa_pairs_evaluated, 4) if qa_pairs_evaluated > 0 else None,
        "interruption_events": interruption_events,
        "interruption_recoveries": interruption_recoveries,
        "explicit_floor_reclaims": explicit_floor_reclaims,
        "interruption_recovery_rate": _safe_rate(interruption_recoveries, interruption_events),
        "_frame_overlap_sum": frame_overlap_sum,
        "top_exchanges": candidate_exchanges[:5],
        "_pool_exchanges": pool_candidates[:20],
    }


def _select_diverse(
    exchanges: list[dict[str, Any]],
    arena: str,
    limit: int,
    max_per_source: int = 2,
) -> list[dict[str, Any]]:
    filtered = [e for e in exchanges if e["arena"] == arena]
    filtered.sort(key=lambda e: (-e["score"], e["source_id"], e.get("turn_index", 0)))
    selected: list[dict[str, Any]] = []
    source_counts: dict[str, int] = {}
    seen_keys: set[tuple[str, int]] = set()
    for ex in filtered:
        sid = ex["source_id"]
        key = (sid, ex.get("turn_index", -1))
        if key in seen_keys:
            continue
        if source_counts.get(sid, 0) >= max_per_source:
            continue
        seen_keys.add(key)
        source_counts[sid] = source_counts.get(sid, 0) + 1
        selected.append({k: v for k, v in ex.items() if k != "score"})
        if len(selected) >= limit:
            break
    return selected


def _aggregate_metrics(reports: list[dict[str, Any]]) -> dict[str, Any]:
    qa_total = sum(r["qa_pairs_evaluated"] for r in reports)
    adopted_total = sum(r["frame_adopted_turns"] for r in reports)
    resisted_total = sum(r["frame_resisted_turns"] for r in reports)
    partial_total = sum(r["frame_partial_turns"] for r in reports)
    overlap_sum = sum(r["_frame_overlap_sum"] for r in reports)
    int_events = sum(r["interruption_events"] for r in reports)
    int_recs = sum(r["interruption_recoveries"] for r in reports)
    reclaims = sum(r["explicit_floor_reclaims"] for r in reports)
    return {
        "primary_transcripts": len(reports),
        "total_turns": sum(r["turns"] for r in reports),
        "total_words": sum(r["words"] for r in reports),
        "interruption_cutoffs": sum(r["interruption_cutoffs"] for r in reports),
        "rapid_exchanges": sum(r["rapid_exchanges"] for r in reports),
        "hypothetical_stress_tests": sum(r["hypothetical_stress_tests"] for r in reports),
        "binary_record_locks": sum(r["binary_record_locks"] for r in reports),
        "direct_closed_answers": sum(r["direct_closed_answers"] for r in reports),
        "premise_separations": sum(r["premise_separations"] for r in reports),
        "long_pivots": sum(r["long_pivots"] for r in reports),
        "qa_pairs_evaluated": qa_total,
        "frame_adopted_turns": adopted_total,
        "frame_resisted_turns": resisted_total,
        "frame_partial_turns": partial_total,
        "frame_adoption_rate": _safe_rate(adopted_total, qa_total),
        "frame_resistance_rate": _safe_rate(resisted_total, qa_total),
        "mean_frame_lexical_overlap": round(overlap_sum / qa_total, 4) if qa_total > 0 else None,
        "interruption_events": int_events,
        "interruption_recoveries": int_recs,
        "explicit_floor_reclaims": reclaims,
        "interruption_recovery_rate": _safe_rate(int_recs, int_events),
    }


def run_analysis() -> dict[str, Any]:
    item_reports: list[dict[str, Any]] = []
    all_featured_candidates: list[dict[str, Any]] = []
    all_pool_candidates: list[dict[str, Any]] = []

    for portal_dir in sorted(PORTALS_ROOT.iterdir()):
        if not portal_dir.is_dir():
            continue
        manifest_path = portal_dir / "portal-manifest.json"
        if not manifest_path.is_file():
            continue
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        portal = manifest["portal"]
        arena = manifest["arena"]
        for meta in manifest.get("items", []):
            turns_path = portal_dir / meta["turns_file"]
            if not turns_path.is_file():
                continue
            turns = json.loads(turns_path.read_text(encoding="utf-8"))
            rep = analyze_portal_item(portal, arena, meta, turns)
            item_reports.append(rep)
            all_featured_candidates.extend(rep["top_exchanges"])
            all_pool_candidates.extend(rep["_pool_exchanges"])

    totals = _aggregate_metrics(item_reports)

    # Arena-level breakdown
    arena_summary: dict[str, dict[str, Any]] = {}
    for arena_id in ("courtroom_cross_exam", "congressional_hearing", "formal_debate", "motivational_keynote"):
        arena_items = [r for r in item_reports if r["arena"] == arena_id]
        if arena_items:
            arena_summary[arena_id] = _aggregate_metrics(arena_items)

    # Globally ranked, diversity-capped (max 2 per source_id) featured exchanges
    scotus_ex = _select_diverse(all_featured_candidates, "courtroom_cross_exam", limit=12, max_per_source=2)
    congress_ex = _select_diverse(all_featured_candidates, "congressional_hearing", limit=8, max_per_source=2)
    debate_ex = _select_diverse(all_featured_candidates, "formal_debate", limit=8, max_per_source=2)
    featured_exchanges = scotus_ex + congress_ex + debate_ex

    # Rich subtheme exchange pool across SCOTUS, Congressional & Formal Debate transcripts
    pool_scotus = _select_diverse(all_pool_candidates, "courtroom_cross_exam", limit=60, max_per_source=6)
    pool_congress = _select_diverse(all_pool_candidates, "congressional_hearing", limit=60, max_per_source=8)
    pool_debate = _select_diverse(all_pool_candidates, "formal_debate", limit=40, max_per_source=6)
    subtheme_exchange_pool = pool_scotus + pool_congress + pool_debate

    internal_keys = {"top_exchanges", "_pool_exchanges", "_frame_overlap_sum"}
    transcript_metrics = [{k: v for k, v in r.items() if k not in internal_keys} for r in item_reports]

    return {
        "schema_version": "1.1",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "epistemic_status": "provisional",
        "epistemic_note": (
            "Speaker-turn adversarial graph analysis across real primary-source Supreme Court "
            "oral arguments (Oyez API), U.S. Congressional hearings (GovInfo GPO), Presidential & "
            "Vice Presidential formal debates (Commission on Presidential Debates), and landmark "
            "historical speeches (Miller Center). Structural turn, Frame-Adoption, and "
            "Interruption-Recovery metrics are provisional and do not prove causal effectiveness."
        ),
        "totals": totals,
        "arena_summary": arena_summary,
        "transcript_metrics": transcript_metrics,
        "featured_exchanges": featured_exchanges,
        "subtheme_exchange_pool": subtheme_exchange_pool,
    }


def _fmt_pct(val: float | None) -> str:
    return f"{val * 100:.1f}%" if val is not None else "—"


def render_markdown(data: dict[str, Any]) -> str:
    t = data["totals"]
    lines = [
        "# Primary-Source Adversarial Turn & Frame-Control Analysis",
        "",
        "> **Epistemic Status: `provisional`.** Grounded in real speaker-diarized primary-source "
        "transcripts from Supreme Court oral arguments (Oyez), U.S. Congressional hearings (GovInfo), "
        "Presidential & Vice Presidential formal debates (Commission on Presidential Debates), and "
        "landmark historical speeches (Miller Center), cross-linked to the 27 moves in "
        "[transcript-backed-concrete-speaking-approaches.md](transcript-backed-concrete-speaking-approaches.md).",
        "",
        "## Primary-Source Quantitative Summary",
        "",
        f"- **Primary Transcripts Analyzed:** `{t['primary_transcripts']}` (`{t['total_turns']:,}` speaker turns, `{t['total_words']:,}` words)",
        f"- **Interruption / Cutoff Markers (`--`):** `{t['interruption_cutoffs']:,}`",
        f"- **Rapid-Fire Back-and-Forth Bursts (`<=25w` turns):** `{t['rapid_exchanges']:,}`",
        f"- **Hypothetical Stress-Tests:** `{t['hypothetical_stress_tests']:,}`",
        f"- **Binary / Record-Lock Questions:** `{t['binary_record_locks']:,}`",
        f"- **Immediate Responder Classification:** `{t['direct_closed_answers']}` direct closed answers | `{t['premise_separations']}` premise separations / pushbacks | `{t['long_pivots']}` long pivots (`>110w`)",
        f"- **Frame-Adoption & Resistance (`{t['qa_pairs_evaluated']:,}` cross-speaker Q→R pairs):** "
        f"`{t['frame_adopted_turns']:,}` adopted (`{_fmt_pct(t['frame_adoption_rate'])}`) | "
        f"`{t['frame_resisted_turns']:,}` resisted (`{_fmt_pct(t['frame_resistance_rate'])}`) | "
        f"`{t['frame_partial_turns']:,}` partial negotiation | "
        f"mean lexical overlap `{_fmt_pct(t['mean_frame_lexical_overlap'])}`",
        f"- **Interruption-Recovery (`{t['interruption_events']:,}` cross-speaker cutoff events):** "
        f"`{t['interruption_recoveries']:,}` substantive completed recoveries (`{_fmt_pct(t['interruption_recovery_rate'])}`) | "
        f"`{t['explicit_floor_reclaims']}` explicit floor reclaims",
        "",
        "## Arena-Level Discourse Summary",
        "",
        "| Arena | Transcripts | Turns | Q→R Pairs | Frame Adoption % | Frame Resistance % | Mean Overlap | Interruption Events | Recovery % |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for arena_id, a in data.get("arena_summary", {}).items():
        lines.append(
            f"| `{arena_id}` | {a['primary_transcripts']} | {a['total_turns']:,} | {a['qa_pairs_evaluated']:,} | "
            f"{_fmt_pct(a['frame_adoption_rate'])} | {_fmt_pct(a['frame_resistance_rate'])} | "
            f"{_fmt_pct(a['mean_frame_lexical_overlap'])} | {a['interruption_events']:,} | "
            f"{_fmt_pct(a['interruption_recovery_rate'])} |"
        )

    lines.extend(
        [
            "",
            "## Per-Transcript Adversarial Profile",
            "",
            "| Transcript | Arena | Turns | Words | Cutoffs | Hypotheticals | Binary Locks | Premise Sep. | Frame Adoption % | Frame Resistance % | Interruption Recovery % |",
            "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for r in data["transcript_metrics"]:
        lines.append(
            f"| {r['title'][:48]} | `{r['arena']}` | {r['turns']} | {r['words']:,} | "
            f"{r['interruption_cutoffs']} | {r['hypothetical_stress_tests']} | {r['binary_record_locks']} | "
            f"{r['premise_separations']} | {_fmt_pct(r['frame_adoption_rate'])} | "
            f"{_fmt_pct(r['frame_resistance_rate'])} | {_fmt_pct(r['interruption_recovery_rate'])} |"
        )

    scotus_featured = [e for e in data["featured_exchanges"] if e["arena"] == "courtroom_cross_exam"][:6]
    congress_featured = [e for e in data["featured_exchanges"] if e["arena"] == "congressional_hearing"][:6]
    debate_featured = [e for e in data["featured_exchanges"] if e["arena"] == "formal_debate"][:6]

    lines.extend(["", "## Featured Verbatim Multi-Turn Adversarial Exchanges — U.S. Supreme Court (Oyez)", ""])
    for idx, ex in enumerate(scotus_featured, start=1):
        ov_str = _fmt_pct(ex.get("frame_lexical_overlap"))
        rec_tag = " | interruption recovery" if ex.get("interruption_recovery") else ""
        lines.append(
            f"### S{idx}. {ex['title']} (`{ex['question_type']}` → `{ex['response_class']}` | "
            f"frame: `{ex.get('frame_stance', 'unclassified')}`, overlap: `{ov_str}`{rec_tag})"
        )
        for tr in ex["turns"]:
            ts = f" @ `{tr['start_seconds']}s`" if tr.get("start_seconds") is not None else ""
            lines.append(f"- **{tr['speaker']}{ts}:** \"{tr['text']}\"")
        lines.append("")

    lines.extend(["## Featured Verbatim Multi-Turn Adversarial Exchanges — U.S. Congressional Hearings (GovInfo)", ""])
    for idx, ex in enumerate(congress_featured, start=1):
        ov_str = _fmt_pct(ex.get("frame_lexical_overlap"))
        rec_tag = " | interruption recovery" if ex.get("interruption_recovery") else ""
        lines.append(
            f"### C{idx}. {ex['title']} (`{ex['question_type']}` → `{ex['response_class']}` | "
            f"frame: `{ex.get('frame_stance', 'unclassified')}`, overlap: `{ov_str}`{rec_tag})"
        )
        for tr in ex["turns"]:
            ts = f" @ `{tr['start_seconds']}s`" if tr.get("start_seconds") is not None else ""
            lines.append(f"- **{tr['speaker']}{ts}:** \"{tr['text']}\"")
        lines.append("")

    if debate_featured:
        lines.extend(["## Featured Verbatim Multi-Turn Adversarial Exchanges — Presidential & VP Debates (CPD)", ""])
        for idx, ex in enumerate(debate_featured, start=1):
            ov_str = _fmt_pct(ex.get("frame_lexical_overlap"))
            rec_tag = " | interruption recovery" if ex.get("interruption_recovery") else ""
            lines.append(
                f"### D{idx}. {ex['title']} (`{ex['question_type']}` → `{ex['response_class']}` | "
                f"frame: `{ex.get('frame_stance', 'unclassified')}`, overlap: `{ov_str}`{rec_tag})"
            )
            for tr in ex["turns"]:
                ts = f" @ `{tr['start_seconds']}s`" if tr.get("start_seconds") is not None else ""
                lines.append(f"- **{tr['speaker']}{ts}:** \"{tr['text']}\"")
            lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def main() -> None:
    payload = run_analysis()
    OUT_JSON.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    OUT_MD.write_text(render_markdown(payload), encoding="utf-8")
    t = payload["totals"]
    print(
        f"Analyzed {t['primary_transcripts']} primary transcripts ({t['total_turns']:,} turns, {t['total_words']:,} words): "
        f"{t['interruption_cutoffs']} cutoffs, {t['hypothetical_stress_tests']} hypotheticals, "
        f"{t['binary_record_locks']} binary locks, {t['premise_separations']} premise separations, "
        f"{t['qa_pairs_evaluated']} Q->R pairs ({_fmt_pct(t['frame_adoption_rate'])} adopted, {_fmt_pct(t['frame_resistance_rate'])} resisted), "
        f"{t['interruption_recoveries']}/{t['interruption_events']} interruption recoveries ({_fmt_pct(t['interruption_recovery_rate'])}), "
        f"{len(payload['featured_exchanges'])} featured exchanges, {len(payload['subtheme_exchange_pool'])} pool exchanges -> {OUT_JSON.relative_to(ROOT)}"
    )


if __name__ == "__main__":
    main()
