#!/usr/bin/env python3
"""Build 8 Primary-Source Masterclass Case Studies (100% verbatim-verified).

Extracts 8 full multi-turn beat-annotated case studies (7 beats each = 56 beats)
across all 4 primary-source portals under raw-material/portals/:
  - 2 SCOTUS oral arguments (oyez-scotus)
  - 2 U.S. Senate hearings (govinfo-congress, strictly `shrg`)
  - 2 Presidential Debates (cpd-debates)
  - 2 Landmark Speeches (millercenter-speeches)

Every beat quote is anchored sequentially via turns/<id>.json and sliced
byte-for-byte from clean/<id>.txt so raw_text[char_start:char_end] == quote
holds 100% deterministically. A fail-closed pre-write gate
(verify_masterclasses_on_disk) validates all invariants before writing:
  - analysis/masterclass-case-studies.json
  - analysis/masterclass-case-studies.md
"""

from __future__ import annotations

from datetime import datetime, timezone
import json
from pathlib import Path
import re
import sys
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
PORTALS_DIR = REPO_ROOT / "raw-material" / "portals"
PROMOTION_STATUS_PATH = REPO_ROOT / "analysis" / "promotion-status.json"
OUT_JSON_PATH = REPO_ROOT / "analysis" / "masterclass-case-studies.json"
OUT_MD_PATH = REPO_ROOT / "analysis" / "masterclass-case-studies.md"

MOVE_FAMILY_LABELS: dict[str, str] = {
    "opening_orientation": "Opening Orientation & Route",
    "contrast_reframe": "Contrast & Reframe",
    "concession_pivot": "Concession Before Pivot",
    "story_scene_entry": "Concrete Story Scene",
    "question_hook": "Direct Listener Question",
    "metaphor_analogy": "Metaphor & Analogy Anchor",
    "explicit_signpost": "Explicit Structural Signpost",
    "uncertainty_boundary": "Honest Boundary & Qualification",
    "value_elevation": "Value-Frame Elevation",
    "audience_call": "Audience Invitation & Next Step",
    "humor_callback": "Shared-Reality Humor & Callback",
    "compression_headline": "Headline Compression",
}

FORBIDDEN_ARTIFACT_RE = re.compile(
    r"(?:\u2026|\.\.\.|>>|\[(?:applause|music|laughter|inaudible|crosstalk|__)\]|♪|https?://)",
    re.I,
)

PORTAL_ARENA_META: dict[str, tuple[str, str]] = {
    "oyez-scotus": ("courtroom_cross_exam", "Courtroom Cross-Exam"),
    "govinfo-congress": ("congressional_hearing", "Congressional Hearing"),
    "cpd-debates": ("formal_debate", "Formal Debate"),
    "millercenter-speeches": ("motivational_keynote", "Landmark Keynote"),
}

CLAIM_BOUNDARY = (
    "Provisional multi-turn primary-source masterclasses (8 case studies across "
    "4 portals; 100% exact_literal disk-verified against raw-material/portals/; "
    "0/18 communication jobs promoted until independent human reviewer, learner "
    "pilot, and blinded listener outcome gates close)."
)


def _choice(cid: str, label: str, is_actual: bool, feedback: str) -> dict[str, Any]:
    return {
        "id": cid,
        "label": label,
        "is_actual": is_actual,
        "feedback": feedback,
    }


def _predict(prompt: str, choices: list[dict[str, Any]]) -> dict[str, Any]:
    actual_ids = [c["id"] for c in choices if c["is_actual"]]
    if len(actual_ids) != 1:
        raise ValueError(f"Expected exactly 1 actual choice in predict_next_move, got {actual_ids}")
    return {
        "prompt": prompt,
        "choices": choices,
        "actual_choice_id": actual_ids[0],
    }


MASTERCLASS_SPECS: list[dict[str, Any]] = [
    # ------------------------------------------------------------------
    # 1. SCOTUS: Trump v. Anderson (2024)
    # ------------------------------------------------------------------
    {
        "id": "mc-01-scotus-trump-v-anderson",
        "title": "Trump v. Anderson: Surviving the Extreme Hypothetical",
        "subtitle": "Chief Justice Roberts vs. Jonathan F. Mitchell (SCOTUS Oral Argument, Feb 8, 2024)",
        "portal": "oyez-scotus",
        "source_id": "scotus-2023-23-719",
        "primary_engine": "adversarial_interrogation",
        "playbook_ids": ["four-beat-cross-exam-ladder", "congressional-witness-two-track"],
        "archetype_ids": ["socratic_stress_tester", "composed_premise_separator"],
        "executive_takeaway": (
            "Answer an extreme edge-case hypothetical directly in word one, concede its unlikeliness "
            "without surrendering the governing rule, and anchor the boundary to a settled analogy."
        ),
        "non_fit_boundary": (
            "Do not use bright-line doctrinal refusal in collaborative product discovery or "
            "relationship repair where flexibility is more valuable than a rigid limiting principle."
        ),
        "beats": [
            {
                "turn_index": 4,
                "speaker_role": "scotus_justice",
                "move_family": "question_hook",
                "canonical_job": "question",
                "tactic_label": "Extreme Edge-Case Hypothetical",
                "predict_next_move": _predict(
                    "You are Chief Justice Roberts testing counsel's bright-line rule that states cannot enforce Section 3. How do you stress-test the rule's boundary immediately?",
                    [
                        _choice(
                            "a",
                            "Ask a broad, open-ended history question about the 1868 ratification debates.",
                            False,
                            "Open-ended history lets counsel deliver a prepared speech instead of defending the rule's sharpest edge.",
                        ),
                        _choice(
                            "b",
                            "Construct a worst-case 'admitted insurrectionist' hypothetical and force a binary authority answer.",
                            True,
                            "Actual move: removing factual ambiguity forces counsel to defend the pure legal principle.",
                        ),
                        _choice(
                            "c",
                            "State your own doctrinal conclusion first and ask counsel if they agree.",
                            False,
                            "Leading with your own conclusion turns a diagnostic test into an argument before counsel commits.",
                        ),
                    ],
                ),
                "breakdown_why_it_worked": (
                    "Roberts strips away every factual dispute by positing a candidate who openly admits "
                    "taking the oath and participating in an insurrection. That isolates the pure legal "
                    "rule and forces counsel to commit to a clear yes-or-no boundary."
                ),
                "two_track_note": (
                    "Questioner Track: isolate the pure principle (Track A) by removing factual noise (Track B). "
                    "Counsel must answer the narrow binary first before explaining the constitutional standard."
                ),
            },
            {
                "turn_index": 5,
                "speaker_role": "scotus_advocate",
                "slice_substring": (
                    "No, the secretary of state could not do that, consistent with Term Limits, "
                    "because even if the candidate is an admitted insurrectionist, Section 3 still "
                    "allows the candidate to run for office and even win election to office and then "
                    "see whether Congress lifts that disability after the election."
                ),
                "move_family": "contrast_reframe",
                "canonical_job": "answer_or_response",
                "tactic_label": "Direct Word-One Answer + Precedent Anchor",
                "predict_next_move": _predict(
                    "Roberts just hit you with the hardest possible hypothetical ('admitted insurrectionist'). As counsel, what is your highest-leverage opening beat?",
                    [
                        _choice(
                            "a",
                            "Answer 'No' in word one, cite Term Limits immediately, and explain why the Constitution defers disqualification until holding office.",
                            True,
                            "Actual move: biting the bullet in word one preserves credibility and keeps the bright-line rule intact.",
                        ),
                        _choice(
                            "b",
                            "Dismiss the hypothetical as absurd and refuse to engage with an unrealistic scenario.",
                            False,
                            "Ducking a Supreme Court hypothetical destroys authority and invites immediate interruption.",
                        ),
                        _choice(
                            "c",
                            "Concede that an admitted insurrectionist can be barred, then argue your client is different.",
                            False,
                            "Surrendering the limiting principle collapses the entire bright-line Term Limits framework.",
                        ),
                    ],
                ),
                "breakdown_why_it_worked": (
                    "Mitchell answers 'No' in the very first word, signaling total command of his rule's "
                    "consequences. He immediately grounds the counterintuitive outcome in precedent "
                    "(Term Limits) and the constitutional text's waiver mechanism."
                ),
                "two_track_note": (
                    "Two-Track Defense: Track A = crisp 'No' answering the hypothetical directly; "
                    "Track B = governing constitutional rule (Congressional waiver timeline under Section 3)."
                ),
            },
            {
                "turn_index": 6,
                "speaker_role": "scotus_justice",
                "move_family": "question_hook",
                "canonical_job": "question",
                "tactic_label": "Probability Pressure Lock",
                "predict_next_move": _predict(
                    "Counsel just stood firm on the Congressional waiver timeline. How does Roberts tighten the vise on the real-world plausibility of that waiver?",
                    [
                        _choice(
                            "a",
                            "Shift to an unrelated procedural issue about state standing.",
                            False,
                            "Changing subjects releases pressure right when counsel's rule looks most counterintuitive.",
                        ),
                        _choice(
                            "b",
                            "Pin counsel to the steep two-thirds Congressional threshold with a closed confirmation tag ('right?').",
                            True,
                            "Actual move: forcing a small factual admission sets up the next credibility challenge.",
                        ),
                        _choice(
                            "c",
                            "Deliver a two-minute lecture on separation of powers.",
                            False,
                            "Long speeches give counsel time to recover instead of locking down a concession.",
                        ),
                    ],
                ),
                "breakdown_why_it_worked": (
                    "Roberts narrows the exchange to an undeniable constitutional fact—a two-thirds vote "
                    "in Congress—ending with a crisp confirmation tag ('right?'). This compels counsel "
                    "to agree on the record before Roberts tests its practical absurdity."
                ),
                "two_track_note": (
                    "Questioner Ladder: lock an undisputed micro-fact (Track A: two-thirds threshold) "
                    "so the next turn can press the practical implication (Track B: unlikeliness)."
                ),
            },
            {
                "turn_index": 7,
                "speaker_role": "scotus_advocate",
                "move_family": "compression_headline",
                "canonical_job": "answer_or_response",
                "tactic_label": "One-Word Zero-Friction Concession",
                "predict_next_move": _predict(
                    "Roberts just asked an indisputable factual question ('that would require two-thirds of votes in Congress, right?'). How should counsel respond?",
                    [
                        _choice(
                            "a",
                            "Launch into a defensive qualification about how Congress has granted waivers in the past.",
                            False,
                            "Over-explaining an indisputable fact makes counsel look rattled and defensive.",
                        ),
                        _choice(
                            "b",
                            "Challenge whether two-thirds is really 'unlikely' in modern politics.",
                            False,
                            "Fighting a losing probability point wastes credibility better spent on the legal rule.",
                        ),
                        _choice(
                            "c",
                            "Concede cleanly in a single word: 'Correct.'",
                            True,
                            "Actual move: a one-word concession signals composure and builds trust for the pivot ahead.",
                        ),
                    ],
                ),
                "breakdown_why_it_worked": (
                    "A single-word 'Correct.' eliminates friction and demonstrates intellectual honesty. "
                    "Never fight an indisputable premise; concede it instantaneously so your next boundary "
                    "carries maximum weight."
                ),
                "two_track_note": (
                    "Two-Track Discipline: when Track A is an indisputable fact, grant it in one word "
                    "and hold your fire for the Track B legal standard."
                ),
            },
            {
                "turn_index": 8,
                "speaker_role": "scotus_justice",
                "move_family": "compression_headline",
                "canonical_job": "contrast_or_disagreement",
                "tactic_label": "Deadpan Skepticism Tag",
                "predict_next_move": _predict(
                    "Counsel just conceded 'Correct.' How does Roberts crystallize the practical vulnerability of counsel's rule without asking a long question?",
                    [
                        _choice(
                            "a",
                            "Drop a six-word deadpan summary ('Well, that's a pretty unlikely scenario.') and let silence do the work.",
                            True,
                            "Actual move: minimalist understatement forces counsel to bridge the gap between theory and common sense.",
                        ),
                        _choice(
                            "b",
                            "Accuse counsel of making a bad-faith argument.",
                            False,
                            "Hostile escalation undermines judicial authority and puts counsel on sympathetic footing.",
                        ),
                        _choice(
                            "c",
                            "Move immediately to the next justice without waiting for a response.",
                            False,
                            "Moving on forfeits the moment when counsel must justify why unlikeliness doesn't matter.",
                        ),
                    ],
                ),
                "breakdown_why_it_worked": (
                    "Six understated words apply far more pressure than an angry tirade. By simply naming "
                    "the improbability and pausing, Roberts hands counsel the burden of proving why "
                    "probability is legally irrelevant."
                ),
                "two_track_note": (
                    "Adversarial Understatement: a short, calm observation pressures the responder to "
                    "separate empirical likelihood (Track A) from legal authority (Track B)."
                ),
            },
            {
                "turn_index": 9,
                "speaker_role": "scotus_advocate",
                "slice_substring": (
                    "It may be unlikely, but no secretary of state is permitted to predict the "
                    "likelihood of a waiver because, in doing so, they're adding a new qualification "
                    "to the ability to run for Congress. And the proper analogy, Mr. Chief Justice, "
                    "is to state residency laws because the Constitution says that a member of "
                    "Congress must inhabit the state that he represents when elected."
                ),
                "move_family": "concession_pivot",
                "canonical_job": "correction_or_reframe",
                "tactic_label": "Concede-Unlikeliness + Constitutional Analogy Pivot",
                "predict_next_move": _predict(
                    "Roberts just said, 'Well, that's a pretty unlikely scenario.' How do you neutralize the probability objection and seize the frame?",
                    [
                        _choice(
                            "a",
                            "Argue that Congress might actually grant a two-thirds waiver after all.",
                            False,
                            "Debating odds traps you on Roberts' scoreboard where you lose on common sense.",
                        ),
                        _choice(
                            "b",
                            "Concede 'It may be unlikely,' reframe probability prediction as an unlawful extra qualification, and anchor to state residency laws.",
                            True,
                            "Actual move: conceding the factual odds frees you to pivot to a familiar, settled constitutional analogy.",
                        ),
                        _choice(
                            "c",
                            "Repeat your earlier answer word-for-word without adding a concrete analogy.",
                            False,
                            "Repetition without a new mental model leaves the bench unconvinced.",
                        ),
                    ],
                ),
                "breakdown_why_it_worked": (
                    "Mitchell uses a textbook Concession Before Pivot ('It may be unlikely, but...') to "
                    "refuse the probability scoreboard entirely. Introducing the state-residency analogy "
                    "maps an unfamiliar Section 3 dispute onto settled election law the Court already accepts."
                ),
                "two_track_note": (
                    "Two-Track Separation: Track A concedes empirical unlikeliness ('It may be unlikely'); "
                    "Track B reframes who has institutional authority to predict future compliance."
                ),
            },
            {
                "turn_index": 13,
                "speaker_role": "scotus_advocate",
                "slice_substring": (
                    "Well, the question would be is that person going to inhabit the state when the "
                    "election is held. So, if the candidate makes clear, perhaps through a sworn "
                    "declaration or through his own statements, that he has no intention of relocating "
                    "to that state before Election Day, then the secretary of state would be enforcing "
                    "an extant constitutional qualification rather than enforcing a new state-imposed qualification."
                ),
                "move_family": "uncertainty_boundary",
                "canonical_job": "qualification_or_boundary",
                "tactic_label": "Precise Limiting Principle",
                "predict_next_move": _predict(
                    "Roberts just flipped your own residency analogy back on you (an Indiana resident running in Illinois). How do you preserve credibility without breaking your rule?",
                    [
                        _choice(
                            "a",
                            "Abandon the residency analogy and say Section 3 is completely unique.",
                            False,
                            "Retreating from your own analogy signals that your principle cannot withstand scrutiny.",
                        ),
                        _choice(
                            "b",
                            "Say a state can never bar anyone for any reason before Election Day.",
                            False,
                            "An absolutist answer ignores sworn impossibility and looks extreme to the Court.",
                        ),
                        _choice(
                            "c",
                            "Draw a clean limiting principle: enforcing an existing deadline when the candidate disclaims compliance vs. inventing an earlier deadline.",
                            True,
                            "Actual move: drawing an exact boundary shows the rule is principled, not absolutist.",
                        ),
                    ],
                ),
                "breakdown_why_it_worked": (
                    "Rather than over-claiming, Mitchell articulates a crisp limiting principle: a state "
                    "may enforce an extant constitutional qualification when impossibility is sworn, "
                    "but may never move the constitutional deadline earlier."
                ),
                "two_track_note": (
                    "Boundary Calibration: Track A grants the narrow edge case (sworn non-relocation); "
                    "Track B reinforces the core contrast ('extant constitutional qualification' vs. 'new state-imposed qualification')."
                ),
            },
        ],
    },
    # ------------------------------------------------------------------
    # 2. SCOTUS: Gonzalez v. Google LLC (2023)
    # ------------------------------------------------------------------
    {
        "id": "mc-02-scotus-gonzalez-v-google",
        "title": "Gonzalez v. Google: Drawing the Line Under Socratic Fire",
        "subtitle": "Justices Kagan & Alito vs. Eric Schnapper (SCOTUS Oral Argument, Feb 21, 2023)",
        "portal": "oyez-scotus",
        "source_id": "scotus-2022-21-1333",
        "primary_engine": "adversarial_interrogation",
        "playbook_ids": ["four-beat-cross-exam-ladder", "presupposition-audit-flip"],
        "archetype_ids": ["socratic_stress_tester", "composed_premise_separator"],
        "executive_takeaway": (
            "When cross-examiners expose a slippery slope in a technical rule, separating factual "
            "admission from statutory scope only survives if you state an unmistakable line."
        ),
        "non_fit_boundary": (
            "Do not use rapid-fire Socratic line-drawing in psychological-safety coaching or early "
            "brainstorming where forcing premature binary boundaries suppresses exploration."
        ),
        "beats": [
            {
                "turn_index": 21,
                "speaker_role": "scotus_justice",
                "slice_substring": (
                    "You know, I take the point that there are a lot of algorithms that are not "
                    "going to produce pro-ISIS content and that won't create a problem under this "
                    "statute, but maybe they'll produce defamatory content or maybe they'll produce "
                    "content that violates some other law. And your -- your argument can't be "
                    "limited to this one statute."
                ),
                "move_family": "concession_pivot",
                "canonical_job": "contrast_or_disagreement",
                "tactic_label": "Steelman-Then-Generalize Stress Test",
                "predict_next_move": _predict(
                    "As Justice Kagan, counsel just argued that most neutral algorithms won't trigger terrorism liability. How do you widen the frame to expose systemic risk?",
                    [
                        _choice(
                            "a",
                            "Concede counsel's narrow point on ISIS, then generalize the rule to defamation and every other speech law.",
                            True,
                            "Actual move: steelmanning the narrow case makes the systemic blast-radius objection far harder to dodge.",
                        ),
                        _choice(
                            "b",
                            "Dispute the factual details of how YouTube's recommendation engine works.",
                            False,
                            "Fighting technical trivia misses the doctrinal flaw that affects every platform on the internet.",
                        ),
                        _choice(
                            "c",
                            "Tell counsel that Congress should fix Section 230 instead of the Court.",
                            False,
                            "Jumping to institutional deference skips testing whether counsel's statutory reading even works.",
                        ),
                    ],
                ),
                "breakdown_why_it_worked": (
                    "Kagan begins by validating counsel's narrow point ('I take the point...') before "
                    "expanding the blast radius to defamation and other speech statutes. Steelmanning "
                    "first disarms defensiveness and forces counsel to defend the rule at full scale."
                ),
                "two_track_note": (
                    "Questioner Concession-Pivot: Track A acknowledges counsel's narrow terrorism point; "
                    "Track B widens the scoreboard to every speech-organizing algorithm."
                ),
            },
            {
                "turn_index": 22,
                "speaker_role": "scotus_advocate",
                "slice_substring": (
                    "The defendant's not responsible -- or excuse me -- the defense applies to the "
                    "video itself that you saw. The question would be whether the thumbnail was "
                    "actionable. And under -- in most circumstances, thumbnails aren't going to be actionable."
                ),
                "move_family": "uncertainty_boundary",
                "canonical_job": "repair_or_self_correction",
                "tactic_label": "Live Self-Correction + Scope Narrowing",
                "predict_next_move": _predict(
                    "Kagan just expanded your rule to defamation across the whole web. Mid-sentence you start to say 'not responsible' instead of 'defense applies.' What is your best recovery?",
                    [
                        _choice(
                            "a",
                            "Keep talking past the imprecise phrase and hope the justices don't notice.",
                            False,
                            "Imprecise legal phrasing in SCOTUS oral argument gets quoted back against you immediately.",
                        ),
                        _choice(
                            "b",
                            "Self-correct crisply ('or excuse me -- the defense applies'), then narrow liability strictly to whether the thumbnail itself is actionable.",
                            True,
                            "Actual move: instant precision repair preserves rigor while isolating the actionable unit.",
                        ),
                        _choice(
                            "c",
                            "Concede that platforms should be liable for every defamatory video they recommend.",
                            False,
                            "Conceding full platform liability validates Kagan's entire internet-breaking fear.",
                        ),
                    ],
                ),
                "breakdown_why_it_worked": (
                    "Schnapper catches his own terminology slip in real time ('or excuse me -- the "
                    "defense applies') and separates the underlying third-party video from the platform's "
                    "thumbnail. Tightening the unit of analysis attempts to contain Kagan's blast radius."
                ),
                "two_track_note": (
                    "Two-Track Separation: Track A = underlying third-party video (protected by statute); "
                    "Track B = platform-generated thumbnail (tested separately for actionability)."
                ),
            },
            {
                "turn_index": 23,
                "speaker_role": "scotus_justice",
                "move_family": "question_hook",
                "canonical_job": "question",
                "tactic_label": "Binary Baseline Reduction",
                "predict_next_move": _predict(
                    "As Justice Alito, counsel is trying to carve out thumbnails from traditional publishing. How do you collapse that distinction into a single binary question?",
                    [
                        _choice(
                            "a",
                            "Ask counsel to read the full legislative history of Section 230(c)(1).",
                            False,
                            "Legislative history invites a sprawling monologue instead of pinning down the core concept.",
                        ),
                        _choice(
                            "b",
                            "Contrast 'purely at random' against 'anything other than random' and ask whether that is organizing and presenting information.",
                            True,
                            "Actual move: a clean binary baseline forces counsel to admit that every non-random feed organizes speech.",
                        ),
                        _choice(
                            "c",
                            "Ask whether Google makes money from advertising next to thumbnails.",
                            False,
                            "Revenue motives distract from the statutory text ('publisher or speaker').",
                        ),
                    ],
                ),
                "breakdown_why_it_worked": (
                    "Alito reduces a complex machine-learning problem to a stark binary: 'purely at "
                    "random' versus 'anything than displaying them purely at random.' That makes the "
                    "affirmative answer ('organizing and presenting information') virtually inescapable."
                ),
                "two_track_note": (
                    "Cross-Exam Funnel: establish an inescapable factual baseline (Track A: non-random = organizing) "
                    "before linking it to the statutory trigger (Track B: publishing)."
                ),
            },
            {
                "turn_index": 24,
                "speaker_role": "scotus_advocate",
                "move_family": "concession_pivot",
                "canonical_job": "answer_or_response",
                "tactic_label": "Immediate 'Yes, But' Separation",
                "predict_next_move": _predict(
                    "Alito just asked an inescapable factual question ('isn't it organizing and presenting information?'). How do you answer without surrendering the legal conclusion?",
                    [
                        _choice(
                            "a",
                            "Say 'No' and claim algorithms do not organize information.",
                            False,
                            "Denying an obvious technical fact destroys credibility instantly.",
                        ),
                        _choice(
                            "b",
                            "Say 'Yes' and stop talking completely.",
                            False,
                            "Stopping after 'Yes' lets Alito lock the legal conclusion without your statutory boundary.",
                        ),
                        _choice(
                            "c",
                            "Grant the factual 'Yes' immediately and signal the statutory pivot ('Yes, but --').",
                            True,
                            "Actual move: acknowledging the fact while immediately signaling a scope boundary prevents a silent trap.",
                        ),
                    ],
                ),
                "breakdown_why_it_worked": (
                    "Schnapper avoids denying the obvious by saying 'Yes' in word one, while immediately "
                    "attaching 'but --' to prevent the factual concession from being treated as a legal "
                    "surrender."
                ),
                "two_track_note": (
                    "Two-Track Reflex: 'Yes' satisfies Track A (factual truth) while 'but' opens "
                    "Track B (statutory boundary)."
                ),
            },
            {
                "turn_index": 26,
                "speaker_role": "scotus_advocate",
                "move_family": "contrast_reframe",
                "canonical_job": "qualification_or_boundary",
                "tactic_label": "Statutory Scope Carve-Out",
                "predict_next_move": _predict(
                    "Alito yielded for a split second ('All right.'). You have one short clause to complete your 'Yes, but' boundary. What must it establish?",
                    [
                        _choice(
                            "a",
                            "Explicitly separate organizing information from statutory coverage: '-- that doesn't put it within the scope of the statute.'",
                            True,
                            "Actual move: naming the statutory scope boundary cleanly separates fact from legal immunity.",
                        ),
                        _choice(
                            "b",
                            "Pivot back to the tragic facts of the Paris terrorist attack.",
                            False,
                            "Emotional pivoting without answering Alito's statutory question looks evasive.",
                        ),
                        _choice(
                            "c",
                            "Ask Alito to define what he means by 'random.'",
                            False,
                            "Semantic nitpicking wastes your narrow window after a 'Yes, but' pivot.",
                        ),
                    ],
                ),
                "breakdown_why_it_worked": (
                    "In nine crisp words, Schnapper completes the separation between factual conduct "
                    "(organizing information) and statutory immunity ('within the scope of the statute'). "
                    "Keeping the Track B boundary short makes it survivable during fast judicial cross-fire."
                ),
                "two_track_note": (
                    "Track B Completion: always make your post-'but' legal boundary a single punchy "
                    "clause so it lands even under rapid-fire interruption."
                ),
            },
            {
                "turn_index": 27,
                "speaker_role": "scotus_justice",
                "move_family": "question_hook",
                "canonical_job": "question",
                "tactic_label": "Statutory Term Pin",
                "predict_next_move": _predict(
                    "Counsel just claimed organizing information falls outside the statute's scope. As Alito, what five-word follow-up pins counsel straight back to the statutory text?",
                    [
                        _choice(
                            "a",
                            "Ask counsel whether they agree with the Ninth Circuit's dissent.",
                            False,
                            "Asking about another court's opinion lets counsel dodge the core statutory verb.",
                        ),
                        _choice(
                            "b",
                            "Pin directly to the statutory verb: 'Well, does that -- does that constitute publishing?'",
                            True,
                            "Actual move: returning straight to the statutory verb ('publishing') tests whether the carve-out is coherent.",
                        ),
                        _choice(
                            "c",
                            "Accept counsel's boundary and move to another topic.",
                            False,
                            "Accepting an unexplained boundary leaves the central legal question unresolved.",
                        ),
                    ],
                ),
                "breakdown_why_it_worked": (
                    "Alito refuses to accept an abstract 'outside the scope' assertion and pulls the "
                    "exchange directly back to the single operative statutory word: 'publishing.' "
                    "Short, verb-anchored follow-ups expose whether a speaker's boundary is real."
                ),
                "two_track_note": (
                    "Counter-Move to Weak Track B: when a responder asserts a boundary without proving "
                    "it, pin them back to the exact operative definition ('does that constitute publishing?')."
                ),
            },
            {
                "turn_index": 33,
                "speaker_role": "scotus_justice",
                "move_family": "explicit_signpost",
                "canonical_job": "contrast_or_disagreement",
                "tactic_label": "Line-Drawing Verdict Signpost",
                "predict_next_move": _predict(
                    "Counsel admitted thumbnails are 'publishing' and then stumbled trying to separate 'encouraging' from 'organizing.' How does Alito name the exact failure mode?",
                    [
                        _choice(
                            "a",
                            "Interrupt angrily and tell counsel their case is over.",
                            False,
                            "Hostility adds heat without clarifying the analytical defect.",
                        ),
                        _choice(
                            "b",
                            "Switch to asking about European Union platform regulations.",
                            False,
                            "Changing frames misses the decisive analytical moment.",
                        ),
                        _choice(
                            "c",
                            "Diagnose the exact gap cleanly: 'Well, that's a different question, though, isn't it? I -- I don't know where you're drawing the line. That's the problem.'",
                            True,
                            "Actual move: naming the missing limiting principle gives the courtroom—and the listener—a crystal-clear diagnosis.",
                        ),
                    ],
                ),
                "breakdown_why_it_worked": (
                    "Alito delivers a masterclass in diagnostic signposting: he separates the shifted "
                    "topic ('that's a different question') and names the exact structural defect "
                    "('I don't know where you're drawing the line. That's the problem.')."
                ),
                "two_track_note": (
                    "Diagnostic Counter-Move: 'Thank you for Track B—now show me the exact line on Track A.' "
                    "A Two-Track defense collapses if your Track B boundary lacks a crisp decision rule."
                ),
            },
        ],
    },
    # ------------------------------------------------------------------
    # 3. Senate Hearing: FY25 State Dept Budget (Cruz vs. Blinken)
    # ------------------------------------------------------------------
    {
        "id": "mc-03-senate-blinken-fy25",
        "title": "Senate Foreign Relations: Binary Record-Lock vs. Two-Track Defense",
        "subtitle": "Sen. Ted Cruz vs. Sec. Antony Blinken (U.S. Senate Hearing, May 21, 2024)",
        "portal": "govinfo-congress",
        "source_id": "chrg-118shrg57701",
        "primary_engine": "adversarial_interrogation",
        "playbook_ids": ["congressional-witness-two-track", "evasion-mirror-clock-reclaim"],
        "archetype_ids": ["record_lock_inquisitor", "composed_premise_separator"],
        "executive_takeaway": (
            "Under a hostile binary yes/no demand, deliver the direct answer in beat one before "
            "separating the loaded premise—and never mirror an interrogator's inflammatory adjectives."
        ),
        "non_fit_boundary": (
            "Do not use sharp clock-reclaim cutoffs ('I am not interested in a speech') in peer "
            "negotiations or team retrospectives where relational trust must survive the meeting."
        ),
        "beats": [
            {
                "turn_index": 192,
                "speaker_role": "congress_questioner",
                "move_family": "explicit_signpost",
                "canonical_job": "transition_or_structure",
                "tactic_label": "Hard Floor-Reclaim Cutoff",
                "predict_next_move": _predict(
                    "As Senator Cruz on a tight 5-minute Senate clock, the witness just started a broad policy explanation. How do you reclaim control of the floor immediately?",
                    [
                        _choice(
                            "a",
                            "Let the witness finish the two-minute explanation so you can rebut it later.",
                            False,
                            "On a 5-minute hearing clock, letting a witness run out your time forfeits your entire cross-examination.",
                        ),
                        _choice(
                            "b",
                            "Cut off the narrative cleanly in seven words: 'I am not interested in a speech.'",
                            True,
                            "Actual move: a blunt, short floor-reclaim signals to the room that the clock belongs to the questioner.",
                        ),
                        _choice(
                            "c",
                            "Ask the committee chair to pause the hearing for a procedural ruling.",
                            False,
                            "Procedural detours drain momentum and break the dramatic tension of the cross-exam.",
                        ),
                    ],
                ),
                "breakdown_why_it_worked": (
                    "Seven clipped words halt a narrative pivot cold. In time-boxed hearings, "
                    "identifying the witness's response as 'a speech' frames any long answer as evasion "
                    "and resets the floor to the questioner's terms."
                ),
                "two_track_note": (
                    "Questioner Clock Control: cut off Track B narrative early so the witness is forced "
                    "to confront Track A on the record."
                ),
            },
            {
                "turn_index": 193,
                "speaker_role": "congress_witness",
                "move_family": "contrast_reframe",
                "canonical_job": "correction_or_reframe",
                "tactic_label": "Fairness Mirror Pushback",
                "predict_next_move": _predict(
                    "The senator just cut you off with 'I am not interested in a speech.' How do you push back on the cutoff without losing composure?",
                    [
                        _choice(
                            "a",
                            "Hold a calm fairness mirror: 'If you do not want to hear my answer----'",
                            True,
                            "Actual move: naming the cutoff calmly signals to third-party observers that you are willing to answer if permitted.",
                        ),
                        _choice(
                            "b",
                            "Raise your voice and talk over the senator for thirty seconds.",
                            False,
                            "Shouting matches degrade executive gravitas and make both sides look defensive.",
                        ),
                        _choice(
                            "c",
                            "Say 'I refuse to answer your questions' and go silent.",
                            False,
                            "Refusing to answer hands the questioner an instant headline victory.",
                        ),
                    ],
                ),
                "breakdown_why_it_worked": (
                    "Blinken avoids shouting and calmly surfaces the procedural asymmetry ('If you do "
                    "not want to hear my answer'). Even when interrupted, that single clause frames the "
                    "witness as composed and willing to engage."
                ),
                "two_track_note": (
                    "Witness Composure Check: briefly flag an unfair cutoff, then be ready to deliver "
                    "Track A in a single word on the very next beat."
                ),
            },
            {
                "turn_index": 194,
                "speaker_role": "congress_questioner",
                "move_family": "question_hook",
                "canonical_job": "question",
                "tactic_label": "Binary Record-Lock Demand",
                "predict_next_move": _predict(
                    "The witness pushed back on your cutoff. As Senator Cruz, how do you force a crisp, clip-ready commitment on the specific Washington Post allegation?",
                    [
                        _choice(
                            "a",
                            "Ask an open-ended question about the administration's overall Middle East strategy.",
                            False,
                            "Open-ended prompts invite the exact speech you just cut off.",
                        ),
                        _choice(
                            "b",
                            "Read the entire newspaper article aloud before asking for a reaction.",
                            False,
                            "Long recitations burn your own clock and dilute the single factual point.",
                        ),
                        _choice(
                            "c",
                            "Deliver one sharp factual question and lock the format: 'That is a yes or no.'",
                            True,
                            "Actual move: a single-proposition question plus an explicit binary constraint maximizes accountability.",
                        ),
                    ],
                ),
                "breakdown_why_it_worked": (
                    "Cruz distills the allegation into one concrete, falsifiable proposition ('Did you "
                    "offer the location of senior Hamas officials if they did not invade Rafah?') and "
                    "immediately locks the format ('That is a yes or no.')."
                ),
                "two_track_note": (
                    "Binary Record Lock: forces Track A to the front of the witness's next sentence so "
                    "any detour reads immediately as dodging."
                ),
            },
            {
                "turn_index": 195,
                "speaker_role": "congress_witness",
                "move_family": "concession_pivot",
                "canonical_job": "answer_or_response",
                "tactic_label": "Beat-One 'No' + Conditional Premise Separation",
                "predict_next_move": _predict(
                    "Cruz just demanded 'That is a yes or no' on whether you offered Hamas leaders' locations as leverage. What is the strongest Two-Track witness move?",
                    [
                        _choice(
                            "a",
                            "Spend 45 seconds explaining intelligence-sharing protocols before ever saying yes or no.",
                            False,
                            "Delaying the binary answer triggers another cutoff and looks evasive on camera.",
                        ),
                        _choice(
                            "b",
                            "Deliver the crisp 'no' immediately, then separate the false premise ('If we had the locations, of course, we would provide them irrespective.').",
                            True,
                            "Actual move: answering Track A first earns the air to dismantle the underlying premise in Track B.",
                        ),
                        _choice(
                            "c",
                            "Say only 'no' and stay silent.",
                            False,
                            "A bare 'no' leaves the false presupposition intact that the U.S. was withholding locations it actually possessed.",
                        ),
                    ],
                ),
                "breakdown_why_it_worked": (
                    "Blinken catches himself mid-start ('If we--') and pivots straight into a crisp 'no' "
                    "before delivering the premise-breaking sentence in just twelve words. Answering "
                    "Track A first neutralizes the evasion charge and lands Track B cleanly."
                ),
                "two_track_note": (
                    "Textbook Two-Track Separation: Track A = crisp 'no'; Track B = exposes the hidden "
                    "presupposition ('If we had the locations, of course, we would provide them irrespective.')."
                ),
            },
            {
                "turn_index": 196,
                "speaker_role": "congress_questioner",
                "move_family": "contrast_reframe",
                "canonical_job": "persuasion_or_advocacy",
                "tactic_label": "Escalated Paraphrase Trap",
                "predict_next_move": _predict(
                    "Blinken just answered 'no' cleanly. As Senator Cruz, how do you try to turn a factual denial into a headline clash with the press and anonymous sources?",
                    [
                        _choice(
                            "a",
                            "Thank the Secretary for clarifying and move directly to the next budget item.",
                            False,
                            "Accepting the denial ends the adversarial leverage before extracting a sharper contrast.",
                        ),
                        _choice(
                            "b",
                            "Escalate the witness's neutral 'no' into extreme words ('utterly false', 'lying and perjuring themselves') to bait an overstatement.",
                            True,
                            "Actual move: extreme paraphrase traps tempt witnesses either to accept loaded words or look defensive rejecting them.",
                        ),
                        _choice(
                            "c",
                            "Repeat the exact same yes/no question a second time.",
                            False,
                            "Repeating a question already answered 'no' loses momentum.",
                        ),
                    ],
                ),
                "breakdown_why_it_worked": (
                    "Cruz stacks three escalating intensifiers ('totally wrong', 'utterly false', "
                    "'lying and perjuring themselves') onto Blinken's simple 'no.' If the witness agrees, "
                    "he looks hyperbolic; if he hedges, he looks like he's walking back his denial."
                ),
                "two_track_note": (
                    "Loaded Paraphrase Trap: bundles a factual denial (Track A) with inflammatory "
                    "characterizations (Track B) to force the witness onto extreme language."
                ),
            },
            {
                "turn_index": 197,
                "speaker_role": "congress_witness",
                "move_family": "uncertainty_boundary",
                "canonical_job": "correction_or_reframe",
                "tactic_label": "De-Escalated Word Replacement + Action Anchor",
                "predict_next_move": _predict(
                    "Cruz just tried to put 'lying and perjuring themselves' in your mouth. How do you hold your denial without accepting his inflammatory framing?",
                    [
                        _choice(
                            "a",
                            "Say 'Yes, they are lying and perjuring themselves' to sound tough.",
                            False,
                            "Accepting the interrogator's extreme adjectives creates an unforced headline trap.",
                        ),
                        _choice(
                            "b",
                            "Replace his loaded adjectives with calm precision ('That statement is incorrect.'), state what you are doing, and close with a human anchor ('I wish we had it.').",
                            True,
                            "Actual move: calm word replacement holds the factual line while refusing the emotional bait.",
                        ),
                        _choice(
                            "c",
                            "Say 'I don't comment on press reports' and refuse to reiterate your denial.",
                            False,
                            "Retreating to 'no comment' undermines the crisp 'no' you just gave.",
                        ),
                    ],
                ),
                "breakdown_why_it_worked": (
                    "Blinken strips out every loaded adjective ('lying', 'perjuring') and replaces them "
                    "with four measured words: 'That statement is incorrect.' Closing with 'I wish we "
                    "had it' reframes the issue around shared intent rather than partisan combat."
                ),
                "two_track_note": (
                    "Two-Track Vocabulary Control: Track A holds the firm factual denial ('incorrect'); "
                    "Track B refuses the loaded motive accusation ('lying/perjuring')."
                ),
            },
            {
                "turn_index": 201,
                "speaker_role": "congress_witness",
                "move_family": "uncertainty_boundary",
                "canonical_job": "qualification_or_boundary",
                "tactic_label": "Record-Scoped Calibration",
                "predict_next_move": _predict(
                    "Cruz tries the exact same escalation trap a second time ('an utter and complete lie----'). How do you close the exchange with surgical discipline?",
                    [
                        _choice(
                            "a",
                            "Scope your answer strictly to what was read aloud ('As you have read it to me, Senator, it is not accurate. It does not reflect the facts.').",
                            True,
                            "Actual move: scoping to the text read in the room protects accuracy while standing completely firm.",
                        ),
                        _choice(
                            "b",
                            "Lose patience and accuse the senator of misreading the newspaper.",
                            False,
                            "Personal counter-attacks shift attention from the facts to a personality feud.",
                        ),
                        _choice(
                            "c",
                            "Agree that the whole newspaper story is a lie without having read every paragraph.",
                            False,
                            "Over-broad denials of unread documents create perjury and credibility traps.",
                        ),
                    ],
                ),
                "breakdown_why_it_worked": (
                    "Adding the six-word scope boundary 'As you have read it to me, Senator' protects "
                    "Blinken against unread parts of the article while delivering an unmistakable, calm "
                    "rebuttal ('It does not reflect the facts.')."
                ),
                "two_track_note": (
                    "Precision Boundary: Track A scopes strictly to the excerpt read aloud; "
                    "Track B maintains calm, non-inflammatory factual firmness."
                ),
            },
        ],
    },
    # ------------------------------------------------------------------
    # 4. Senate Hearing: Risky Research (Paul vs. Wolinetz)
    # ------------------------------------------------------------------
    {
        "id": "mc-04-senate-risky-research",
        "title": "Senate Oversight: Exhibit-Anchored Cross-Exam & Honest Scope Boundaries",
        "subtitle": "Sen. Rand Paul vs. Dr. Carrie Wolinetz (U.S. Senate Hearing, July 11, 2024)",
        "portal": "govinfo-congress",
        "source_id": "chrg-118shrg56403",
        "primary_engine": "adversarial_interrogation",
        "playbook_ids": ["four-beat-cross-exam-ladder", "congressional-witness-two-track"],
        "archetype_ids": ["record_lock_inquisitor", "composed_premise_separator"],
        "executive_takeaway": (
            "When pinned by a specific documentary exhibit, honest uncertainty calibration plus a "
            "precise organizational boundary earns the questioner's own concession."
        ),
        "non_fit_boundary": (
            "Do not hide behind organizational silos when you actually owned the decision; scope "
            "boundaries only build credibility when they are factually accurate and verifiable."
        ),
        "beats": [
            {
                "turn_index": 128,
                "speaker_role": "congress_questioner",
                "move_family": "question_hook",
                "canonical_job": "question",
                "tactic_label": "Exhibit-Anchored Precision Pin",
                "predict_next_move": _predict(
                    "The witness just gave a broad answer ('I participated in many groups'). As Senator Paul holding a real email, how do you narrow the frame immediately?",
                    [
                        _choice(
                            "a",
                            "Ask generally whether she thinks gain-of-function research is dangerous.",
                            False,
                            "Policy opinions let the witness escape documentary accountability.",
                        ),
                        _choice(
                            "b",
                            "Anchor to the exact exhibit title ('weekly dual use research of concern, gain of function meeting') and ask a direct attendance question.",
                            True,
                            "Actual move: quoting a specific document title forces the witness out of generalities into verifiable fact.",
                        ),
                        _choice(
                            "c",
                            "Accuse her of covering up the meeting before asking if she attended.",
                            False,
                            "Accusing before locking the factual baseline lets the witness pivot to indignation.",
                        ),
                    ],
                ),
                "breakdown_why_it_worked": (
                    "Paul counters a broad generality with a named documentary artifact ('it's called in "
                    "this email, weekly dual use research of concern, gain of function meeting'). "
                    "Specific exhibit language collapses vague testimony into a concrete yes/no test."
                ),
                "two_track_note": (
                    "Exhibit Lock: quoting exact document language prevents Track B generalization and "
                    "forces a verifiable Track A response."
                ),
            },
            {
                "turn_index": 129,
                "speaker_role": "congress_witness",
                "move_family": "uncertainty_boundary",
                "canonical_job": "qualification_or_boundary",
                "tactic_label": "Calibrated Honest Uncertainty",
                "predict_next_move": _predict(
                    "Senator Paul just read a specific meeting title from an email you don't have in front of you. How do you avoid both a perjury trap and sounding evasive?",
                    [
                        _choice(
                            "a",
                            "Say 'Absolutely not, I was never in any such meeting' without seeing the email.",
                            False,
                            "A blanket denial of an unseen exhibit is a classic perjury trap if your name appears on a single invite.",
                        ),
                        _choice(
                            "b",
                            "Say 'I don't recall a meeting called that' while honestly acknowledging 'Although it's quite possible I was involved. That name doesn't ring a bell.'",
                            True,
                            "Actual move: separating memory of a title from possible involvement is candid, accurate, and non-defensive.",
                        ),
                        _choice(
                            "c",
                            "Refuse to answer until your attorney reviews the email.",
                            False,
                            "Procedural stonewalling on a routine meeting title looks suspicious and escalates hostility.",
                        ),
                    ],
                ),
                "breakdown_why_it_worked": (
                    "Wolinetz models textbook uncertainty calibration: she states what she does not "
                    "remember ('a meeting called that') without over-denying ('it's quite possible I "
                    "was involved'). Candor under oath disarms gotcha framing."
                ),
                "two_track_note": (
                    "Calibrated Two-Track: Track A states exact memory boundary ('don't recall that name'); "
                    "Track B preserves good-faith openness ('quite possible I was involved')."
                ),
            },
            {
                "turn_index": 130,
                "speaker_role": "congress_questioner",
                "move_family": "question_hook",
                "canonical_job": "question",
                "tactic_label": "Function-Over-Label Follow-Up",
                "predict_next_move": _predict(
                    "The witness said the specific meeting title doesn't ring a bell. As Senator Paul, how do you bypass the label objection and test the substance?",
                    [
                        _choice(
                            "a",
                            "Strip away the title and ask about the function: 'This would be a meeting to discuss things that might be gain-of-function. Did you attend those meetings?'",
                            True,
                            "Actual move: shifting from title to function prevents semantic dodging.",
                        ),
                        _choice(
                            "b",
                            "Insist she must remember the exact acronym on the email subject line.",
                            False,
                            "Arguing over whether someone remembers an email subject line wastes clock time.",
                        ),
                        _choice(
                            "c",
                            "Drop the email line of questioning completely.",
                            False,
                            "Abandoning the exhibit leaves the factual record unresolved.",
                        ),
                    ],
                ),
                "breakdown_why_it_worked": (
                    "Paul smoothly pivots from the meeting's title to its substantive purpose ('discuss "
                    "things that might be gain-of-function'). That tests whether the witness's memory gap "
                    "is merely lexical or genuinely institutional."
                ),
                "two_track_note": (
                    "Questioner Counter-Move: when a witness qualifies on a label (Track A), re-ask "
                    "using the underlying function (Track B)."
                ),
            },
            {
                "turn_index": 131,
                "speaker_role": "congress_witness",
                "move_family": "uncertainty_boundary",
                "canonical_job": "qualification_or_boundary",
                "tactic_label": "Institutional Scope Boundary",
                "predict_next_move": _predict(
                    "Paul just pivoted from the meeting name to its function ('discuss things that might be gain-of-function'). How do you give a crisp, verifiable answer?",
                    [
                        _choice(
                            "a",
                            "Repeat 'I don't recall' a second time with no structural explanation.",
                            False,
                            "Repeating 'I don't recall' without context sounds evasive.",
                        ),
                        _choice(
                            "b",
                            "Give a conditional institutional boundary: 'Not if they were meetings at the level of an individual NIH institute to review research. I was not at all involved in that process.'",
                            True,
                            "Actual move: a clear structural rule explains *why* you wouldn't be there and gives the senator a testable hypothesis.",
                        ),
                        _choice(
                            "c",
                            "Lecture the senator on the statutory history of NIH grant reviews.",
                            False,
                            "A long bureaucratic lecture invites a cutoff.",
                        ),
                    ],
                ),
                "breakdown_why_it_worked": (
                    "Wolinetz replaces vague uncertainty with a crisp, verifiable institutional boundary "
                    "(office-wide policy vs. individual NIH institute review). Notice how she answers "
                    "in word one ('Not if...') and ends with an unambiguous fact ('I was not at all involved in that process.')."
                ),
                "two_track_note": (
                    "Two-Track Structural Boundary: Track A = clear conditional 'Not if...'; "
                    "Track B = verifiable institutional scope ('individual NIH institute' vs. central office)."
                ),
            },
            {
                "turn_index": 132,
                "speaker_role": "congress_questioner",
                "move_family": "question_hook",
                "canonical_job": "example_or_case",
                "tactic_label": "Roster Verification Test",
                "predict_next_move": _predict(
                    "The witness just offered a testable institutional hypothesis (individual NIH institute level). As Senator Paul holding the email, how do you verify it on the spot?",
                    [
                        _choice(
                            "a",
                            "Dismiss her institutional distinction as bureaucratic excuses.",
                            False,
                            "Dismissing a testable claim without checking the exhibit wastes your strongest tool.",
                        ),
                        _choice(
                            "b",
                            "Ask her to name every NIH institute director from memory.",
                            False,
                            "A trivia quiz distracts from the actual email in your hand.",
                        ),
                        _choice(
                            "c",
                            "Read the exact attendee roster from the email and ask if she recognizes those names.",
                            True,
                            "Actual move: testing the witness's scope boundary against real names on the exhibit immediately verifies who owned the meeting.",
                        ),
                    ],
                ),
                "breakdown_why_it_worked": (
                    "Paul uses the email's actual attendee list to test Wolinetz's institutional boundary "
                    "in real time. Grounding cross-examination in verifiable names turns an adversarial "
                    "clash into concrete fact-finding."
                ),
                "two_track_note": (
                    "Exhibit Verification: test the witness's Track B scope claim directly against "
                    "primary-source metadata (the email's sender and recipients)."
                ),
            },
            {
                "turn_index": 133,
                "speaker_role": "congress_witness",
                "move_family": "compression_headline",
                "canonical_job": "answer_or_response",
                "tactic_label": "Crisp Fact Identification",
                "predict_next_move": _predict(
                    "Paul just read five specific names from the email. You recognize their exact agency home. How should you answer?",
                    [
                        _choice(
                            "a",
                            "Identify their exact institute in one clean sentence: 'I believe those are all employees of National Institute of Allergy and Infectious Diseases (NIAID).'",
                            True,
                            "Actual move: a crisp, accurate identification confirms your institutional boundary without a single wasted word.",
                        ),
                        _choice(
                            "b",
                            "Say 'I'd have to check with HR before confirming anyone's employment.'",
                            False,
                            "Over-cautious hedging on names you actually know destroys the goodwill you just built.",
                        ),
                        _choice(
                            "c",
                            "Pivot into defending NIAID's broader pandemic response.",
                            False,
                            "Defending another agency's record drags you back into a fight that isn't yours.",
                        ),
                    ],
                ),
                "breakdown_why_it_worked": (
                    "In thirteen words, Wolinetz confirms the exact institute (NIAID) that proves her "
                    "prior scope boundary. Notice the subtle epistemic discipline ('I believe') paired "
                    "with decisive factual utility."
                ),
                "two_track_note": (
                    "Earned Credibility: when Track A facts directly confirm your Track B boundary, "
                    "deliver them cleanly and stop talking."
                ),
            },
            {
                "turn_index": 134,
                "speaker_role": "congress_questioner",
                "move_family": "explicit_signpost",
                "canonical_job": "qualification_or_boundary",
                "tactic_label": "Confirmed-Boundary Summary",
                "predict_next_move": _predict(
                    "The witness just identified all five email names as NIAID employees, confirming her scope boundary. As Senator Paul, how do you close the loop cleanly on the record?",
                    [
                        _choice(
                            "a",
                            "Insist she is still hiding something despite the NIAID roster.",
                            False,
                            "Fighting a verified fact makes the questioner look unfair to observers.",
                        ),
                        _choice(
                            "b",
                            "Summarize the verified boundary clearly ('OK. You think this meeting may have occurred within NIAID and you might not have participated in it?') to lock the record and pivot.",
                            True,
                            "Actual move: acknowledging a verified boundary builds the questioner's fairness while preserving the NIAID lead for the next line of inquiry.",
                        ),
                        _choice(
                            "c",
                            "End your questioning time early without summarizing.",
                            False,
                            "Failing to summarize leaves the record muddy about which institute held the meeting.",
                        ),
                    ],
                ),
                "breakdown_why_it_worked": (
                    "Paul models disciplined cross-examination: once the exhibit confirms the witness's "
                    "boundary, he summarizes it accurately on the record ('occurred within NIAID')—which "
                    "both validates fairness and pins responsibility to the right agency."
                ),
                "two_track_note": (
                    "Resolution Payoff: honest Track A uncertainty + verifiable Track B scope boundary "
                    "actually converted an adversarial interrogator into summarizing your defense for the record."
                ),
            },
        ],
    },
    # ------------------------------------------------------------------
    # 5. Presidential Debate: 2012 Second Debate (Obama-Romney-Crowley)
    # ------------------------------------------------------------------
    {
        "id": "mc-05-debate-2012-obama-romney",
        "title": "2012 Debate: Trap-Setting, Live Fact-Check & Two-Track Recovery",
        "subtitle": "Obama vs. Romney & Candy Crowley (Hempstead Town Hall, Oct 16, 2012)",
        "portal": "cpd-debates",
        "source_id": "cpd-2012-presidential-2",
        "primary_engine": "frame_reality_control",
        "playbook_ids": ["three-step-frame-lock", "congressional-witness-two-track"],
        "archetype_ids": ["contrast_pivot_debater", "composed_premise_separator"],
        "executive_takeaway": (
            "Inviting an opponent to over-commit ('Please proceed governor') only works when you "
            "hold the literal receipt—and if fact-checked live, recover immediately by separating "
            "the conceded phrase from the broader timeline."
        ),
        "non_fit_boundary": (
            "Never bait an opponent with 'Please proceed' unless you are 100% certain of the "
            "verbatim record; if the receipt contradicts you, the trap reverses catastrophically."
        ),
        "beats": [
            {
                "turn_index": 192,
                "speaker_role": "debate_candidate",
                "move_family": "question_hook",
                "canonical_job": "question",
                "tactic_label": "Double-Barrelled Record Lock",
                "predict_next_move": _predict(
                    "As Romney, Obama just claimed he called Benghazi an act of terror the next day. How do you lock him into that claim before springing your 14-day rebuttal?",
                    [
                        _choice(
                            "a",
                            "Pivot immediately to domestic job numbers.",
                            False,
                            "Changing subjects abandons a high-stakes credibility clash.",
                        ),
                        _choice(
                            "b",
                            "Paraphrase his exact claim back to him—bundling 'act of terror' with 'not a spontaneous demonstration'—and ask 'is that what you're saying?'",
                            True,
                            "Actual move: forcing your opponent to ratify a bundled claim sets up a dramatic contradiction—if the receipt is on your side.",
                        ),
                        _choice(
                            "c",
                            "Ask the moderator whether she remembers what Obama said.",
                            False,
                            "Deferring to the moderator surrenders prosecutorial control.",
                        ),
                    ],
                ),
                "breakdown_why_it_worked": (
                    "Romney tries to build a prosecutorial lock by pairing two distinct propositions "
                    "(Track A: 'act of terror' in the Rose Garden; Track B: 'not a spontaneous "
                    "demonstration') into one confirmation question. The risk: if Track A is false, "
                    "the whole trap can snap back."
                ),
                "two_track_note": (
                    "Bundled-Premise Risk: Romney combines two separate tracks into one yes/no lock, "
                    "giving Obama an opening to defeat him on Track A alone."
                ),
            },
            {
                "turn_index": 193,
                "speaker_role": "debate_candidate",
                "move_family": "compression_headline",
                "canonical_job": "transition_or_structure",
                "tactic_label": "Three-Word Rope-a-Dope Bait",
                "predict_next_move": _predict(
                    "Romney is walking straight into a factual overreach on your Rose Garden transcript. As Obama, how do you maximize the impact?",
                    [
                        _choice(
                            "a",
                            "Interrupt him right away and recite your Rose Garden speech from memory.",
                            False,
                            "Interrupting too early rescues your opponent before he fully commits to the error.",
                        ),
                        _choice(
                            "b",
                            "Step aside with three calm, lethal words: 'Please proceed governor.'",
                            True,
                            "Actual move: polite silence lets an overconfident opponent commit fully on the record.",
                        ),
                        _choice(
                            "c",
                            "Concede that your administration's messaging was confusing over the next two weeks.",
                            False,
                            "Conceding Track B before winning Track A throws away your strongest moment.",
                        ),
                    ],
                ),
                "breakdown_why_it_worked": (
                    "Three courteous words ('Please proceed governor.') radiate total confidence and "
                    "invite Romney to double down. In live debates, giving an opponent room to over-commit "
                    "amplifies the payoff of a verified receipt."
                ),
                "two_track_note": (
                    "Strategic Restraint: when you hold an ironclad Track A receipt, don't interrupt—"
                    "let the opponent lock themselves into the misstatement first."
                ),
            },
            {
                "turn_index": 194,
                "speaker_role": "debate_candidate",
                "move_family": "explicit_signpost",
                "canonical_job": "persuasion_or_advocacy",
                "tactic_label": "Over-Committed Record Claim",
                "predict_next_move": _predict(
                    "Obama just smiled and said 'Please proceed governor.' As Romney, what happens if you over-commit to the literal phrase 'act of terror' instead of focusing on the 14-day video narrative?",
                    [
                        _choice(
                            "a",
                            "Lock yourself in 'for the record' by asserting it took 14 days before he called it an act of terror.",
                            True,
                            "Actual move: over-committing to a checkable transcript phrase hands Obama the exact target he waited for.",
                        ),
                        _choice(
                            "b",
                            "Narrow immediately to the UN ambassador's Sunday talk-show appearances about a video.",
                            False,
                            "Narrowing to the video narrative would have kept Romney on unassailable ground.",
                        ),
                        _choice(
                            "c",
                            "Drop the Benghazi point and move to Libya policy.",
                            False,
                            "Retreating mid-clash looks weak, though safer than over-claiming.",
                        ),
                    ],
                ),
                "breakdown_why_it_worked": (
                    "This beat is a cautionary masterclass: Romney explicitly signals 'get that for the "
                    "record' right before stating a factually checkable overreach ('14 days before he "
                    "called the attack in Benghazi an act of terror'). Never stake your credibility on "
                    "an opponent's exact words unless you have verified the transcript."
                ),
                "two_track_note": (
                    "Failure Mode: conflating Track B (the 14-day video narrative) with Track A "
                    "(whether the words 'act of terror' were spoken) leaves you exposed to a 3-word knockout."
                ),
            },
            {
                "turn_index": 195,
                "speaker_role": "debate_candidate",
                "move_family": "compression_headline",
                "canonical_job": "correction_or_reframe",
                "tactic_label": "Three-Word Receipt Drop",
                "predict_next_move": _predict(
                    "Romney just locked himself into 'it took 14 days before he called it an act of terror.' As Obama, how do you spring the trap?",
                    [
                        _choice(
                            "a",
                            "Deliver a two-minute defense of your foreign policy record in Libya.",
                            False,
                            "A long speech dilutes the surgical contrast of a direct factual receipt.",
                        ),
                        _choice(
                            "b",
                            "Drop three words that appeal to an objective primary source: 'Get the transcript.'",
                            True,
                            "Actual move: invoking the literal transcript turns a partisan argument into an objective verification moment.",
                        ),
                        _choice(
                            "c",
                            "Call Romney a liar and raise your voice.",
                            False,
                            "Name-calling looks partisan; pointing to the primary record looks presidential.",
                        ),
                    ],
                ),
                "breakdown_why_it_worked": (
                    "Three words—'Get the transcript.'—outsource the rebuttal to an indisputable primary "
                    "source. The economy of language mirrors 'Please proceed governor' and invites the "
                    "moderator to verify the fact live."
                ),
                "two_track_note": (
                    "Primary-Source Anchor: when you hold the literal Track A receipt, point directly "
                    "to the record in three words and stop."
                ),
            },
            {
                "turn_index": 196,
                "speaker_role": "debate_moderator",
                "slice_substring": "It — it — it — he did in fact, sir. So let me — let me call it an act of terror",
                "move_family": "explicit_signpost",
                "canonical_job": "correction_or_reframe",
                "tactic_label": "Live Moderator Record Check",
                "predict_next_move": _predict(
                    "As moderator Candy Crowley holding the printed Rose Garden transcript, Obama just said 'Get the transcript.' What do you do?",
                    [
                        _choice(
                            "a",
                            "Ignore the factual dispute and call on the next town-hall questioner.",
                            False,
                            "Leaving a directly checkable transcript dispute hanging undermines the debate's factual floor.",
                        ),
                        _choice(
                            "b",
                            "Confirm the literal phrase on the record immediately ('he did in fact, sir') while reading from the transcript.",
                            True,
                            "Actual move: verifying the literal transcript phrase resolves Track A cleanly in real time.",
                        ),
                        _choice(
                            "c",
                            "Ask both candidates to submit written statements after the debate.",
                            False,
                            "Deferring verification misses the live accountability moment.",
                        ),
                    ],
                ),
                "breakdown_why_it_worked": (
                    "Crowley steps in with the printed transcript and verifies Track A ('he did in fact, "
                    "sir'). Even with live-broadcast stumbles, citing the verbatim phrase immediately "
                    "resolves the factual contest on the floor."
                ),
                "two_track_note": (
                    "Moderator Arbitration: confirms Track A (literal words spoken) directly from the "
                    "primary source."
                ),
            },
            {
                "turn_index": 198,
                "speaker_role": "debate_moderator",
                "move_family": "concession_pivot",
                "canonical_job": "qualification_or_boundary",
                "tactic_label": "Balanced Two-Track Clarification",
                "predict_next_move": _predict(
                    "Obama just asked you to repeat your confirmation louder ('Can you say that a little louder, Candy?'). As moderator, how do you preserve balance while staying accurate?",
                    [
                        _choice(
                            "a",
                            "Repeat only the 'act of terror' confirmation and cut Romney's mic.",
                            False,
                            "Repeating only half the record makes the moderator appear partisan.",
                        ),
                        _choice(
                            "b",
                            "Retract your transcript check to appease Romney.",
                            False,
                            "Retracting a verified fact destroys moderator credibility.",
                        ),
                        _choice(
                            "c",
                            "Re-confirm Track A ('He did call it an act of terror') AND explicitly validate Track B ('It did as well take two weeks... You are correct about that.').",
                            True,
                            "Actual move: separating both tracks restores fairness without compromising factual accuracy.",
                        ),
                    ],
                ),
                "breakdown_why_it_worked": (
                    "Crowley executes a live Two-Track clarification: she stands by the verified quote "
                    "(Track A) while immediately crediting Romney's broader two-week timeline point "
                    "(Track B: 'You are correct about that.')."
                ),
                "two_track_note": (
                    "Moderator Two-Track Balance: Track A = literal Rose Garden phrase; Track B = "
                    "two-week administration messaging on the video."
                ),
            },
            {
                "turn_index": 199,
                "speaker_role": "debate_candidate",
                "move_family": "contrast_reframe",
                "canonical_job": "correction_or_reframe",
                "tactic_label": "Live Two-Track Recovery Pivot",
                "predict_next_move": _predict(
                    "You just took a direct hit on Track A ('act of terror'), and the moderator just opened a narrow door on Track B. As Romney, how do you recover in one sentence?",
                    [
                        _choice(
                            "a",
                            "Argue with the moderator about whether the Rose Garden transcript is authentic.",
                            False,
                            "Fighting a live transcript check digs the hole deeper.",
                        ),
                        _choice(
                            "b",
                            "Seize the Track B lane immediately—re-anchoring to the administration's 'reaction to a video and was a spontaneous reaction' framing.",
                            True,
                            "Actual move: letting go of the lost Track A phrase and hammering the validated Track B substance salvages the exchange.",
                        ),
                        _choice(
                            "c",
                            "Apologize repeatedly and abandon the Benghazi critique altogether.",
                            False,
                            "Total retreat surrenders the substantive Track B point that the moderator just confirmed.",
                        ),
                    ],
                ),
                "breakdown_why_it_worked": (
                    "Instead of fighting the lost transcript point, Romney immediately pivots onto the "
                    "validated Track B lane ('reaction to a video and was a spontaneous reaction'), "
                    "prompting Crowley's two-word confirmation ('It did.') on the very next turn."
                ),
                "two_track_note": (
                    "Damage-Control Recovery: when you lose Track A live, stop fighting it instantly "
                    "and drive your message straight through the verified Track B opening."
                ),
            },
        ],
    },
    # ------------------------------------------------------------------
    # 6. Presidential Debate: 2020 Second Debate (Welker-Biden-Trump)
    # ------------------------------------------------------------------
    {
        "id": "mc-06-debate-2020-trump-biden",
        "title": "2020 Debate: Headline Compression, Record Follow-Up & Boundary Pivot",
        "subtitle": "Kristen Welker, Joe Biden & Donald Trump (Nashville Debate, Oct 22, 2020)",
        "portal": "cpd-debates",
        "source_id": "cpd-2020-presidential-2",
        "primary_engine": "frame_reality_control",
        "playbook_ids": ["three-step-frame-lock", "evasion-mirror-clock-reclaim"],
        "archetype_ids": ["executive_bottom_line_architect", "contrast_pivot_debater"],
        "executive_takeaway": (
            "Lead high-stakes openings with a three-word number headline; under moderator timeline "
            "pressure, concede an indefensible guarantee cleanly before pivoting to execution logistics."
        ),
        "non_fit_boundary": (
            "Do not open with a stark accountability indictment in collaborative stakeholder "
            "alignments where shared problem-solving matters more than electoral contrast."
        ),
        "beats": [
            {
                "turn_index": 3,
                "speaker_role": "debate_candidate",
                "slice_substring": (
                    "220,000 Americans dead. If you hear nothing else I say tonight, hear this. "
                    "Anyone who’s responsible for not taking control — in fact, not saying, I take "
                    "no responsibility, initially — anyone who is responsible for that many deaths "
                    "should not remain as President of the United States of America."
                ),
                "move_family": "compression_headline",
                "canonical_job": "opening",
                "tactic_label": "Three-Word Number Hook + Attention Signpost",
                "predict_next_move": _predict(
                    "As Biden opening your first 2-minute answer of the final debate on the pandemic, how do you seize the room in the first five seconds?",
                    [
                        _choice(
                            "a",
                            "Open with a three-word number headline ('220,000 Americans dead.'), add an attention signpost ('If you hear nothing else...'), and state one clear accountability thesis.",
                            True,
                            "Actual move: a stark three-word fact + attention cue + thesis locks the frame before any policy details begin.",
                        ),
                        _choice(
                            "b",
                            "Start by thanking the university, the commission, and the moderator for hosting.",
                            False,
                            "Throat-clearing pleasantries burn the highest-attention five seconds of the broadcast.",
                        ),
                        _choice(
                            "c",
                            "Begin with a five-point list of federal testing procurement reforms.",
                            False,
                            "Starting with administrative mechanics before establishing stakes loses audience attention.",
                        ),
                    ],
                ),
                "breakdown_why_it_worked": (
                    "Biden eliminates every word of throat-clearing and opens with a three-word factual "
                    "headline ('220,000 Americans dead.'), immediately followed by a predictive attention "
                    "anchor ('If you hear nothing else I say tonight, hear this.')."
                ),
                "two_track_note": (
                    "Opening Frame Lock: set the single scoreboard metric first (Track A: 220,000 deaths) "
                    "before laying out your forward plan (Track B)."
                ),
            },
            {
                "turn_index": 4,
                "speaker_role": "debate_moderator",
                "move_family": "question_hook",
                "canonical_job": "question",
                "tactic_label": "Claim-to-Commitment Binary Test",
                "predict_next_move": _predict(
                    "As moderator Kristen Welker, President Trump just claimed a vaccine is coming 'within weeks.' How do you test whether that is an aspiration or a binding commitment?",
                    [
                        _choice(
                            "a",
                            "Ask him how he feels about Biden's opening statement.",
                            False,
                            "Inviting a general reaction lets him dodge the specific timeline claim he just made.",
                        ),
                        _choice(
                            "b",
                            "Quote his exact claim ('within weeks') and test it with a four-word binary lock: 'Is that a guarantee?'",
                            True,
                            "Actual move: testing a sweeping promise with a crisp binary commitment question forces immediate calibration.",
                        ),
                        _choice(
                            "c",
                            "Move on to the next topic on economic relief.",
                            False,
                            "Skipping a live follow-up leaves an unchecked timeline claim hanging.",
                        ),
                    ],
                ),
                "breakdown_why_it_worked": (
                    "Welker briefly anchors to Trump's own words ('within weeks') and closes with four "
                    "surgical words: 'Is that a guarantee?' Short binary tests force a speaker to either "
                    "over-promise or calibrate honestly."
                ),
                "two_track_note": (
                    "Moderator Accountability Pin: forces separation between optimistic forecast "
                    "(Track B) and hard guarantee (Track A)."
                ),
            },
            {
                "turn_index": 5,
                "speaker_role": "debate_candidate",
                "move_family": "concession_pivot",
                "canonical_job": "qualification_or_boundary",
                "tactic_label": "Concede-the-Guarantee + Optimistic Pivot",
                "predict_next_move": _predict(
                    "Welker just asked 'Is that a guarantee?' on your 'within weeks' vaccine timeline. How do you avoid an indefensible over-promise while keeping forward momentum?",
                    [
                        _choice(
                            "a",
                            "Say 'Yes, I guarantee a vaccine in two weeks.'",
                            False,
                            "A hard guarantee on FDA clinical trials hands opponents a devastating broken promise.",
                        ),
                        _choice(
                            "b",
                            "Refuse to answer and attack the moderator for asking.",
                            False,
                            "Dodging a four-word question looks evasive when a clean calibration is available.",
                        ),
                        _choice(
                            "c",
                            "Concede cleanly in word one ('No, it's not a guarantee'), then pivot immediately to the year-end window and two companies in the pipeline.",
                            True,
                            "Actual move: conceding the untenable 'guarantee' word protects credibility while preserving the optimistic message.",
                        ),
                    ],
                ),
                "breakdown_why_it_worked": (
                    "Trump answers 'No, it's not a guarantee' right at the start—avoiding an unforced "
                    "factual trap—and immediately pivots to concrete momentum ('by the end of the year', "
                    "'two companies', 'distributed very quickly')."
                ),
                "two_track_note": (
                    "Two-Track Calibration: Track A concedes the hard 'guarantee' boundary in word one; "
                    "Track B maintains forward confidence on pipeline speed."
                ),
            },
            {
                "turn_index": 7,
                "speaker_role": "debate_candidate",
                "move_family": "explicit_signpost",
                "canonical_job": "example_or_case",
                "tactic_label": "Triadic Concrete Proof Naming",
                "predict_next_move": _predict(
                    "Welker just pressed for specifics: 'Can you tell us which companies?' How do you convert a vague claim ('two companies') into tangible credibility?",
                    [
                        _choice(
                            "a",
                            "Say 'I'm not allowed to name private companies on television.'",
                            False,
                            "Withholding well-known public trial leaders looks like bluffing.",
                        ),
                        _choice(
                            "b",
                            "Name three specific, recognizable vaccine makers in rhythmic triad (Johnson & Johnson, Moderna, Pfizer) plus international partners.",
                            True,
                            "Actual move: concrete proper nouns immediately ground an abstract timeline in verifiable reality.",
                        ),
                        _choice(
                            "c",
                            "Pivot back to criticizing Biden's 2009 H1N1 response.",
                            False,
                            "Dodging a simple 'which companies?' question signals you don't know the specifics.",
                        ),
                    ],
                ),
                "breakdown_why_it_worked": (
                    "Trump answers the specificity test directly with a rhythmic rule-of-three list "
                    "(Johnson and Johnson, Moderna, Pfizer). Concrete proper nouns convert abstract "
                    "reassurance into verifiable proof."
                ),
                "two_track_note": (
                    "Specificity Discipline: when asked for a concrete receipt on Track A, supply "
                    "named examples immediately before broadening to Track B."
                ),
            },
            {
                "turn_index": 8,
                "speaker_role": "debate_moderator",
                "move_family": "contrast_reframe",
                "canonical_job": "question",
                "tactic_label": "Internal-Contradiction Follow-Up",
                "predict_next_move": _predict(
                    "Trump just named three pharma companies and stuck to a fast timeline. As Welker, how do you test his timeline using the highest-credibility counterweight possible?",
                    [
                        _choice(
                            "a",
                            "Cite his own administration's officials ('well into 2021', 'distancing into 2022') and ask: 'Is your timeline realistic?'",
                            True,
                            "Actual move: contrasting a speaker against their own officials is far harder to dismiss as partisan bias.",
                        ),
                        _choice(
                            "b",
                            "Cite a partisan opponent's press release questioning the timeline.",
                            False,
                            "Citing political opponents lets the speaker dismiss the challenge as partisan.",
                        ),
                        _choice(
                            "c",
                            "Accept the list of companies and move on without testing distribution timing.",
                            False,
                            "Conflating initial approval with population-wide vaccination misses the real public-health question.",
                        ),
                    ],
                ),
                "breakdown_why_it_worked": (
                    "Welker executes a classic high-leverage follow-up: she contrasts Trump's claim "
                    "against 'Your own officials' (2021 vaccination, 2022 masks/distancing) and closes "
                    "with a four-word credibility test: 'Is your timeline realistic?'"
                ),
                "two_track_note": (
                    "Self-Contradiction Pin: juxtaposing a speaker's Track B optimism against their own "
                    "team's Track A forecast forces an explicit explanation of the gap."
                ),
            },
            {
                "turn_index": 9,
                "speaker_role": "debate_candidate",
                "slice_substring": (
                    "No, I think my timeline is going to be more accurate. I don’t know that they’re "
                    "counting on the military the way I do, but we have our generals lined up, one in "
                    "particular, that’s the head of logistics."
                ),
                "move_family": "contrast_reframe",
                "canonical_job": "correction_or_reframe",
                "tactic_label": "Mechanism-Differentiation Pivot",
                "predict_next_move": _predict(
                    "Welker just confronted you with your own officials' slower 2021–2022 timeline. How do you defend your faster estimate without calling your own scientists incompetent?",
                    [
                        _choice(
                            "a",
                            "Say your own officials are completely wrong and should be fired.",
                            False,
                            "Attacking your own public-health team undermines confidence in the vaccine rollout.",
                        ),
                        _choice(
                            "b",
                            "Retract your timeline and admit you misspoke.",
                            False,
                            "Abruptly retreating under pressure forfeits the leadership frame.",
                        ),
                        _choice(
                            "c",
                            "Explain the gap via a different execution mechanism: 'I don't know that they're counting on the military the way I do' and point to the logistics general.",
                            True,
                            "Actual move: attributing a forecast gap to a concrete operational variable (military logistics) reconciles the clash constructively.",
                        ),
                    ],
                ),
                "breakdown_why_it_worked": (
                    "Rather than attacking his officials personally, Trump bridges the contradiction by "
                    "introducing a concrete operational differentiator—military logistics leadership. "
                    "Explaining *why* two forecasts differ is far stronger than bare denial."
                ),
                "two_track_note": (
                    "Mechanism Reframe: Track A acknowledges the forecast divergence; Track B explains "
                    "the delta via a concrete operational lever (military logistics)."
                ),
            },
            {
                "turn_index": 10,
                "speaker_role": "debate_moderator",
                "move_family": "question_hook",
                "canonical_job": "question",
                "tactic_label": "Data-Anchored Action Pivot",
                "predict_next_move": _predict(
                    "As Welker turning back to Biden after the vaccine-timeline clash, how do you prevent a pure repeat of attacks and force a forward-looking leadership test?",
                    [
                        _choice(
                            "a",
                            "Ask Biden simply: 'Do you believe President Trump's timeline?'",
                            False,
                            "A bare yes/no reaction question invites recycled attacks rather than new substance.",
                        ),
                        _choice(
                            "b",
                            "Anchor to a concrete public-trust metric ('Just 40% of Americans...') and ask an execution question: 'What steps would you take to give Americans confidence?'",
                            True,
                            "Actual move: pairing a stark public-trust statistic with a 'what steps' prompt forces constructive policy clarity.",
                        ),
                        _choice(
                            "c",
                            "Switch completely to climate change before Biden can respond on vaccines.",
                            False,
                            "Cutting off the opponent's response on a central issue feels abrupt and unbalanced.",
                        ),
                    ],
                ),
                "breakdown_why_it_worked": (
                    "Welker pivots seamlessly from timeline speed to public adoption using one crisp "
                    "statistic ('Just 40% of Americans'). That reframes the debate from *when* a vaccine "
                    "arrives to *how* a leader earns trust."
                ),
                "two_track_note": (
                    "Moderator Frame Shift: moves the room from Track A (delivery date) to Track B "
                    "(public confidence and concrete governance steps)."
                ),
            },
        ],
    },
    # ------------------------------------------------------------------
    # 7. Landmark Speech: JFK at Rice University (1962)
    # ------------------------------------------------------------------
    {
        "id": "mc-07-speech-jfk-rice-moon",
        "title": "JFK at Rice University: Scale Analogy, Preemptive Reframe & Antithesis",
        "subtitle": "President John F. Kennedy (Rice Stadium, Houston, Sept 12, 1962)",
        "portal": "millercenter-speeches",
        "source_id": "jfk-1962-rice-moon",
        "primary_engine": "emotional_transport_elevation",
        "playbook_ids": ["metaphor-compression-anchor", "story-mirror-call-arc"],
        "archetype_ids": ["moral_elevation_orator", "benign_violation_calibrator"],
        "executive_takeaway": (
            "Earn warmth with brief self-deprecating humor, compress vast scale into a human-sized "
            "analogy, preempt skeptics with local identity, and seal the mission in crisp antithesis."
        ),
        "non_fit_boundary": (
            "Do not use sweeping historical-destiny elevation in routine operational status reviews "
            "or legal depositions where granular accuracy beats rhetorical lift."
        ),
        "beats": [
            {
                "turn_index": 1,
                "speaker_role": "keynote_orator",
                "move_family": "humor_callback",
                "canonical_job": "humor_or_rapport",
                "tactic_label": "Self-Deprecating Brevity Joke",
                "predict_next_move": _predict(
                    "You are JFK stepping up to speak in blistering Houston heat at a university stadium. How do you win the crowd in your very first sentence?",
                    [
                        _choice(
                            "a",
                            "Open with a 25-word self-deprecating nod to the host ('honorary visiting professor... my first lecture will be very brief').",
                            True,
                            "Actual move: warm, brief self-deprecation lowers status distance and earns instant goodwill.",
                        ),
                        _choice(
                            "b",
                            "Jump straight into NASA's $5.4 billion budget appropriation.",
                            False,
                            "Leading with appropriations before rapport makes a visionary speech feel like a budget hearing.",
                        ),
                        _choice(
                            "c",
                            "Scold critics in Congress who oppose the space program.",
                            False,
                            "Starting in defensive combat drains the celebratory energy of the stadium.",
                        ),
                    ],
                ),
                "breakdown_why_it_worked": (
                    "Kennedy uses a classic benign-violation opening: acknowledging his honorary academic "
                    "title while promising brevity ('my first lecture will be very brief'). It signals "
                    "respect for the audience's time and melts presidential formality in one sentence."
                ),
                "two_track_note": (
                    "Rapport-First Opening: earn emotional permission (Track A: warmth & brevity) "
                    "before asking for generational sacrifice (Track B: the Moon mission)."
                ),
            },
            {
                "turn_index": 3,
                "speaker_role": "keynote_orator",
                "move_family": "opening_orientation",
                "canonical_job": "opening",
                "tactic_label": "Triadic Place-Anchor + Paradox Hook",
                "predict_next_move": _predict(
                    "After the opening laugh, how do you elevate the room from a college stadium to a historic turning point?",
                    [
                        _choice(
                            "a",
                            "Read a list of Texas congressional delegation members.",
                            False,
                            "Routine roll-calls drop the energy you just built.",
                        ),
                        _choice(
                            "b",
                            "Anchor to college, city, and state in rising triad, then drop a memorable paradox: 'The greater our knowledge increases, the greater our ignorance unfolds.'",
                            True,
                            "Actual move: tying local pride to a timeless intellectual paradox lifts the audience into historic stakes.",
                        ),
                        _choice(
                            "c",
                            "Tell a long personal anecdote about your childhood.",
                            False,
                            "A slow personal detour delays the cosmic scale of the address.",
                        ),
                    ],
                ),
                "breakdown_why_it_worked": (
                    "Kennedy zooms out geometrically—college (knowledge), city (progress), state "
                    "(strength)—and then pairs three balanced contrasts (change/challenge, hope/fear, "
                    "knowledge/ignorance) culminating in an aphorism that sticks in memory."
                ),
                "two_track_note": (
                    "Elevation Bridge: connect concrete local identity (Track A: Rice/Houston/Texas) "
                    "to universal human stakes (Track B: expanding knowledge vs. unfolding ignorance)."
                ),
            },
            {
                "turn_index": 5,
                "speaker_role": "keynote_orator",
                "slice_substring": (
                    "No man can fully grasp how far and how fast we have come, but condense, if you "
                    "will, the 50,000 years of man's recorded history in a time span of but a "
                    "half-century. Stated in these terms, we know very little about the first 40 "
                    "years, except at the end of them advanced man had learned to use the skins of "
                    "animals to cover them."
                ),
                "move_family": "metaphor_analogy",
                "canonical_job": "definition_or_explanation",
                "tactic_label": "Scale-Compression Analogy",
                "predict_next_move": _predict(
                    "You need listeners to *feel* the exponential acceleration of modern science across 50,000 years. What mental model makes an incomprehensible timescale immediately intuitive?",
                    [
                        _choice(
                            "a",
                            "Cite decade-by-decade patent filings and R&D spending percentages.",
                            False,
                            "Raw statistics inform the intellect but fail to create felt acceleration.",
                        ),
                        _choice(
                            "b",
                            "Compress 50,000 years of human history into a single 50-year human lifespan.",
                            True,
                            "Actual move: mapping cosmic time onto a single human lifespan makes exponential speed viscerally obvious.",
                        ),
                        _choice(
                            "c",
                            "Assert simply that 'technology is moving faster than ever before.'",
                            False,
                            "A generic cliché has zero visual stickiness.",
                        ),
                    ],
                ),
                "breakdown_why_it_worked": (
                    "Human brains cannot intuitively feel 50,000 years, so Kennedy compresses it into "
                    "a 50-year life—where the first 40 years are spent just learning to wear animal "
                    "skins. Scale compression turns abstract acceleration into a vivid mental movie."
                ),
                "two_track_note": (
                    "Cognitive Compression: translate incomprehensible scale (Track A: 50,000 years) "
                    "into lived human intuition (Track B: a 50-year lifespan)."
                ),
            },
            {
                "turn_index": 6,
                "speaker_role": "keynote_orator",
                "move_family": "metaphor_analogy",
                "canonical_job": "example_or_case",
                "tactic_label": "Accelerating Timeline Climax",
                "predict_next_move": _predict(
                    "You've set up the 50-year compression analogy. How do you pay it off so the Moon mission feels like tonight's inevitable next step?",
                    [
                        _choice(
                            "a",
                            "Accelerate the cadence—'Last month' (electricity/airplanes), 'Only last week' (penicillin/nuclear power), 'before midnight tonight' (reaching Venus).",
                            True,
                            "Actual move: shrinking the time units (month -> week -> midnight tonight) creates unmistakable forward urgency.",
                        ),
                        _choice(
                            "b",
                            "Pause the analogy and explain the physics of liquid-fuel rockets.",
                            False,
                            "Breaking the analogy before its climax wastes the entire setup.",
                        ),
                        _choice(
                            "c",
                            "Warn listeners that technology also creates dangerous weapons.",
                            False,
                            "Introducing a tangent dampens the awe you just engineered.",
                        ),
                    ],
                ),
                "breakdown_why_it_worked": (
                    "Kennedy shrinks each time unit—last month, last week, before midnight tonight—"
                    "so the sentence rhythm itself mimics exponential acceleration. By the final clause, "
                    "space exploration feels not radical, but overdue."
                ),
                "two_track_note": (
                    "Cadence-Matches-Concept: shrinking time units (Track A: month/week/midnight) "
                    "makes the strategic conclusion (Track B: space is now) feel self-evident."
                ),
            },
            {
                "turn_index": 8,
                "speaker_role": "keynote_orator",
                "move_family": "concession_pivot",
                "canonical_job": "correction_or_reframe",
                "tactic_label": "Preemptive Skeptic Reframe",
                "predict_next_move": _predict(
                    "Skeptics are already thinking: 'This is moving too fast—why not wait and save the money?' How do you disarm that objection before it hardens?",
                    [
                        _choice(
                            "a",
                            "Dismiss skeptics as unpatriotic and short-sighted.",
                            False,
                            "Insulting cautious taxpayers alienates the very middle you need to persuade.",
                        ),
                        _choice(
                            "b",
                            "Validate the impulse ('it is not surprising that some would have us stay... to rest, to wait'), then contrast it with Houston, Texas, and American pioneer identity.",
                            True,
                            "Actual move: steelmanning the urge to wait makes the pioneer-identity contrast land with zero defensiveness.",
                        ),
                        _choice(
                            "c",
                            "Ignore the cost and caution objections entirely.",
                            False,
                            "Unaddressed objections linger silently in the audience's mind.",
                        ),
                    ],
                ),
                "breakdown_why_it_worked": (
                    "Kennedy preempts caution with calm empathy ('So it is not surprising...') before "
                    "anchoring the rebuttal in his listeners' deepest identity: Houston, Texas, and "
                    "the United States were built by those who moved forward, not those who waited."
                ),
                "two_track_note": (
                    "Preemptive Two-Track: Track A validates the human instinct to pause; Track B "
                    "reframes waiting as incompatible with the audience's own founding identity."
                ),
            },
            {
                "turn_index": 15,
                "speaker_role": "keynote_orator",
                "slice_substring": (
                    "We choose to go to the moon. We choose to go to the moon in this decade and do "
                    "the other things, not because they are easy, but because they are hard, because "
                    "that goal will serve to organize and measure the best of our energies and skills"
                ),
                "move_family": "contrast_reframe",
                "canonical_job": "persuasion_or_advocacy",
                "tactic_label": "Iconic Antithesis Reframe",
                "predict_next_move": _predict(
                    "You have just asked the skeptics' own questions ('Why climb the highest mountain? Why does Rice play Texas?'). How do you turn the Moon's *difficulty* from a liability into your strongest selling point?",
                    [
                        _choice(
                            "a",
                            "Reassure the crowd that landing on the Moon will actually be easier and cheaper than critics think.",
                            False,
                            "Minimizing difficulty is both unbelievable and uninspiring.",
                        ),
                        _choice(
                            "b",
                            "Invert the objection outright with crisp antithesis: 'not because they are easy, but because they are hard'—framing difficulty itself as the organizing engine.",
                            True,
                            "Actual move: flipping the biggest objection (hardness) into the core reason transforms fear into pride.",
                        ),
                        _choice(
                            "c",
                            "Promise that NASA will cancel the program if costs rise.",
                            False,
                            "Hedging at the climax collapses the entire emotional arc.",
                        ),
                    ],
                ),
                "breakdown_why_it_worked": (
                    "One of the most famous reframes in rhetorical history: Kennedy takes the strongest "
                    "argument against the mission (it is impossibly hard) and flips it into the mission's "
                    "purpose via tight antithesis ('not because they are easy, but because they are hard')."
                ),
                "two_track_note": (
                    "Objection Inversion: Track A embraces the critic's premise (it is hard); Track B "
                    "redefines difficulty as the exact test that organizes excellence."
                ),
            },
            {
                "turn_index": 19,
                "speaker_role": "keynote_orator",
                "move_family": "story_scene_entry",
                "canonical_job": "example_or_case",
                "tactic_label": "Local-Stadium Precision Analogy",
                "predict_next_move": _predict(
                    "After the soaring 'because they are hard' climax, how do you prove this isn't empty poetry—that American engineering is already achieving the impossible?",
                    [
                        _choice(
                            "a",
                            "Cite Mariner's real-time precision and map it right onto the grass beneath their feet: firing from Cape Canaveral and dropping it 'in this stadium between the 40-yard lines.'",
                            True,
                            "Actual move: translating orbital guidance accuracy into the exact stadium where listeners sit makes technical proof unforgettable.",
                        ),
                        _choice(
                            "b",
                            "Quote the angular tolerance of Mariner's trajectory in milliradians.",
                            False,
                            "Raw engineering units lose 99% of a stadium audience.",
                        ),
                        _choice(
                            "c",
                            "Repeat 'we choose to go to the moon' three more times.",
                            False,
                            "Inspiration without concrete proof leaves skeptics wondering if the plan is real.",
                        ),
                    ],
                ),
                "breakdown_why_it_worked": (
                    "Kennedy grounds lofty vision in immediate engineering proof (the Mariner spacecraft) "
                    "and translates orbital precision into the physical space the audience is staring at "
                    "('between the 40-yard lines'). Vision + concrete local proof seals persuasion."
                ),
                "two_track_note": (
                    "Vision-to-Proof Anchor: pair high-altitude aspiration (Track B) with a concrete, "
                    "physically visible proof point (Track A: between the 40-yard lines)."
                ),
            },
        ],
    },
    # ------------------------------------------------------------------
    # 8. Landmark Speech: LBJ Voting Rights Address (1965)
    # ------------------------------------------------------------------
    {
        "id": "mc-08-speech-lbj-voting-rights",
        "title": "LBJ's 'We Shall Overcome': Inclusive Identity & Anaphora Cadence",
        "subtitle": "President Lyndon B. Johnson (Joint Session of Congress, March 15, 1965)",
        "portal": "millercenter-speeches",
        "source_id": "lbj-1965-voting-rights",
        "primary_engine": "emotional_transport_elevation",
        "playbook_ids": ["anaphora-quiet-drop-close", "story-mirror-call-arc"],
        "archetype_ids": ["moral_elevation_orator", "scene_first_storyteller"],
        "executive_takeaway": (
            "Pair an urgent, specific call to action with an inclusive identity expansion ('Their "
            "cause must be our cause too'), earned personal vulnerability, and rhythmic anaphora."
        ),
        "non_fit_boundary": (
            "Do not use high-cadence moral anaphora for minor internal policy tweaks; emotional "
            "elevation must match genuine moral stakes or it rings hollow."
        ),
        "beats": [
            {
                "turn_index": 42,
                "speaker_role": "keynote_orator",
                "move_family": "audience_call",
                "canonical_job": "call_to_action_or_audience_role",
                "tactic_label": "Urgency Closure Against Delay",
                "predict_next_move": _predict(
                    "You are LBJ addressing Congress eight days after Bloody Sunday in Selma. Opponents want to stall the bill in committee for months. How do you close the delay exit?",
                    [
                        _choice(
                            "a",
                            "Suggest Congress take whatever time it needs over the next year to study the issue.",
                            False,
                            "Inviting study kills legislative urgency after a national moral shock.",
                        ),
                        _choice(
                            "b",
                            "Contrast an 8-month procedural delay against a hundred-year wait: 'We have already waited a hundred years and more, and the time for waiting is gone.'",
                            True,
                            "Actual move: juxtaposing '8 months' against 'a hundred years' exposes procedural delay as morally indefensible.",
                        ),
                        _choice(
                            "c",
                            "Threaten to veto unrelated highway bills if Congress doesn't act.",
                            False,
                            "Transactional threats shrink a historic civil-rights moment into routine horse-trading.",
                        ),
                    ],
                ),
                "breakdown_why_it_worked": (
                    "Johnson stacks escalating modal verbs ('we ought not and we cannot and we must not') "
                    "and collapses the argument for delay with a stark time contrast: eight more months "
                    "on top of a hundred years already waited."
                ),
                "two_track_note": (
                    "Urgency Frame: Track A names the concrete legislative deadline (no 8-month stall); "
                    "Track B anchors it in a century-long moral debt."
                ),
            },
            {
                "turn_index": 43,
                "speaker_role": "keynote_orator",
                "slice_substring": (
                    "So I ask you to join me in working long hours—nights and weekends, if "
                    "necessary—to pass this bill. And I don't make that request lightly. For from "
                    "the window where I sit with the problems of our country I recognize that "
                    "outside this chamber is the outraged conscience of a nation, the grave concern "
                    "of many nations, and the harsh judgment of history on our acts."
                ),
                "move_family": "audience_call",
                "canonical_job": "call_to_action_or_audience_role",
                "tactic_label": "Concrete Ask + Expanding Witness Triad",
                "predict_next_move": _predict(
                    "You've closed the excuse for delay. How do you translate moral urgency into an immediate behavioral commitment from lawmakers in the chamber?",
                    [
                        _choice(
                            "a",
                            "Make a concrete shared-sacrifice ask ('join me in working long hours—nights and weekends'), then zoom out across three rings of witnesses: nation, world, and history.",
                            True,
                            "Actual move: a tangible behavioral ask backed by escalating witnesses turns applause into action.",
                        ),
                        _choice(
                            "b",
                            "Tell Congress to 'do the right thing' without specifying any schedule.",
                            False,
                            "Vague exhortations are easy to applaud and easy to ignore the next morning.",
                        ),
                        _choice(
                            "c",
                            "Read the section-by-section legal text of the Voting Rights Act.",
                            False,
                            "Technical drafting details belong in committee, not at the emotional crescendo.",
                        ),
                    ],
                ),
                "breakdown_why_it_worked": (
                    "Johnson pairs a remarkably concrete physical ask ('nights and weekends') with a "
                    "rising triad of accountability: 'the outraged conscience of a nation,' 'the grave "
                    "concern of many nations,' and 'the harsh judgment of history.'"
                ),
                "two_track_note": (
                    "Action + Horizon: Track A specifies the immediate concrete behavior (nights and "
                    "weekends); Track B widens the moral horizon to history's judgment."
                ),
            },
            {
                "turn_index": 45,
                "speaker_role": "keynote_orator",
                "move_family": "value_elevation",
                "canonical_job": "reflection_or_value_frame",
                "tactic_label": "Inclusive Identity Expansion + Movement Anthem",
                "predict_next_move": _predict(
                    "You just described the civil-rights movement in Selma. How do you prevent lawmakers from viewing it as 'someone else's cause' and bind the entire nation to it?",
                    [
                        _choice(
                            "a",
                            "Frame the bill as a favor Congress is doing for protesters in Alabama.",
                            False,
                            "Charity framing keeps an 'us vs. them' wall intact.",
                        ),
                        _choice(
                            "b",
                            "Collapse 'their' into 'our' ('Their cause must be our cause too... really it is all of us') and adopt the movement's own anthem: 'And we shall overcome.'",
                            True,
                            "Actual move: expanding the moral 'we' and speaking the movement's exact words unites the presidency with the marchers.",
                        ),
                        _choice(
                            "c",
                            "Promise that passing this bill will immediately end all protests.",
                            False,
                            "Over-promising quietude misreads the depth of the moral movement.",
                        ),
                    ],
                ),
                "breakdown_why_it_worked": (
                    "In three short sentences, Johnson dissolves the boundary between 'their cause' and "
                    "'our cause,' then drops the four-word quiet bomb—'And we shall overcome.'—adopting "
                    "the civil-rights movement's own refrain from the presidential rostrum."
                ),
                "two_track_note": (
                    "Identity Elevation: shifts listeners from Track A ('their' regional problem) to "
                    "Track B ('our' shared American identity)."
                ),
            },
            {
                "turn_index": 46,
                "speaker_role": "keynote_orator",
                "move_family": "story_scene_entry",
                "canonical_job": "story_or_personal_experience",
                "tactic_label": "Earned Insider Vulnerability",
                "predict_next_move": _predict(
                    "You just spoke 'And we shall overcome' to a chamber containing powerful Southern segregationists. How do you prevent them from dismissing you as a lecturing outsider?",
                    [
                        _choice(
                            "a",
                            "Mock Southern senators for being on the wrong side of history.",
                            False,
                            "Humiliating the audience you need to persuade hardens resistance.",
                        ),
                        _choice(
                            "b",
                            "Claim that changing racial attitudes will be quick and painless.",
                            False,
                            "Denying the difficulty sounds naive to people living inside the conflict.",
                        ),
                        _choice(
                            "c",
                            "Anchor in your own lived roots ('As a man whose roots go deeply into Southern soil') and acknowledge openly how agonizing and difficult attitude change is.",
                            True,
                            "Actual move: insider identity + honest acknowledgment of difficulty builds rare moral authority.",
                        ),
                    ],
                ),
                "breakdown_why_it_worked": (
                    "Johnson uses his own Texas roots as a credibility bridge ('roots go deeply into "
                    "Southern soil') and validates the real emotional difficulty ('how agonizing racial "
                    "feelings are'). Insider empathy makes his subsequent moral indictment unanswerable."
                ),
                "two_track_note": (
                    "Credibility Bridge: Track A honors lived Southern difficulty; Track B refuses to "
                    "let difficulty justify continued denial of rights."
                ),
            },
            {
                "turn_index": 47,
                "speaker_role": "keynote_orator",
                "move_family": "contrast_reframe",
                "canonical_job": "callback_or_repetition",
                "tactic_label": "Anaphora Beat 1 + Quiet Drop",
                "predict_next_move": _predict(
                    "Having acknowledged how difficult change is, how do you pivot back to an unmistakable moral verdict without shouting?",
                    [
                        _choice(
                            "a",
                            "Launch a stark rhythmic contrast ('But a century has passed, more than a hundred years, since the Negro was freed.') followed by a flat, devastating quiet drop ('And he is not fully free tonight.').",
                            True,
                            "Actual move: a rhythmic drumbeat paired with a quiet, plain-spoken verdict hits harder than volume.",
                        ),
                        _choice(
                            "b",
                            "Cite a complex table of county-by-county voter registration percentages.",
                            False,
                            "Switching to statistical tables breaks the emotional stillness you just created.",
                        ),
                        _choice(
                            "c",
                            "End the speech right after acknowledging Southern difficulty.",
                            False,
                            "Stopping on empathy without returning to the moral gap leaves the argument unfinished.",
                        ),
                    ],
                ),
                "breakdown_why_it_worked": (
                    "Johnson initiates his famous 'A century has passed' anaphora and lands each beat "
                    "with a stark, plain-spoken contrast ('And he is not fully free tonight.'). The "
                    "word 'tonight' pulls a 100-year history into the immediate present."
                ),
                "two_track_note": (
                    "Anaphora + Quiet Drop: pairs historical promise (Track A: freed a century ago) "
                    "against present reality (Track B: not fully free tonight)."
                ),
            },
            {
                "turn_index": 48,
                "speaker_role": "keynote_orator",
                "move_family": "value_elevation",
                "canonical_job": "credit_or_acknowledgment",
                "tactic_label": "Bipartisan Founder Anchor + Fact Contrast",
                "predict_next_move": _predict(
                    "You are a Democratic president asking a bipartisan Congress for historic legislation. How do you elevate the bill above party lines?",
                    [
                        _choice(
                            "a",
                            "Claim credit exclusively for your own party's civil-rights leadership.",
                            False,
                            "Partisan credit-claiming invites immediate tribal resistance.",
                        ),
                        _choice(
                            "b",
                            "Honor Abraham Lincoln explicitly as 'a great President of another party,' then sharpen the gap: 'emancipation is a proclamation and not a fact.'",
                            True,
                            "Actual move: crediting the opposing party's greatest icon disarms partisanship while sharpening the unfinished-business contrast.",
                        ),
                        _choice(
                            "c",
                            "Avoid mentioning history and focus solely on the 1966 midterm elections.",
                            False,
                            "Electoral framing diminishes the constitutional gravity of the speech.",
                        ),
                    ],
                ),
                "breakdown_why_it_worked": (
                    "Praising Lincoln as 'a great President of another party' invites Republicans into "
                    "co-ownership of the bill. Then the nine-word antithesis—'emancipation is a "
                    "proclamation and not a fact'—crystallizes why a statute is required."
                ),
                "two_track_note": (
                    "Bipartisan Bridge: Track A honors cross-party heritage (Lincoln); Track B exposes "
                    "the gap between paper proclamation and lived fact."
                ),
            },
            {
                "turn_index": 51,
                "speaker_role": "keynote_orator",
                "move_family": "value_elevation",
                "canonical_job": "closing",
                "tactic_label": "Inevitable Moral Horizon Close",
                "predict_next_move": _predict(
                    "After hammering 'A century has passed' three times, how do you lift the room out of indictment into shared hope and resolve?",
                    [
                        _choice(
                            "a",
                            "End on a dark warning that the country is doomed to permanent division.",
                            False,
                            "Closing on despair drains the resolve needed to pass hard legislation.",
                        ),
                        _choice(
                            "b",
                            "Close with an administrative reminder about Tuesday's committee markup.",
                            False,
                            "Ending a historic address on scheduling minutiae flattens the climax.",
                        ),
                        _choice(
                            "c",
                            "Declare inevitability ('The time of justice has now come... no force can hold it back') and close on universal benefit ('brighten the lives of every American').",
                            True,
                            "Actual move: pairing moral inevitability with universal benefit leaves every listener invited into the victory.",
                        ),
                    ],
                ),
                "breakdown_why_it_worked": (
                    "Johnson resolves the tension of the anaphora with calm moral certainty ('The time "
                    "of justice has now come') and widens the payoff to 'every American.' Great closings "
                    "convert moral indictment into shared liberation."
                ),
                "two_track_note": (
                    "Universal Resolution: lifts the audience from zero-sum conflict (Track A) to "
                    "positive-sum national renewal (Track B: 'every American')."
                ),
            },
        ],
    },
]


def load_promotion_status() -> tuple[int, int, set[str]]:
    data = json.loads(PROMOTION_STATUS_PATH.read_text(encoding="utf-8"))
    summary = data.get("summary", {})
    promoted_jobs = int(summary.get("promoted_jobs", -1))
    total_jobs = int(summary.get("total_jobs", -1))
    canonical_jobs = {j["canonical_job"] for j in data.get("jobs", [])}
    if promoted_jobs != 0:
        raise RuntimeError(
            f"Epistemic guardrail violation: promotion-status.json has promoted_jobs={promoted_jobs}, expected 0"
        )
    if total_jobs != 18 or len(canonical_jobs) != 18:
        raise RuntimeError(
            f"Expected 18 canonical jobs in promotion-status.json, got summary={total_jobs}, jobs={len(canonical_jobs)}"
        )
    return promoted_jobs, total_jobs, canonical_jobs


def load_portal_manifest_index(portal: str) -> dict[str, dict[str, Any]]:
    manifest_path = PORTALS_DIR / portal / "portal-manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    items = manifest.get("items") or manifest.get("records") or manifest.get("transcripts") or []
    return {item["id"]: item for item in items if isinstance(item, dict) and "id" in item}


def map_turns_to_clean_offsets(
    raw_text: str, turns: list[dict[str, Any]]
) -> dict[int, tuple[int, int, dict[str, Any]]]:
    """Deterministically align every turn in turns/<id>.json to its exact byte span in clean/<id>.txt."""
    cursor = 0
    spans: dict[int, tuple[int, int, dict[str, Any]]] = {}
    for turn in turns:
        t_idx = int(turn["turn_index"])
        speaker = str(turn["speaker"])
        text = str(turn["text"])
        prefix = f"{speaker}: "
        target = prefix + text
        pos = raw_text.find(target, cursor)
        if pos == -1:
            # Fallback: locate text directly from cursor if speaker header differs
            pos_text = raw_text.find(text, cursor)
            if pos_text == -1:
                raise RuntimeError(
                    f"Could not sequentially anchor turn_index={t_idx} ({speaker}) from cursor={cursor}"
                )
            text_start = pos_text
        else:
            text_start = pos + len(prefix)
        text_end = text_start + len(text)
        if raw_text[text_start:text_end] != text:
            raise RuntimeError(f"Offset mismatch for turn_index={t_idx}: slice != turn text")
        spans[t_idx] = (text_start, text_end, turn)
        cursor = text_end
    return spans


def build_payload() -> dict[str, Any]:
    promoted_jobs, total_jobs, canonical_jobs = load_promotion_status()
    manifests_by_portal = {p: load_portal_manifest_index(p) for p in PORTAL_ARENA_META}

    masterclasses: list[dict[str, Any]] = []
    portal_counts: dict[str, dict[str, Any]] = {}

    for mc_idx, spec in enumerate(MASTERCLASS_SPECS, start=1):
        portal = spec["portal"]
        source_id = spec["source_id"]
        arena, arena_label = PORTAL_ARENA_META[portal]
        meta = manifests_by_portal[portal].get(source_id)
        if not meta:
            raise RuntimeError(f"Source ID {source_id} not found in {portal}/portal-manifest.json")

        source_file_rel = f"raw-material/portals/{portal}/clean/{source_id}.txt"
        turns_file_rel = f"raw-material/portals/{portal}/turns/{source_id}.json"
        raw_text = (REPO_ROOT / source_file_rel).read_text(encoding="utf-8")
        turns = json.loads((REPO_ROOT / turns_file_rel).read_text(encoding="utf-8"))
        turn_spans = map_turns_to_clean_offsets(raw_text, turns)

        mc_prefix = f"mc-{mc_idx:02d}"
        beats_out: list[dict[str, Any]] = []
        mc_jobs_seen: list[str] = []

        for b_num, b_spec in enumerate(spec["beats"], start=1):
            t_idx = int(b_spec["turn_index"])
            if t_idx not in turn_spans:
                raise RuntimeError(f"{source_id}: turn_index={t_idx} not found in turns JSON")
            text_start, text_end, turn_obj = turn_spans[t_idx]
            turn_text = raw_text[text_start:text_end]

            slice_sub = b_spec.get("slice_substring")
            if slice_sub is not None:
                rel = turn_text.find(slice_sub)
                if rel == -1:
                    raise RuntimeError(
                        f"{source_id} turn {t_idx}: slice_substring not found verbatim in turn text"
                    )
                char_start = text_start + rel
                char_end = char_start + len(slice_sub)
            else:
                char_start = text_start
                char_end = text_end

            quote = raw_text[char_start:char_end]
            line_start = raw_text.count("\n", 0, char_start) + 1
            line_end = raw_text.count("\n", 0, char_end) + 1

            move_family = b_spec["move_family"]
            canonical_job = b_spec["canonical_job"]
            if canonical_job not in mc_jobs_seen:
                mc_jobs_seen.append(canonical_job)

            beats_out.append(
                {
                    "beat_id": f"{mc_prefix}-b{b_num:02d}",
                    "beat_number": b_num,
                    "turn_index": t_idx,
                    "speaker": str(turn_obj["speaker"]),
                    "speaker_role": b_spec["speaker_role"],
                    "start_seconds": turn_obj.get("start_seconds"),
                    "end_seconds": turn_obj.get("end_seconds"),
                    "char_start": char_start,
                    "char_end": char_end,
                    "line_start": line_start,
                    "line_end": line_end,
                    "verification_mode": "exact_literal",
                    "disk_verified": True,
                    "quote": quote,
                    "word_count": len(quote.split()),
                    "move_family": move_family,
                    "move_label": MOVE_FAMILY_LABELS[move_family],
                    "canonical_job": canonical_job,
                    "tactic_label": b_spec["tactic_label"],
                    "predict_next_move": b_spec["predict_next_move"],
                    "breakdown_why_it_worked": b_spec["breakdown_why_it_worked"],
                    "two_track_note": b_spec["two_track_note"],
                    "epistemic_status": "provisional",
                }
            )

        mc_obj = {
            "id": spec["id"],
            "title": spec["title"],
            "subtitle": spec["subtitle"],
            "portal": portal,
            "arena": arena,
            "arena_label": arena_label,
            "source_id": source_id,
            "source_title": meta.get("title", source_id),
            "source_url": meta.get("source_url") or meta.get("url") or "",
            "source_file": source_file_rel,
            "turns_file": turns_file_rel,
            "epistemic_status": "provisional",
            "promoted_jobs": promoted_jobs,
            "primary_engine": spec["primary_engine"],
            "playbook_ids": spec["playbook_ids"],
            "archetype_ids": spec["archetype_ids"],
            "canonical_jobs": mc_jobs_seen,
            "executive_takeaway": spec["executive_takeaway"],
            "non_fit_boundary": spec["non_fit_boundary"],
            "beat_count": len(beats_out),
            "beats": beats_out,
        }
        masterclasses.append(mc_obj)

        p_entry = portal_counts.setdefault(
            portal,
            {
                "portal": portal,
                "arena": arena,
                "arena_label": arena_label,
                "masterclasses": 0,
                "beats": 0,
                "disk_verified_beats": 0,
            },
        )
        p_entry["masterclasses"] += 1
        p_entry["beats"] += len(beats_out)
        p_entry["disk_verified_beats"] += sum(1 for b in beats_out if b["disk_verified"])

    total_beats = sum(m["beat_count"] for m in masterclasses)
    disk_verified_beats = sum(
        1 for m in masterclasses for b in m["beats"] if b["disk_verified"]
    )
    ratio = round(disk_verified_beats / total_beats, 6) if total_beats else 0.0

    payload: dict[str, Any] = {
        "schema_version": "1.0",
        "generated_at": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
        "epistemic_status": "provisional",
        "promoted_jobs": promoted_jobs,
        "total_jobs": total_jobs,
        "claim_boundary": CLAIM_BOUNDARY,
        "totals": {
            "total_masterclasses": len(masterclasses),
            "masterclasses": len(masterclasses),
            "total_beats": total_beats,
            "disk_verified_beats": disk_verified_beats,
            "disk_verified_pct": round(ratio * 100.0, 2),
            "disk_verified_ratio": ratio,
            "portals_covered": len(portal_counts),
            "arenas_covered": len({m["arena"] for m in masterclasses}),
        },
        "by_portal": list(portal_counts.values()),
        "masterclasses": masterclasses,
    }

    verify_masterclasses_on_disk(payload, REPO_ROOT, canonical_jobs)
    return payload


def verify_masterclasses_on_disk(
    payload: dict[str, Any],
    repo_root: Path = REPO_ROOT,
    canonical_jobs: set[str] | None = None,
) -> None:
    """Fail-closed pre-write gate verifying 100% exact_literal disk integrity and contract invariants."""
    if canonical_jobs is None:
        _, _, canonical_jobs = load_promotion_status()

    if payload.get("schema_version") != "1.0":
        raise AssertionError(f"Expected schema_version '1.0', got {payload.get('schema_version')!r}")
    if payload.get("epistemic_status") != "provisional":
        raise AssertionError("Top-level epistemic_status must be 'provisional'")
    if payload.get("promoted_jobs") != 0:
        raise AssertionError(f"Top-level promoted_jobs must be 0, got {payload.get('promoted_jobs')}")
    if payload.get("total_jobs") != 18:
        raise AssertionError(f"Top-level total_jobs must be 18, got {payload.get('total_jobs')}")

    masterclasses = payload.get("masterclasses", [])
    if len(masterclasses) != 8:
        raise AssertionError(f"Expected exactly 8 masterclasses, got {len(masterclasses)}")

    totals = payload.get("totals", {})
    if totals.get("total_masterclasses") != 8 or totals.get("masterclasses") != 8:
        raise AssertionError("totals.total_masterclasses and totals.masterclasses must both be 8")
    if totals.get("disk_verified_ratio") != 1.0 or totals.get("disk_verified_pct") != 100.0:
        raise AssertionError("disk_verified_ratio must be 1.0 and disk_verified_pct must be 100.0")
    if totals.get("portals_covered") != 4 or totals.get("arenas_covered") != 4:
        raise AssertionError("Expected 4 portals_covered and 4 arenas_covered")

    portal_tally: dict[str, int] = {}
    seen_mc_ids: set[str] = set()
    seen_beat_ids: set[str] = set()
    total_beats_checked = 0

    for mc in masterclasses:
        mc_id = mc["id"]
        if mc_id in seen_mc_ids:
            raise AssertionError(f"Duplicate masterclass id: {mc_id}")
        seen_mc_ids.add(mc_id)

        portal = mc["portal"]
        portal_tally[portal] = portal_tally.get(portal, 0) + 1
        if portal == "govinfo-congress" and "shrg" not in mc["source_id"]:
            raise AssertionError(
                f"GovInfo masterclass {mc_id} must be a Senate hearing (shrg), got {mc['source_id']}"
            )
        if mc.get("epistemic_status") != "provisional" or mc.get("promoted_jobs") != 0:
            raise AssertionError(f"Masterclass {mc_id} violates provisional/0-promoted guardrail")

        src_path = repo_root / mc["source_file"]
        turns_path = repo_root / mc["turns_file"]
        if not src_path.is_file():
            raise AssertionError(f"Missing source_file on disk: {mc['source_file']}")
        if not turns_path.is_file():
            raise AssertionError(f"Missing turns_file on disk: {mc['turns_file']}")
        raw_text = src_path.read_text(encoding="utf-8")

        beats = mc.get("beats", [])
        if not (6 <= len(beats) <= 8):
            raise AssertionError(f"Masterclass {mc_id} must have 6-8 beats, got {len(beats)}")
        if mc.get("beat_count") != len(beats):
            raise AssertionError(f"Masterclass {mc_id} beat_count mismatch")

        prev_char_end = -1
        for expected_num, beat in enumerate(beats, start=1):
            bid = beat["beat_id"]
            if bid in seen_beat_ids:
                raise AssertionError(f"Duplicate beat_id: {bid}")
            seen_beat_ids.add(bid)

            if beat["beat_number"] != expected_num:
                raise AssertionError(f"{bid}: beat_number {beat['beat_number']} != {expected_num}")
            if beat["verification_mode"] != "exact_literal":
                raise AssertionError(f"{bid}: verification_mode must be 'exact_literal'")
            if beat["disk_verified"] is not True:
                raise AssertionError(f"{bid}: disk_verified must be True")
            if beat["epistemic_status"] != "provisional":
                raise AssertionError(f"{bid}: epistemic_status must be 'provisional'")

            c0, c1 = int(beat["char_start"]), int(beat["char_end"])
            if not (0 <= c0 < c1 <= len(raw_text)):
                raise AssertionError(f"{bid}: invalid char offsets [{c0}:{c1}]")
            if c0 < prev_char_end:
                raise AssertionError(
                    f"{bid}: beats must be sequentially ordered (char_start {c0} < prev char_end {prev_char_end})"
                )
            prev_char_end = c1

            actual_slice = raw_text[c0:c1]
            if actual_slice != beat["quote"]:
                raise AssertionError(
                    f"{bid}: byte-for-byte mismatch between raw_text[{c0}:{c1}] and beat['quote']"
                )
            if FORBIDDEN_ARTIFACT_RE.search(beat["quote"]):
                raise AssertionError(f"{bid}: forbidden artifact found in quote: {beat['quote']!r}")
            if beat["word_count"] != len(beat["quote"].split()):
                raise AssertionError(f"{bid}: word_count mismatch")

            mf = beat["move_family"]
            if mf not in MOVE_FAMILY_LABELS:
                raise AssertionError(f"{bid}: unknown move_family {mf!r}")
            if beat["move_label"] != MOVE_FAMILY_LABELS[mf]:
                raise AssertionError(f"{bid}: move_label mismatch for {mf!r}")
            if beat["canonical_job"] not in canonical_jobs:
                raise AssertionError(f"{bid}: unknown canonical_job {beat['canonical_job']!r}")

            pnm = beat.get("predict_next_move", {})
            choices = pnm.get("choices", [])
            if not (3 <= len(choices) <= 4):
                raise AssertionError(f"{bid}: predict_next_move must have 3-4 choices")
            actual_choices = [c["id"] for c in choices if c.get("is_actual") is True]
            if len(actual_choices) != 1 or pnm.get("actual_choice_id") != actual_choices[0]:
                raise AssertionError(f"{bid}: predict_next_move actual_choice_id mismatch")
            if len({c["id"] for c in choices}) != len(choices):
                raise AssertionError(f"{bid}: duplicate choice IDs in predict_next_move")
            if not beat.get("breakdown_why_it_worked") or not beat.get("two_track_note"):
                raise AssertionError(f"{bid}: missing breakdown_why_it_worked or two_track_note")

            total_beats_checked += 1

    if total_beats_checked < 48:
        raise AssertionError(f"Expected >= 48 total beats, got {total_beats_checked}")
    if totals.get("total_beats") != total_beats_checked or totals.get("disk_verified_beats") != total_beats_checked:
        raise AssertionError("totals beat counts mismatch verified total")
    for p in PORTAL_ARENA_META:
        if portal_tally.get(p) != 2:
            raise AssertionError(f"Expected exactly 2 masterclasses for portal {p}, got {portal_tally.get(p)}")


def render_markdown(payload: dict[str, Any]) -> str:
    totals = payload["totals"]
    lines: list[str] = [
        "# Primary-Source Masterclass Case Studies (8 Multi-Turn Beat-Annotated Breakdowns)",
        "",
        "> **Epistemic Status: `provisional` (`0/18` canonical communication jobs promoted).** "
        "All 8 masterclasses and all tactical annotations remain provisional until independent human "
        "reviewer, learner pilot, and blinded listener outcome gates close (see `analysis/promotion-status.json`).",
        "",
        "For the move-first speaking taxonomy and evidence spine, start with "
        "[analysis/transcript-backed-concrete-speaking-approaches.md](transcript-backed-concrete-speaking-approaches.md).",
        "",
        "## Corpus & Verification Summary",
        "",
        f"- **Masterclasses:** {totals['total_masterclasses']} (2 per primary portal across {totals['portals_covered']} portals / {totals['arenas_covered']} arenas)",
        f"- **Annotated Beats:** {totals['total_beats']} (`{totals['disk_verified_beats']}/{totals['total_beats']}` = **{totals['disk_verified_pct']:.1f}%** `exact_literal` disk-verified)",
        "- **Builder:** `scripts/build_masterclass_case_studies.py`",
        "- **Structured JSON:** `analysis/masterclass-case-studies.json`",
        f"- **Claim Boundary:** {payload['claim_boundary']}",
        "",
        "| Portal | Arena | Masterclasses | Verified Beats |",
        "|---|---|---:|---:|",
    ]
    for p in payload["by_portal"]:
        lines.append(
            f"| `{p['portal']}` | {p['arena_label']} | {p['masterclasses']} | {p['disk_verified_beats']}/{p['beats']} |"
        )
    lines.append("")

    for idx, mc in enumerate(payload["masterclasses"], start=1):
        lines.extend(
            [
                f"## {idx}. {mc['title']}",
                "",
                f"- **ID:** `{mc['id']}` | **Portal:** `{mc['portal']}` ({mc['arena_label']}) | **Status:** `{mc['epistemic_status']}` (`0/18` promoted)",
                f"- **Exchange:** {mc['subtitle']}",
                f"- **Primary Source:** `{mc['source_file']}` (turns: `{mc['turns_file']}`)",
                f"- **Executive Takeaway:** {mc['executive_takeaway']}",
                f"- **Non-Fit Boundary:** {mc['non_fit_boundary']}",
                "",
            ]
        )
        for beat in mc["beats"]:
            pnm = beat["predict_next_move"]
            actual_choice = next(c for c in pnm["choices"] if c["id"] == pnm["actual_choice_id"])
            ts = ""
            if beat["start_seconds"] is not None and beat["end_seconds"] is not None:
                ts = f" ({beat['start_seconds']:.2f}s–{beat['end_seconds']:.2f}s)"
            lines.extend(
                [
                    f"### Beat {beat['beat_number']} (`{beat['beat_id']}`) — {beat['speaker']} · {beat['tactic_label']}",
                    "",
                    f"- **Turn:** `{beat['turn_index']}`{ts} | **Offsets:** `chars {beat['char_start']}..{beat['char_end']}` (lines `{beat['line_start']}..{beat['line_end']}`) | **Mode:** `{beat['verification_mode']}`",
                    f"- **Move Family:** `{beat['move_family']}` ({beat['move_label']}) | **Canonical Job:** `{beat['canonical_job']}`",
                    "",
                    f"> \"{beat['quote']}\"",
                    "",
                    f"- **Predict the Next Move:** {pnm['prompt']}",
                    f"  - **Actual Choice (`{actual_choice['id']}`):** {actual_choice['label']} — {actual_choice['feedback']}",
                    f"- **Why It Worked:** {beat['breakdown_why_it_worked']}",
                    f"- **Two-Track Lens:** {beat['two_track_note']}",
                    "",
                ]
            )

    return "\n".join(lines).rstrip() + "\n"


def main() -> int:
    payload = build_payload()
    OUT_JSON_PATH.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    OUT_MD_PATH.write_text(render_markdown(payload), encoding="utf-8")

    # Independent re-read verification from written JSON file
    reloaded = json.loads(OUT_JSON_PATH.read_text(encoding="utf-8"))
    verify_masterclasses_on_disk(reloaded, REPO_ROOT)

    totals = reloaded["totals"]
    print(
        f"[OK] Built {totals['total_masterclasses']} masterclasses "
        f"({totals['disk_verified_beats']}/{totals['total_beats']} beats = "
        f"{totals['disk_verified_pct']:.1f}% exact_literal disk-verified, "
        f"epistemic_status={reloaded['epistemic_status']}, "
        f"promoted_jobs={reloaded['promoted_jobs']}/{reloaded['total_jobs']})."
    )
    print(f"     JSON -> {OUT_JSON_PATH.relative_to(REPO_ROOT)}")
    print(f"     MD   -> {OUT_MD_PATH.relative_to(REPO_ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
