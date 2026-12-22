#!/usr/bin/env python3
"""Applied High-Stakes Domains Pack Builder (Campaign 9, Track 1).

Generates two deterministic, disk-verified artifacts for 4 applied high-stakes
speaking domains (Domains 5–8) mapped to the 5 Master Engines, 15 Playbooks, and 27 Moves:
  5. sales_discovery_objections  — Sales Discovery, Objection Handling & Value Framing
  6. tech_to_exec_translation    — Technical-to-Executive Translation & Architecture / Data Reviews
  7. teaching_mentoring_feedback — Teaching, Mentoring & Hard Feedback Conversations
  8. ceremonial_tribute_speeches — Ceremonial, Tribute & High-Emotion Life Speeches

Outputs:
  - analysis/applied-domains-pack.json
  - analysis/applied-domains-pack.md

Fail-closed gates enforced BEFORE writing any output files:
  - Every verified transcript link must exist on disk and match
    normalize_ws(raw_text[char_start:char_end]) == quote verbatim (16/16, ratio 1.0).
  - Every mapped engine and playbook must exist in analysis/master-speaking-architecture.json.
  - Every mapped move must be an integer in 1..27.
  - Exact 5-layer Deep "Why?" Chain per domain (layers 1..5).
  - Zero forbidden corporate buzzwords/cliches in authored prose.
  - Zero forbidden pseudo-acoustic score keys anywhere in the JSON tree.
  - Strict provisional epistemic boundary (0/18 communication jobs promoted).
  - Rendered markdown must reference analysis/transcript-backed-concrete-speaking-approaches.md
    and contain only existing repo-relative paths inside backticks.
"""

from __future__ import annotations

import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
MASTER_ARCH_PATH = ROOT / "analysis" / "master-speaking-architecture.json"
PROMOTION_STATUS_PATH = ROOT / "analysis" / "promotion-status.json"
OUT_JSON = ROOT / "analysis" / "applied-domains-pack.json"
OUT_MD = ROOT / "analysis" / "applied-domains-pack.md"

CANONICAL_DOMAIN_IDS: tuple[str, ...] = (
    "sales_discovery_objections",
    "tech_to_exec_translation",
    "teaching_mentoring_feedback",
    "ceremonial_tribute_speeches",
)

FORBIDDEN_PROSODY_KEYS: frozenset[str] = frozenset(
    {
        "confidence_score",
        "charisma_score",
        "persuasion_score",
        "authority_score",
        "warmth_score",
    }
)

FORBIDDEN_BUZZWORD_RE = re.compile(
    r"\b(?:synergy|leverage|leveraging|leveraged|optimize|optimizing|optimized|"
    r"impactful|value-add|circle back|unlock|unlocking|empower|empowering|"
    r"game-changer|game changer)\b",
    re.IGNORECASE,
)

FORBIDDEN_QUOTE_ARTIFACT_RE = re.compile(
    r"(?:>>|\[applause\]|\[music\]|\[laughter\]|https?://|\.\.\.)",
    re.IGNORECASE,
)

CLAIM_BOUNDARY = (
    "Provisional plain-language applied high-stakes speaking playbooks "
    "(4 domains, 16 techniques, 16 playbook beats, 4 drills, 16 disk-verified "
    "local transcript links; 0/18 communication jobs promoted). Self-practice "
    "hypotheses only — never validated effectiveness proof or fake confidence, "
    "charisma, persuasion, authority, or warmth scores."
)


def normalize_ws(text: str) -> str:
    """Normalize HTML non-breaking spaces and collapse whitespace to single spaces."""
    return re.sub(r"\s+", " ", text.replace("&nbsp;", " ")).strip()


def assert_no_forbidden_keys(obj: Any, forbidden: frozenset[str], path: str = "root") -> None:
    """Recursively fail-closed if any forbidden key appears anywhere in the JSON tree."""
    if isinstance(obj, dict):
        for key, value in obj.items():
            if key in forbidden:
                raise AssertionError(f"Forbidden key '{key}' found at {path}.{key}")
            assert_no_forbidden_keys(value, forbidden, f"{path}.{key}")
    elif isinstance(obj, list):
        for idx, item in enumerate(obj):
            assert_no_forbidden_keys(item, forbidden, f"{path}[{idx}]")


def assert_plain_language(obj: Any, path: str = "root") -> None:
    """Fail-closed if authored prose contains banned corporate buzzwords."""
    if isinstance(obj, dict):
        for key, value in obj.items():
            # Skip verbatim transcript quotes and external video titles
            if key in {"quote", "source_title", "source_url", "source_file"}:
                continue
            assert_plain_language(value, f"{path}.{key}")
    elif isinstance(obj, list):
        for idx, item in enumerate(obj):
            assert_plain_language(item, f"{path}[{idx}]")
    elif isinstance(obj, str):
        match = FORBIDDEN_BUZZWORD_RE.search(obj)
        if match:
            raise AssertionError(
                f"Forbidden buzzword '{match.group(0)}' found in authored prose at {path}: {obj!r}"
            )


def build_domains() -> list[dict[str, Any]]:
    """Return Domains 5–8 with full 5-layer Deep-Why chains, techniques, playbooks, drills, and quotes."""
    return [
        {
            "id": "sales_discovery_objections",
            "number": 5,
            "title": "Sales Discovery, Objection Handling & Value Framing",
            "short_label": "Sales Discovery",
            "plain_summary": (
                "Diagnose the buyer's real cost of inaction before showing a single slide, "
                "disarm 'too expensive / we already have a vendor / send me an email' without arguing, "
                "frame value in their own numbers, and co-create urgency without pressure."
            ),
            "sparring_persona_id": "skeptical_enterprise_buyer",
            "war_room_event_type": "sales_discovery_objections",
            "red_team_sample_id": "sales_discovery_pitch",
            "teleprompter_preset": "executive_qa",
            "mapped_engines": [
                "frame_reality_control",
                "adversarial_interrogation",
                "attention_predictive_control",
            ],
            "mapped_moves": [2, 5, 11, 13, 19, 22],
            "mapped_playbooks": [
                "three-step-frame-lock",
                "presupposition-audit-flip",
                "bluf-zoom-sandwich",
            ],
            "deep_why_chain": [
                {
                    "layer": 1,
                    "question": "Why do buyers tune out or say 'just send me a deck' when a rep starts pitching features in minute two?",
                    "answer": (
                        "Because features sound like homework when the buyer has not yet named a problem "
                        "painful enough to justify changing what they already do."
                    ),
                },
                {
                    "layer": 2,
                    "question": "Why does pitching before diagnosing trigger automatic skepticism even if your product is genuinely better?",
                    "answer": (
                        "When someone offers a cure before asking where it hurts, the listener's brain "
                        "reads a status threat: this person is serving their own quota, not my reality."
                    ),
                },
                {
                    "layer": 3,
                    "question": "Why do objections like 'too expensive' or 'we already have a vendor' harden when you argue back with a feature list?",
                    "answer": (
                        "Arguing against a buyer's stated objection forces them to defend their own judgment. "
                        "Their working memory locks onto proving you wrong instead of measuring the gap."
                    ),
                },
                {
                    "layer": 4,
                    "question": "Why does pricing feel high when you talk about what your tool does instead of what their current gap costs?",
                    "answer": (
                        "Human judgment always compares a number against a reference anchor. Without the "
                        "buyer's own cost of delay or rework on the table, your price is compared against zero."
                    ),
                },
                {
                    "layer": 5,
                    "question": "Why does calm, curious discovery create urgency without pushy closing tricks?",
                    "answer": (
                        "When the buyer calculates the cost of staying put in their own words and sees you "
                        "are willing to walk away if there is no fit, threat drops to zero and ownership shifts to them."
                    ),
                },
            ],
            "techniques": [
                {
                    "id": "sales-diagnose-before-demo",
                    "name": "Diagnose the Cost of Staying Put Before Pitching",
                    "trigger_trap": (
                        "The buyer says 'Show me what you built' in the first minute, and you launch straight into a 20-minute product tour."
                    ),
                    "fill_in_blank": (
                        "I am happy to walk right into the product in two minutes. So I show you only what matters, "
                        "what is breaking or costing your team the most time in [current workflow] right now?"
                    ),
                    "prosody_cue": (
                        "Relaxed, unhurried pace with a warm downward inflection; stop talking the instant the question ends."
                    ),
                    "failure_mode": (
                        "Asking a ten-question interrogation checklist that feels like a tax audit instead of a focused two-question diagnosis."
                    ),
                    "counter_move": (
                        "Promise a fast path to the demo, ask two sharp pain-and-cost questions, and mirror their exact words before sharing a single slide."
                    ),
                    "epistemic_status": "provisional",
                },
                {
                    "id": "sales-disarm-too-expensive",
                    "name": "Disarm 'Too Expensive' by Comparing Against the Status Quo",
                    "trigger_trap": (
                        "The buyer says 'Your price is way too high' and you immediately offer a 20% discount or defend your engineering costs."
                    ),
                    "fill_in_blank": (
                        "Fair pushback—compared to doing nothing, [price] is real money. Earlier you mentioned [exact pain] "
                        "costs roughly [buyer's number] a quarter. If we only cut that in half, does the math still feel too high, or is budget timing the real blocker?"
                    ),
                    "prosody_cue": (
                        "Calm, matter-of-fact tone—like two people checking a receipt together; zero defensiveness."
                    ),
                    "failure_mode": (
                        "Discounting on the first pushback, which teaches the buyer that your first price was fake."
                    ),
                    "counter_move": (
                        "Agree that the number is serious, place it next to the cost they already named, and separate value doubts from timing limits."
                    ),
                    "epistemic_status": "provisional",
                },
                {
                    "id": "sales-already-have-vendor",
                    "name": "Defuse 'We Already Have a Vendor' Without Bashing the Competitor",
                    "trigger_trap": (
                        "They say 'We already use Vendor X' and you start listing all the reasons Vendor X is terrible."
                    ),
                    "fill_in_blank": (
                        "Vendor X is a solid tool—most teams we speak with already have them in place. "
                        "When you look at what you need over the next six months, what is the one gap they still leave on your team's plate?"
                    ),
                    "prosody_cue": (
                        "Genuine respect in your voice when naming the competitor; pause three full seconds after asking about the gap."
                    ),
                    "failure_mode": (
                        "Attacking the incumbent tool, which insults the buyer's past decision and triggers instant loyalty to their current vendor."
                    ),
                    "counter_move": (
                        "Validate their current setup first, then aim a single narrow question at the leftover friction."
                    ),
                    "epistemic_status": "provisional",
                },
                {
                    "id": "sales-send-me-email-exit",
                    "name": "Turn 'Just Send Me an Email' Into a Clear Yes or Clean No",
                    "trigger_trap": (
                        "The buyer brushes you off with 'Send me some info' and you cheerfully send a generic PDF that never gets opened."
                    ),
                    "fill_in_blank": (
                        "Happy to send a short note. Usually 'send me an email' is a polite way to say this is not a priority right now—and "
                        "that is totally fine. Is it better to close the loop here, or is there one specific question you want that email to answer?"
                    ),
                    "prosody_cue": (
                        "Light, zero-guilt warmth; smile lightly in your voice so they feel safe telling you the truth."
                    ),
                    "failure_mode": (
                        "Chasing a polite brush-off with six follow-up emails that waste both sides' time."
                    ),
                    "counter_move": (
                        "Give them full permission to say no right now; if real interest exists, they will tell you the exact issue to address."
                    ),
                    "epistemic_status": "provisional",
                },
            ],
            "playbook_4_beats": [
                {
                    "beat": 1,
                    "label": "Earn Permission & Diagnose",
                    "goal": "Uncover the buyer's real friction and cost of inaction before pitching.",
                    "script_frame": (
                        "Before I show anything, what made you take this call today—and what does it cost your team if this stays unfixed for two more quarters?"
                    ),
                    "prosody_cue": "Slow, curious cadence; stay quiet until they finish quantifying the cost.",
                },
                {
                    "beat": 2,
                    "label": "Mirror Pain Into One Value Frame",
                    "goal": "Connect only the two capabilities that directly erase their named cost.",
                    "script_frame": (
                        "You told me [pain A] and [pain B] are eating [exact cost]. Let me show you just the two pieces that remove those—nothing else."
                    ),
                    "prosody_cue": "Crisp, focused delivery; cut every extra feature that does not map to their words.",
                },
                {
                    "beat": 3,
                    "label": "Surface & Isolate the Real Objection",
                    "goal": "Invite skepticism early and separate price, timing, and trust.",
                    "script_frame": (
                        "If this were to stall on your side next week, what would be the main reason—budget, switching risk, or getting another team on board?"
                    ),
                    "prosody_cue": "Even, steady tone; treat objections as joint logistics rather than attacks.",
                },
                {
                    "beat": 4,
                    "label": "Co-Create the Next Step or Walk Cleanly",
                    "goal": "Lock a mutually owned milestone with a date, or close the file with respect.",
                    "script_frame": (
                        "If we test [specific proof] by [date] and it hits [target], what happens next on your side? And if it does not fit, we call it cleanly."
                    ),
                    "prosody_cue": "Clear, unhurried downward finish; zero pressure or rushing.",
                },
            ],
            "drill_90s": {
                "title": "The 90-Second Discovery & Objection-Disarm Drill",
                "setup": (
                    "Pick one real product, service, or proposal you need to sell or get funded. "
                    "Set a 90-second timer and rehearse out loud as if a busy VP just joined the call."
                ),
                "steps": [
                    "0:00-0:25 — Deliver your 2-sentence permission-and-diagnosis opener without naming a single feature, then hold 3 seconds of silence.",
                    "0:25-0:50 — Imagine they say: 'We already have a vendor and your price looks high.' Validate the incumbent in one sentence and anchor price to their cost of inaction.",
                    "0:50-1:10 — Imagine they say: 'Just send me an email.' Deliver the calm permission-to-say-no response.",
                    "1:10-1:30 — Close with one concrete next-step question naming a date and a clear exit if there is no fit.",
                ],
                "self_check": (
                    "Did you talk about their problem and cost before naming your features, and did your voice stay completely calm when handling the price pushback?"
                ),
            },
            "verified_transcript_links": [
                {
                    "id": "ad-d5-01",
                    "corpus": "think-fast-talk-smart-wave-1",
                    "video_id": "5KjQV3GNG6s",
                    "source_title": "Know Before You Tell - The Three-Part Framework Every Communicator Needs",
                    "source_url": "https://www.youtube.com/watch?v=5KjQV3GNG6s",
                    "source_file": "raw-material/youtube/transcripts/think-fast-talk-smart-wave-1/clean/014-5KjQV3GNG6s.txt",
                    "line_start": 81,
                    "line_end": 84,
                    "char_start": 2820,
                    "char_end": 2933,
                    "quote": (
                        "A lot of people just see the goal of communication is getting information out. "
                        "But, it's really how does it land?"
                    ),
                    "takeaway": (
                        "Dumping a slide deck gets information out without landing; discovery ensures your message fits what the buyer actually cares about."
                    ),
                    "disk_verified": True,
                    "epistemic_status": "provisional",
                },
                {
                    "id": "ad-d5-02",
                    "corpus": "vinh-giang-wave-1",
                    "video_id": "lqdBbTDf1r8",
                    "source_title": "How to Talk Less & Influence More (3 Secrets)",
                    "source_url": "https://www.youtube.com/watch?v=lqdBbTDf1r8",
                    "source_file": "raw-material/youtube/transcripts/vinh-giang-wave-1/clean/004-lqdBbTDf1r8.txt",
                    "line_start": 94,
                    "line_end": 99,
                    "char_start": 3585,
                    "char_end": 3764,
                    "quote": (
                        "For years, I thought I was selling communication skills. Use your voice. "
                        "Improve your body language. Become a better storyteller. Those were my versions of strawberries and cream."
                    ),
                    "takeaway": (
                        "Sellers fall in love with their own features ('strawberries and cream'), while buyers only care about the problem keeping them awake."
                    ),
                    "disk_verified": True,
                    "epistemic_status": "provisional",
                },
                {
                    "id": "ad-d5-03",
                    "corpus": "vinh-giang-wave-1",
                    "video_id": "8LNYkTVk9BU",
                    "source_title": "How to Think 10 Steps Ahead In Any High Stakes Conversation",
                    "source_url": "https://www.youtube.com/watch?v=8LNYkTVk9BU",
                    "source_file": "raw-material/youtube/transcripts/vinh-giang-wave-1/clean/007-8LNYkTVk9BU.txt",
                    "line_start": 150,
                    "line_end": 155,
                    "char_start": 5568,
                    "char_end": 5758,
                    "quote": (
                        "By naming the likely friction points in advance, you can prepare cleaner explanations, "
                        "alternative paths, or questions for each one, which makes you much much harder to rattle in the moment."
                    ),
                    "takeaway": (
                        "Mapping price, incumbent, and timing objections before the call keeps you composed and turns pushback into calm questions."
                    ),
                    "disk_verified": True,
                    "epistemic_status": "provisional",
                },
                {
                    "id": "ad-d5-04",
                    "corpus": "jefferson-fisher-wave-1",
                    "video_id": "KQBKejFMC20",
                    "source_title": "3 Mental Shifts That Instantly Give You Full Control of Any Conversation | Jefferson Fisher",
                    "source_url": "https://www.youtube.com/watch?v=KQBKejFMC20",
                    "source_file": "raw-material/youtube/transcripts/jefferson-fisher-wave-1/clean/001-KQBKejFMC20.txt",
                    "line_start": 171,
                    "line_end": 175,
                    "char_start": 6393,
                    "char_end": 6575,
                    "quote": (
                        "You are in complete control of the pace of any conversation. "
                        "Nobody can make you say anything you don't want to say and nobody can make you say it at a time you don't want to say it."
                    ),
                    "takeaway": (
                        "When a buyer rushes you for a discount or quick pitch, slowing down and holding pace protects both discovery and price integrity."
                    ),
                    "disk_verified": True,
                    "epistemic_status": "provisional",
                },
            ],
            "non_fit_warning": (
                "Do not run extended discovery questions when the buyer has an urgent outage or already knows their exact specification and just needs a clear quote and timeline."
            ),
            "epistemic_status": "provisional",
            "promoted_jobs": 0,
        },
        {
            "id": "tech_to_exec_translation",
            "number": 6,
            "title": "Technical-to-Executive Translation & Architecture / Data Reviews",
            "short_label": "Tech-to-Exec",
            "plain_summary": (
                "Translate complex engineering, AI, medical, or financial systems into plain decision choices "
                "without jargon, without hiding real uncertainty, and without dumbing down the truth."
            ),
            "sparring_persona_id": "nontechnical_ceo_review",
            "war_room_event_type": "tech_to_exec_translation",
            "red_team_sample_id": "tech_exec_review",
            "teleprompter_preset": "executive_qa",
            "mapped_engines": [
                "attention_predictive_control",
                "frame_reality_control",
                "adversarial_interrogation",
            ],
            "mapped_moves": [1, 3, 6, 12, 18, 23],
            "mapped_playbooks": [
                "bluf-zoom-sandwich",
                "metaphor-compression-anchor",
                "three-step-frame-lock",
            ],
            "deep_why_chain": [
                {
                    "layer": 1,
                    "question": "Why do senior executives interrupt technical reviews after three slides to ask what the decision is?",
                    "answer": (
                        "Because technical speakers walk through the build order from bottom to top, while "
                        "decision-makers need the risk, trade-off, and choice first."
                    ),
                },
                {
                    "layer": 2,
                    "question": "Why does unexplained jargon make smart executives either tune out or push back harder?",
                    "answer": (
                        "Unfamiliar acronyms overload working memory and threaten status: nobody wants to "
                        "approve a high-stakes bet they cannot explain back to their own board in plain English."
                    ),
                },
                {
                    "layer": 3,
                    "question": "Why do many specialists resist simplifying their explanation even when they know the room is lost?",
                    "answer": (
                        "They fear that plain words will make them sound less thorough, or that leaving out "
                        "edge cases will look careless to technical peers in the room."
                    ),
                },
                {
                    "layer": 4,
                    "question": "Why does hiding uncertainty or using scare tactics backfire in an architecture or AI risk review?",
                    "answer": (
                        "False certainty collapses the first time a model or system fails, while pure alarm "
                        "without options paralyzes the room instead of producing a clear decision."
                    ),
                },
                {
                    "layer": 5,
                    "question": "Why does leading with the decision, one everyday analogy, and honest risk ranges earn executive trust?",
                    "answer": (
                        "A clear headline gives working memory a clean bucket, a familiar analogy links the "
                        "unknown system to something they already know, and honest probability bounds prove you see reality clearly."
                    ),
                },
            ],
            "techniques": [
                {
                    "id": "tech-decision-first-headline",
                    "name": "Lead With the Decision, Cost, and Risk in 20 Seconds",
                    "trigger_trap": (
                        "You open an architecture or data review with ten minutes of pipeline history before saying what you need approved."
                    ),
                    "fill_in_blank": (
                        "Here is the decision on the table today: we recommend [Option A] over [Option B]. "
                        "It costs [time/money], cuts [plain business risk] by [honest range], and carries one known trade-off: [plain trade-off]."
                    ),
                    "prosody_cue": (
                        "Steady, unhurried headline pace; pause two full seconds after the recommendation so executives can anchor on it."
                    ),
                    "failure_mode": (
                        "Burying the recommendation on slide 14 after the CEO has already lost the thread or run out of patience."
                    ),
                    "counter_move": (
                        "Put the decision, price, upside, and single biggest risk in the first four sentences, then invite them to pick which detail to zoom into."
                    ),
                    "epistemic_status": "provisional",
                },
                {
                    "id": "tech-known-to-unknown-bridge",
                    "name": "Link the Technical Mechanism to One Familiar Everyday System",
                    "trigger_trap": (
                        "You explain latency, model drift, or database sharding using four nested acronyms while non-technical leaders nod blankly."
                    ),
                    "fill_in_blank": (
                        "Think of [technical component] like [everyday system: an airport baggage belt / a smoke detector / a bridge load limit]. "
                        "Right now, [plain failure] happens whenever [real-world trigger], which means customers see [visible symptom]."
                    ),
                    "prosody_cue": (
                        "Slow slightly on the everyday image so the picture forms clearly, then return to crisp business pace for the customer impact."
                    ),
                    "failure_mode": (
                        "Using a cute metaphor that hides the real constraint, or refusing to simplify at all."
                    ),
                    "counter_move": (
                        "Pick one concrete physical analogy that matches the exact bottleneck, then state where the analogy stops."
                    ),
                    "epistemic_status": "provisional",
                },
                {
                    "id": "tech-honest-risk-bands",
                    "name": "State Uncertainty With Plain Odds and a Tripwire",
                    "trigger_trap": (
                        "An executive asks 'Will this definitely work?' and you either promise 100% certainty or drown them in statistical caveats."
                    ),
                    "fill_in_blank": (
                        "We cannot promise zero risk here. Based on [data/test], our best estimate is [plain range or likelihood]. "
                        "If [early warning tripwire] crosses [threshold], we roll back within [time] before it hits [business impact]."
                    ),
                    "prosody_cue": (
                        "Flat, calm downward inflection on 'We cannot promise zero risk'—never apologetic or shaky."
                    ),
                    "failure_mode": (
                        "Over-promising certainty to end the meeting faster, or listing twelve caveats without a containment plan."
                    ),
                    "counter_move": (
                        "Pair every honest uncertainty range with one clear early-warning tripwire and a fast rollback step."
                    ),
                    "epistemic_status": "provisional",
                },
                {
                    "id": "tech-zoom-slider-qa",
                    "name": "Answer Bottom-Line Questions Directly, Then Offer the Zoom Level",
                    "trigger_trap": (
                        "The CEO asks 'Can we ship by Friday?' and you launch into a 90-second essay on test coverage before saying yes or no."
                    ),
                    "fill_in_blank": (
                        "[Yes / No / Yes, if we cut X]. The main reason is [one plain sentence]. "
                        "Would you like the 30-second summary of the trade-off, or should we pull up the full engineering breakdown?"
                    ),
                    "prosody_cue": (
                        "Deliver the first word ('Yes' or 'No') cleanly and pause one beat before adding the reason."
                    ),
                    "failure_mode": (
                        "Giving an essay answer to a yes/no question so the executive assumes you are dodging accountability."
                    ),
                    "counter_move": (
                        "Answer in word one, give the single root reason in sentence two, and let the executive choose how deep to zoom."
                    ),
                    "epistemic_status": "provisional",
                },
            ],
            "playbook_4_beats": [
                {
                    "beat": 1,
                    "label": "Calibrate the Room & Put Decision First",
                    "goal": "State the exact choice, cost, and stakes in plain English within 30 seconds.",
                    "script_frame": (
                        "Today we need a call on [decision]. Our recommendation is [Option A]: it costs [X], protects [Y], and trades off [Z]."
                    ),
                    "prosody_cue": "Clean, grounded opening; two-second pause after the recommendation.",
                },
                {
                    "beat": 2,
                    "label": "Translate the Bottleneck With One Analogy",
                    "goal": "Make the technical root cause obvious without jargon or condescension.",
                    "script_frame": (
                        "In plain terms, [system] works like [familiar physical system]. When [load/change] hits, [visible failure] follows."
                    ),
                    "prosody_cue": "Unrushed, conversational tone; watch faces to confirm comprehension.",
                },
                {
                    "beat": 3,
                    "label": "Show Two Options + Honest Risk Tripwire",
                    "goal": "Give executives real agency with clear trade-offs and a rollback safeguard.",
                    "script_frame": (
                        "Option A buys speed with [risk + tripwire]. Option B removes that risk but adds [weeks/cost]. Neither option is magic."
                    ),
                    "prosody_cue": "Balanced, neutral tone—present trade-offs like a pilot reviewing weather, not a salesperson.",
                },
                {
                    "beat": 4,
                    "label": "Zoom on Demand & Lock Ownership",
                    "goal": "Answer direct questions in word one and confirm the decision owner and review date.",
                    "script_frame": (
                        "Do you want to zoom into [detail] now, or are we green-lighting [Option A] with a check-in on [date]?"
                    ),
                    "prosody_cue": "Crisp, clear finish; stop speaking and let the decision-maker decide.",
                },
            ],
            "drill_90s": {
                "title": "The 90-Second Jargon-Free Architecture Review Drill",
                "setup": (
                    "Pick one complex technical, AI, data, or financial issue you actually understand deeply. "
                    "Set a 90-second timer and explain it to a smart non-technical CEO."
                ),
                "steps": [
                    "0:00-0:20 — State the decision, cost, and single biggest trade-off in three plain sentences with zero acronyms.",
                    "0:20-0:45 — Explain the root technical bottleneck using one concrete everyday analogy.",
                    "0:45-1:10 — State your honest uncertainty range and the exact early-warning tripwire that triggers a rollback.",
                    "1:10-1:30 — Imagine the CEO asks 'Can we ship this on time?' Answer with 'Yes' or 'No' in word one, one sentence of reason, and offer a zoom level.",
                ],
                "self_check": (
                    "Count how many unexplained acronyms slipped out. Could a smart friend outside your field repeat your recommendation and main risk back in one sentence?"
                ),
            },
            "verified_transcript_links": [
                {
                    "id": "ad-d6-01",
                    "corpus": "vinh-giang-wave-1",
                    "video_id": "Sqh6rt1hN2A",
                    "source_title": "How to Explain Anything To Anyone (Even If It's Complex!)",
                    "source_url": "https://www.youtube.com/watch?v=Sqh6rt1hN2A",
                    "source_file": "raw-material/youtube/transcripts/vinh-giang-wave-1/clean/011-Sqh6rt1hN2A.txt",
                    "line_start": 25,
                    "line_end": 30,
                    "char_start": 941,
                    "char_end": 1112,
                    "quote": (
                        "When I was younger, I used to explain things in a really, really complex way. "
                        "And it wasn't because I didn't understand the topic. It was because I wanted to appear smart."
                    ),
                    "takeaway": (
                        "Jargon usually protects the speaker's ego rather than helping the decision-maker; plain clarity is the real mark of mastery."
                    ),
                    "disk_verified": True,
                    "epistemic_status": "provisional",
                },
                {
                    "id": "ad-d6-02",
                    "corpus": "think-fast-talk-smart-wave-1",
                    "video_id": "KDtidCsDGng",
                    "source_title": "Don't Scare, Inspire: How to Talk About AI Without Losing Your Audience",
                    "source_url": "https://www.youtube.com/watch?v=KDtidCsDGng",
                    "source_file": "raw-material/youtube/transcripts/think-fast-talk-smart-wave-1/clean/016-KDtidCsDGng.txt",
                    "line_start": 229,
                    "line_end": 236,
                    "char_start": 8243,
                    "char_end": 8513,
                    "quote": (
                        "So, you can only take people so far with showing the fear and the consequences, "
                        "and you have to trust that when you are communicating something that is uncomfortable, "
                        "um something that is urgent, that people can follow you, and you don't need to take them off the cliff."
                    ),
                    "takeaway": (
                        "When briefing executives on urgent AI or technical risks, pair honest stakes with clear agency instead of fear-driven doom."
                    ),
                    "disk_verified": True,
                    "epistemic_status": "provisional",
                },
                {
                    "id": "ad-d6-03",
                    "corpus": "alexander-lyon-wave-1",
                    "video_id": "Iy0i6mxF6vA",
                    "source_title": "How to Develop Executive Presence",
                    "source_url": "https://www.youtube.com/watch?v=Iy0i6mxF6vA",
                    "source_file": "raw-material/youtube/transcripts/alexander-lyon-wave-1/clean/046-Iy0i6mxF6vA.txt",
                    "line_start": 275,
                    "line_end": 279,
                    "char_start": 7661,
                    "char_end": 7819,
                    "quote": (
                        "You ask them a very bottom line question and they give you the essay answer "
                        "instead of giving you the yes no or the fill in the blank, or the multiple choice."
                    ),
                    "takeaway": (
                        "Answer direct executive questions directly in the first sentence, then offer the technical detail only if they ask to zoom in."
                    ),
                    "disk_verified": True,
                    "epistemic_status": "provisional",
                },
                {
                    "id": "ad-d6-04",
                    "corpus": "alexander-lyon-wave-1",
                    "video_id": "M4Jwa3gQVss",
                    "source_title": "How to Communicate Like a CEO",
                    "source_url": "https://www.youtube.com/watch?v=M4Jwa3gQVss",
                    "source_file": "raw-material/youtube/transcripts/alexander-lyon-wave-1/clean/054-M4Jwa3gQVss.txt",
                    "line_start": 16,
                    "line_end": 19,
                    "char_start": 432,
                    "char_end": 569,
                    "quote": (
                        "Compared to frontline supervisors or mid-level leaders, "
                        "leaders at the highest levels must think and speak about the entire organization."
                    ),
                    "takeaway": (
                        "Frame technical changes around whole-organization cost, reliability, and customer impact rather than isolated subsystem metrics."
                    ),
                    "disk_verified": True,
                    "epistemic_status": "provisional",
                },
            ],
            "non_fit_warning": (
                "Do not strip away exact mathematical specs, safety tolerances, or failure proofs during a peer engineering design review, regulatory audit, or clinical handoff where precision is mandatory."
            ),
            "epistemic_status": "provisional",
            "promoted_jobs": 0,
        },
        {
            "id": "teaching_mentoring_feedback",
            "number": 7,
            "title": "Teaching, Mentoring & Hard Feedback Conversations",
            "short_label": "Teaching & Feedback",
            "plain_summary": (
                "Deliver direct, specific feedback without triggering a defensive shutdown, use Socratic "
                "questions so learners discover the fix themselves, and make complex lessons stick."
            ),
            "sparring_persona_id": "defensive_direct_report",
            "war_room_event_type": "teaching_mentoring_feedback",
            "red_team_sample_id": "hard_feedback_1on1",
            "teleprompter_preset": "congressional_hearing",
            "mapped_engines": [
                "humor_status_recovery",
                "attention_predictive_control",
                "emotional_transport_elevation",
            ],
            "mapped_moves": [2, 9, 15, 20, 24, 26],
            "mapped_playbooks": [
                "vulnerability-to-standard-reset",
                "elephant-first-hostile-reset",
                "metaphor-compression-anchor",
            ],
            "deep_why_chain": [
                {
                    "layer": 1,
                    "question": "Why do people get defensive or shut down even when your feedback is accurate and meant to help?",
                    "answer": (
                        "Because vague criticism or sudden judgment feels like a threat to their competence "
                        "and belonging, which flips the brain from learning mode into self-defense mode."
                    ),
                },
                {
                    "layer": 2,
                    "question": "Why does telling someone 'don't get defensive' or 'calm down' make their defensiveness spike?",
                    "answer": (
                        "Policing how someone feels signals that their reaction is unacceptable. That adds "
                        "shame on top of threat, locking their attention on protecting their pride."
                    ),
                },
                {
                    "layer": 3,
                    "question": "Why does hiding hard feedback inside a 'compliment sandwich' fail both the person and the team?",
                    "answer": (
                        "Praise followed by 'but' trains people to distrust your praise, and burying the real "
                        "gap leaves working memory unsure which behavior actually needs to change."
                    ),
                },
                {
                    "layer": 4,
                    "question": "Why do lectures fade within a day while Socratic discovery questions stick?",
                    "answer": (
                        "Passive listening lets the brain coast. When a learner has to retrieve an answer, "
                        "spot a gap, or test a prediction themselves, active effort builds durable memory."
                    ),
                },
                {
                    "layer": 5,
                    "question": "Why does pairing high standards with clear care and one observable example open the door to real growth?",
                    "answer": (
                        "Naming your supportive intent lowers threat, pointing to one concrete behavior keeps "
                        "working memory focused on a fixable action instead of identity, and asking a curious question gives them ownership of the next step."
                    ),
                },
            ],
            "techniques": [
                {
                    "id": "fb-intent-observation-standard",
                    "name": "Name Care + One Observable Moment + Clear Standard",
                    "trigger_trap": (
                        "You say 'You have been sloppy and disengaged lately,' and the person immediately argues about their work ethic."
                    ),
                    "fill_in_blank": (
                        "I am telling you this because I want you to succeed in [role/goal]. "
                        "In [specific meeting/deliverable], [exact observable behavior happened], and the impact was [concrete result]. "
                        "Our standard here is [clear expectation]. How did that moment look from your side?"
                    ),
                    "prosody_cue": (
                        "Warm, steady, unhurried pace; drop any hint of annoyance and pause three full seconds after asking their view."
                    ),
                    "failure_mode": (
                        "Labeling character traits ('lazy', 'defensive', 'careless') instead of describing one observable moment."
                    ),
                    "counter_move": (
                        "Stick to camera-view facts—what a video camera would have recorded—pair them with clear care, and invite their perspective."
                    ),
                    "epistemic_status": "provisional",
                },
                {
                    "id": "fb-disarm-defensive-pushback",
                    "name": "Absorb Defensiveness Without Backing Off the Standard",
                    "trigger_trap": (
                        "Your direct report snaps 'That's unfair, nobody else gets called out for that!' and you either fold or get into a heated argument."
                    ),
                    "fill_in_blank": (
                        "I can hear that feels unfair right now, and I want to understand the context you were dealing with. "
                        "At the same time, [clear standard] still has to hold for the team. Let's look at both: what got in the way, and how do we fix it next time?"
                    ),
                    "prosody_cue": (
                        "Lower your volume slightly, keep your voice calm and even, and do not rush to interrupt their vent."
                    ),
                    "failure_mode": (
                        "Softening the standard just to end the awkwardness, or telling them to 'calm down'."
                    ),
                    "counter_move": (
                        "Validate that hard feedback stings without apologizing for the standard, then pivot to joint problem-solving."
                    ),
                    "epistemic_status": "provisional",
                },
                {
                    "id": "fb-socratic-discovery-question",
                    "name": "Replace a Lecture With One Socratic Discovery Question",
                    "trigger_trap": (
                        "A mentee or student gets stuck and you immediately take the keyboard or deliver a 5-minute monologue with the answer."
                    ),
                    "fill_in_blank": (
                        "Before I share how I would handle it, what do you notice broke down at [specific step], "
                        "and what is one small thing you would try differently on the next pass?"
                    ),
                    "prosody_cue": (
                        "Genuine curiosity in your tone; hold up to 6 seconds of quiet thinking space so they actually work through it."
                    ),
                    "failure_mode": (
                        "Asking 'guess what I am thinking' trick questions or filling the silence after two seconds because waiting feels awkward."
                    ),
                    "counter_move": (
                        "Ask an open 'what do you notice / what would you test next' question and protect the silence while they think."
                    ),
                    "epistemic_status": "provisional",
                },
                {
                    "id": "fb-make-lessons-stick-test",
                    "name": "Hook Curiosity First, Then Ask for a 15-Second Teach-Back",
                    "trigger_trap": (
                        "You explain a concept cleanly, ask 'Does that make sense?', they nod 'Yes', and tomorrow they repeat the exact same mistake."
                    ),
                    "fill_in_blank": (
                        "Here is the puzzle we are trying to solve: [short real-world snag]. "
                        "[Teach one core rule in plain words.] To make sure I explained that clearly, how would you apply that rule to [quick example]?"
                    ),
                    "prosody_cue": (
                        "Energetic, approachable tone; put the burden of clarity on yourself ('To make sure I explained that clearly') so it feels safe, not like a pop quiz."
                    ),
                    "failure_mode": (
                        "Asking 'Any questions?' or 'Make sense?' which rewards polite nodding instead of real recall."
                    ),
                    "counter_move": (
                        "Start with a concrete puzzle to wake up curiosity, keep the rule short, and close with a low-pressure teach-back."
                    ),
                    "epistemic_status": "provisional",
                },
            ],
            "playbook_4_beats": [
                {
                    "beat": 1,
                    "label": "Set Safety & Purpose",
                    "goal": "Lower threat by stating your supportive intent upfront.",
                    "script_frame": (
                        "I am bringing this up because I care about your growth here and want you ready for [next milestone]."
                    ),
                    "prosody_cue": "Warm, direct, calm pace; natural eye contact.",
                },
                {
                    "beat": 2,
                    "label": "State Camera-View Fact & Standard",
                    "goal": "Be unmistakably clear about one observable gap without attacking character.",
                    "script_frame": (
                        "In [moment], [exact observable fact] happened, which caused [impact]. The standard we need is [clear behavior]."
                    ),
                    "prosody_cue": "Short, plain sentences; pause two beats to let it land cleanly.",
                },
                {
                    "beat": 3,
                    "label": "Ask & Absorb Without Folding",
                    "goal": "Give them space to react, hear their context, and keep the standard intact.",
                    "script_frame": (
                        "How did that look from your seat? [Listen fully.] That context helps—and we still need [standard] to hold."
                    ),
                    "prosody_cue": "Patient, steady listening; zero interrupting or defensive snap-back.",
                },
                {
                    "beat": 4,
                    "label": "Co-Design One Small Next Rep",
                    "goal": "End with one concrete behavior they own and a quick check-in date.",
                    "script_frame": (
                        "What is one thing you want to try differently in [next event], and let's spend five minutes on [date] reviewing how it went."
                    ),
                    "prosody_cue": "Encouraging, practical cadence; end on forward momentum.",
                },
            ],
            "drill_90s": {
                "title": "The 90-Second Candor, Safety & Socratic Drill",
                "setup": (
                    "Think of one real piece of hard feedback you need to give or one tricky concept you teach often. "
                    "Set a 90-second timer and rehearse out loud."
                ),
                "steps": [
                    "0:00-0:25 — Deliver your Care + Camera-View Fact + Clear Standard in three plain sentences with zero 'compliment sandwich' padding.",
                    "0:25-0:50 — Imagine they push back defensively ('You're singling me out!'). Acknowledge the sting calmly while holding the standard firm.",
                    "0:50-1:10 — Ask one open Socratic question ('What do you notice broke down, and what would you test next?') and hold 5 full seconds of silence.",
                    "1:10-1:30 — Close with a low-pressure teach-back ('To make sure we're aligned, what's the first step you'll try on Tuesday?').",
                ],
                "self_check": (
                    "Did you stick strictly to observable facts instead of character labels, and did you hold the standard without raising heat?"
                ),
            },
            "verified_transcript_links": [
                {
                    "id": "ad-d7-01",
                    "corpus": "ted-wave-2-starter",
                    "video_id": "owRN5fVLoEk",
                    "source_title": "The Four Steps to Hearing Hard Feedback Gracefully | Chris Wheatley | TED",
                    "source_url": "https://www.youtube.com/watch?v=owRN5fVLoEk",
                    "source_file": "raw-material/youtube/transcripts/ted-wave-2-starter/clean/006-owRN5fVLoEk.txt",
                    "line_start": 8,
                    "line_end": 14,
                    "char_start": 204,
                    "char_end": 389,
                    "quote": (
                        "And when we can make it safe enough for the people in our lives to tell us those hard things, "
                        "it not only benefits us, it can spark transformation in our workplaces and in our families."
                    ),
                    "takeaway": (
                        "Hard feedback only changes behavior when the room feels safe enough to hear and exchange uncomfortable truths."
                    ),
                    "disk_verified": True,
                    "epistemic_status": "provisional",
                },
                {
                    "id": "ad-d7-02",
                    "corpus": "jefferson-fisher-wave-1",
                    "video_id": "bzPVUB4Z7wI",
                    "source_title": "What To Say Instead Of Getting Defensive",
                    "source_url": "https://www.youtube.com/watch?v=bzPVUB4Z7wI",
                    "source_file": "raw-material/youtube/transcripts/jefferson-fisher-wave-1/clean/027-bzPVUB4Z7wI.txt",
                    "line_start": 192,
                    "line_end": 196,
                    "char_start": 6303,
                    "char_end": 6462,
                    "quote": (
                        "Well, when you tell somebody, calm you need to calm down. Does that ever work? No. "
                        "It only confirms with them that what they're feeling isn't okay, isn't safe."
                    ),
                    "takeaway": (
                        "Never police a defensive reaction with 'calm down'; acknowledge the emotion first so their nervous system can settle enough to learn."
                    ),
                    "disk_verified": True,
                    "epistemic_status": "provisional",
                },
                {
                    "id": "ad-d7-03",
                    "corpus": "chad-littlefield-wave-1",
                    "video_id": "QPw4a1nJPRc",
                    "source_title": "Ask Powerful Questions To Create Conversations That Matter",
                    "source_url": "https://www.youtube.com/watch?v=QPw4a1nJPRc",
                    "source_file": "raw-material/youtube/transcripts/chad-littlefield-wave-1/clean/185-QPw4a1nJPRc.txt",
                    "line_start": 23,
                    "line_end": 25,
                    "char_start": 1190,
                    "char_end": 1328,
                    "quote": (
                        "When we ask powerful questions, we have the ability to increase the psychological safety "
                        "that exists in an organization."
                    ),
                    "takeaway": (
                        "Curious, open questions build safety and ownership far faster than top-down lectures or closed interrogation."
                    ),
                    "disk_verified": True,
                    "epistemic_status": "provisional",
                },
                {
                    "id": "ad-d7-04",
                    "corpus": "ted-wave-2-starter",
                    "video_id": "rUhllpnYWR8",
                    "source_title": "How to Make Learning Impossibly Fun | Mark Rober | TED",
                    "source_url": "https://www.youtube.com/watch?v=rUhllpnYWR8",
                    "source_file": "raw-material/youtube/transcripts/ted-wave-2-starter/clean/011-rUhllpnYWR8.txt",
                    "line_start": 10,
                    "line_end": 16,
                    "char_start": 350,
                    "char_end": 600,
                    "quote": (
                        "I want you to think about this person and the things that made them so special. "
                        "how excited they might have made you feel, how they made the subject they were teaching you come alive "
                        "and made you want to lean in during their lessons and not zone out."
                    ),
                    "takeaway": (
                        "Great teachers hook curiosity with a live puzzle or human stake so learners lean in actively instead of zoning out."
                    ),
                    "disk_verified": True,
                    "epistemic_status": "provisional",
                },
            ],
            "non_fit_warning": (
                "Do not use slow Socratic discovery questions during an active safety emergency, ethical violation, or formal termination notice where immediate clear direction is required."
            ),
            "epistemic_status": "provisional",
            "promoted_jobs": 0,
        },
        {
            "id": "ceremonial_tribute_speeches",
            "number": 8,
            "title": "Ceremonial, Tribute & High-Emotion Life Speeches",
            "short_label": "Ceremonial & Tribute",
            "plain_summary": (
                "Honor a person, milestone, or grieving community at weddings, eulogies, retirements, "
                "team farewells, and town halls using one concrete human scene instead of hollow clichés."
            ),
            "sparring_persona_id": "emotional_tribute_room",
            "war_room_event_type": "ceremonial_tribute_speeches",
            "red_team_sample_id": "ceremonial_tribute_speech",
            "teleprompter_preset": "motivational_keynote",
            "mapped_engines": [
                "emotional_transport_elevation",
                "attention_predictive_control",
                "humor_status_recovery",
            ],
            "mapped_moves": [1, 7, 15, 16, 21, 24],
            "mapped_playbooks": [
                "story-mirror-call-arc",
                "anaphora-quiet-drop-close",
                "vulnerability-to-standard-reset",
            ],
            "deep_why_chain": [
                {
                    "layer": 1,
                    "question": "Why do so many wedding toasts, retirements, and eulogies feel forgettable even when the speaker deeply loves the person?",
                    "answer": (
                        "Because speakers list abstract adjectives ('kind, loyal, hardworking') or read a "
                        "chronological resume instead of putting one real human moment on screen."
                    ),
                },
                {
                    "layer": 2,
                    "question": "Why do abstract compliments and clichés bounce off an emotional room?",
                    "answer": (
                        "Phrases like 'words cannot express' or 'truly one of a kind' are so predictable "
                        "that the listener's brain skips right past them with zero mental picture."
                    ),
                },
                {
                    "layer": 3,
                    "question": "Why does one small, specific 20-second scene move a room more than a 10-minute biography?",
                    "answer": (
                        "Human memory thinks in pictures, places, and tiny choices. One vivid scene—a kitchen "
                        "table, a rainy parking lot, a quiet act of care—lets every listener feel the person's character for themselves."
                    ),
                },
                {
                    "layer": 4,
                    "question": "Why do speakers panic when their voice cracks or tears start during a high-emotion tribute?",
                    "answer": (
                        "They treat emotion as a performance error and rush to push through it, which "
                        "tightens the throat and cuts off the room's shared connection."
                    ),
                },
                {
                    "layer": 5,
                    "question": "Why does slowing down, naming what the room feels, and ending on one shared wish or promise carry the moment?",
                    "answer": (
                        "Pausing through emotion signals honesty, naming the shared feeling unites the room, "
                        "and a quiet, grounded final line gives everyone one true sentence to carry home."
                    ),
                },
            ],
            "techniques": [
                {
                    "id": "cer-replace-adjectives-with-scene",
                    "name": "Trade Three Adjectives for One Specific Human Scene",
                    "trigger_trap": (
                        "You write 'Maya is the most generous, loyal, and inspiring friend anyone could ask for' and the room politely nods."
                    ),
                    "fill_in_blank": (
                        "If you want to know who [Name] really is, let me take you to [exact place and moment]. "
                        "[Describe one concrete 15-second action they took and what they said.] That is [Name]."
                    ),
                    "prosody_cue": (
                        "Slow down slightly as you step into the scene; pause two full seconds right before 'That is [Name].'"
                    ),
                    "failure_mode": (
                        "Telling an inside joke only two people understand, or reading a chronological list of schools and job titles."
                    ),
                    "counter_move": (
                        "Pick one small moment anyone in the room can picture, show what the person did, and let the room draw the adjective themselves."
                    ),
                    "epistemic_status": "provisional",
                },
                {
                    "id": "cer-name-the-room-honestly",
                    "name": "Name the Real Emotion in the Room in Sentence One",
                    "trigger_trap": (
                        "At a eulogy, farewell, or tense community town hall, you open with forced cheerfulness or a stiff formal greeting."
                    ),
                    "fill_in_blank": (
                        "Today is a day for [plain human truth: mourning and remembering / celebrating how far we came / speaking honestly through a hard week]. "
                        "Everyone in this room carries a piece of [Name / this moment], and we are here to hold it together."
                    ),
                    "prosody_cue": (
                        "Quiet, steady, grounded tone—never theatrical; let the first sentence breathe for two seconds."
                    ),
                    "failure_mode": (
                        "Pretending grief or tension is not there, which creates an instant gap between your words and what the room feels."
                    ),
                    "counter_move": (
                        "Acknowledge the real weight or joy in plain words right at the start so the room exhales with you."
                    ),
                    "epistemic_status": "provisional",
                },
                {
                    "id": "cer-steady-voice-through-emotion",
                    "name": "Use a Quiet Pause and Physical Anchor When Your Voice Cracks",
                    "trigger_trap": (
                        "Your throat tightens mid-tribute, and you either talk faster to escape the stage or apologize repeatedly for tearing up."
                    ),
                    "fill_in_blank": (
                        "[Stop speaking. Press both feet flat on the floor. Take one slow breath in through your nose and out.] "
                        "[Optional plain line if needed: 'That one still hits hard.'] [Continue at half speed with the next short sentence.]"
                    ),
                    "prosody_cue": (
                        "Lower your volume slightly rather than pushing louder—pushing volume against a tight throat causes cracking."
                    ),
                    "failure_mode": (
                        "Fighting the pause or rushing the most meaningful line of the entire speech."
                    ),
                    "counter_move": (
                        "Treat a 4-second silent pause as part of the tribute—the room is rooting for you, not grading you."
                    ),
                    "epistemic_status": "provisional",
                },
                {
                    "id": "cer-quiet-drop-toast-close",
                    "name": "End Short With One Shared Gift and a Quiet Final Line",
                    "trigger_trap": (
                        "You finish your best story, keep rambling for two more minutes to 'wrap up,' and trail off with 'So yeah, anyway, congrats!'"
                    ),
                    "fill_in_blank": (
                        "What [Name] taught all of us is [one plain human gift]. "
                        "So tonight—[raise glass / look directly at the family or team]—here is to [one short, grounded wish or promise]."
                    ),
                    "prosody_cue": (
                        "Drop your pace and volume slightly on the final ten words, land cleanly on the last word, and hold eye contact for two beats."
                    ),
                    "failure_mode": (
                        "Adding a second ending after the emotional peak or rushing off the mic before the final line settles."
                    ),
                    "counter_move": (
                        "Write your last two sentences word for word, stop the instant they finish, and let the silence carry the applause or toast."
                    ),
                    "epistemic_status": "provisional",
                },
            ],
            "playbook_4_beats": [
                {
                    "beat": 1,
                    "label": "Anchor the Occasion Plainly",
                    "goal": "Unite the room by naming why everyone is gathered in one honest sentence.",
                    "script_frame": (
                        "We are here today because [Name / this team] showed us what [one real quality] looks like in everyday life."
                    ),
                    "prosody_cue": "Warm, unhurried opening; look across the room, not down at notes.",
                },
                {
                    "beat": 2,
                    "label": "Put One Vivid Scene on Screen",
                    "goal": "Show a single concrete moment that reveals character without clichés.",
                    "script_frame": (
                        "I still picture [place/day], when [concrete 15-second moment]. Nobody asked them to do it—they just did."
                    ),
                    "prosody_cue": "Conversational storytelling pace; pause right after the turning detail.",
                },
                {
                    "beat": 3,
                    "label": "Connect the Person to the Room",
                    "goal": "Translate the private story into what everyone present gets to carry forward.",
                    "script_frame": (
                        "That same quiet steadiness is what every person at these tables has felt from [Name] at one time or another."
                    ),
                    "prosody_cue": "Steady, inclusive tone; widen your gaze across the whole audience.",
                },
                {
                    "beat": 4,
                    "label": "Quiet-Drop Tribute Close",
                    "goal": "Leave one memorable, heartfelt sentence and stop cleanly.",
                    "script_frame": (
                        "We will carry [one gift] with us. Please join me in [raising a glass / honoring Name]: to [short grounded closing line]."
                    ),
                    "prosody_cue": "Slower, softer final line with downward inflection; hold two silent beats at the end.",
                },
            ],
            "drill_90s": {
                "title": "The 90-Second Zero-Cliché Tribute Drill",
                "setup": (
                    "Pick a real person you admire (a mentor, partner, parent, or retiring teammate). "
                    "Set a 90-second timer and deliver a short tribute without using a single generic cliché."
                ),
                "steps": [
                    "0:00-0:15 — Open with one plain sentence naming why the room is gathered—banned phrases: 'words cannot express', 'for those who don't know me', 'truly one of a kind'.",
                    "0:15-0:55 — Tell one specific 30-second scene with a real place and one concrete action that shows who they are.",
                    "0:55-1:10 — Practice a deliberate 4-second silent pause mid-tribute, feet planted, slow breath, then resume calmly at a slightly softer volume.",
                    "1:10-1:30 — Deliver your two-sentence quiet-drop closing line and stop completely without adding 'So yeah, thank you.'",
                ],
                "self_check": (
                    "Could someone who barely knew the person picture the exact scene you told, and did you stop cleanly right after your strongest final sentence?"
                ),
            },
            "verified_transcript_links": [
                {
                    "id": "ad-d8-01",
                    "corpus": "toastmasters-wave-1",
                    "video_id": "hZc2l3Pm2Sk",
                    "source_title": "How to Give a Memorable Toast",
                    "source_url": "https://www.youtube.com/watch?v=hZc2l3Pm2Sk",
                    "source_file": "raw-material/youtube/transcripts/toastmasters-wave-1/clean/086-hZc2l3Pm2Sk.txt",
                    "line_start": 35,
                    "line_end": 40,
                    "char_start": 1537,
                    "char_end": 1779,
                    "quote": (
                        "Platitudes, cliches, or long chronologies may not only bore some listeners; "
                        "they will steal the impact of your message. Instead, try to express what gave that person joy "
                        "and a sense of accomplishment."
                    ),
                    "takeaway": (
                        "Cut generic platitudes and birth-to-present timelines; focus on what genuinely brought the person joy and meaning."
                    ),
                    "disk_verified": True,
                    "epistemic_status": "provisional",
                },
                {
                    "id": "ad-d8-02",
                    "corpus": "matthew-dicks-wave-1",
                    "video_id": "1gcuEOpK3Jg",
                    "source_title": "How to Know If a Story Is Worth Telling",
                    "source_url": "https://www.youtube.com/watch?v=1gcuEOpK3Jg",
                    "source_file": "raw-material/youtube/transcripts/matthew-dicks-wave-1/clean/025-1gcuEOpK3Jg.txt",
                    "line_start": 109,
                    "line_end": 113,
                    "char_start": 3543,
                    "char_end": 3726,
                    "quote": (
                        "I think the tragedy of this world is that many of us walk through the world thinking "
                        "that the moments of our lives are meaningful only to us when the world needs to hear your stories."
                    ),
                    "takeaway": (
                        "Small, honest personal moments are never too ordinary for a tribute—those exact human details are what move a room."
                    ),
                    "disk_verified": True,
                    "epistemic_status": "provisional",
                },
                {
                    "id": "ad-d8-03",
                    "corpus": "matthew-dicks-wave-1",
                    "video_id": "6I9oD25ndm0",
                    "source_title": "Why Speeches Are Forgotten Without Story",
                    "source_url": "https://www.youtube.com/watch?v=6I9oD25ndm0",
                    "source_file": "raw-material/youtube/transcripts/matthew-dicks-wave-1/clean/046-6I9oD25ndm0.txt",
                    "line_start": 15,
                    "line_end": 20,
                    "char_start": 577,
                    "char_end": 726,
                    "quote": (
                        "they speak in sentences instead of speaking in stories everything you say will be forgotten "
                        "unless you give people a reason to remember what you said"
                    ),
                    "takeaway": (
                        "Polished tribute sentences fade quickly; one vivid human story gives the room a memory they will keep for years."
                    ),
                    "disk_verified": True,
                    "epistemic_status": "provisional",
                },
                {
                    "id": "ad-d8-04",
                    "corpus": "millercenter-speeches",
                    "video_id": "reagan-1986-challenger",
                    "source_title": "January 28, 1986: Address on the Space Shuttle \"Challenger\"",
                    "source_url": "https://millercenter.org/the-presidency/presidential-speeches/january-28-1986-address-space-shuttle-challenger",
                    "source_file": "raw-material/portals/millercenter-speeches/clean/reagan-1986-challenger.txt",
                    "line_start": 1,
                    "line_end": 1,
                    "char_start": 177,
                    "char_end": 365,
                    "quote": (
                        "Today is a day for mourning and remembering. Nancy and I are pained to the core by the tragedy "
                        "of the shuttle Challenger . We know we share this pain with all of the people of our country."
                    ),
                    "takeaway": (
                        "In high-grief public moments, plain words that name the shared pain directly create immediate dignity and unity."
                    ),
                    "disk_verified": True,
                    "epistemic_status": "provisional",
                },
            ],
            "non_fit_warning": (
                "Do not turn someone else's wedding, funeral, or retirement tribute into a self-centered spotlight, a roast that humiliates the honoree, or a partisan speech that divides the room."
            ),
            "epistemic_status": "provisional",
            "promoted_jobs": 0,
        },
    ]


def verify_all_gates(pack: dict[str, Any]) -> None:
    """Fail-closed validation of disk transcripts, canonical IDs, epistemic boundaries, and plain language."""
    # 1. Verify promotion-status.json matches strict provisional boundary
    if not PROMOTION_STATUS_PATH.is_file():
        raise FileNotFoundError(f"Missing promotion manifest: {PROMOTION_STATUS_PATH}")
    promo = json.loads(PROMOTION_STATUS_PATH.read_text(encoding="utf-8"))
    summary = promo.get("summary", {})
    assert summary.get("promoted_jobs") == 0, f"Expected 0 promoted jobs, got {summary.get('promoted_jobs')}"
    assert summary.get("total_jobs") == 18, f"Expected 18 total jobs, got {summary.get('total_jobs')}"

    assert pack["schema_version"] == "1.0"
    assert pack["pack_id"] == "applied-high-stakes-domains-pack"
    assert pack["epistemic_status"] == "provisional"
    assert type(pack["promoted_jobs"]) is int and pack["promoted_jobs"] == 0
    assert type(pack["total_jobs"]) is int and pack["total_jobs"] == 18

    # 2. Verify canonical engines and playbooks from master-speaking-architecture.json
    if not MASTER_ARCH_PATH.is_file():
        raise FileNotFoundError(f"Missing master architecture: {MASTER_ARCH_PATH}")
    master_arch = json.loads(MASTER_ARCH_PATH.read_text(encoding="utf-8"))
    valid_engines = {e["id"] for e in master_arch["engines"]}
    valid_playbooks = {p["id"] for p in master_arch["playbooks"]}

    # 3. Verify domains, schema structure, and 100% disk-verified transcript links
    domains = pack["domains"]
    assert len(domains) == 4, f"Expected 4 domains, got {len(domains)}"
    seen_domain_ids = tuple(d["id"] for d in domains)
    assert seen_domain_ids == CANONICAL_DOMAIN_IDS, (
        f"Domain IDs mismatch: got {seen_domain_ids}, expected {CANONICAL_DOMAIN_IDS}"
    )

    total_techniques = 0
    total_beats = 0
    total_links = 0
    disk_verified_count = 0

    for idx, dom in enumerate(domains, start=5):
        assert dom["number"] == idx, f"Expected domain number {idx}, got {dom['number']}"
        assert dom["epistemic_status"] == "provisional"
        assert type(dom["promoted_jobs"]) is int and dom["promoted_jobs"] == 0

        # Canonical mappings
        assert dom["mapped_engines"], f"Domain {dom['id']} has no mapped_engines"
        for eng_id in dom["mapped_engines"]:
            assert eng_id in valid_engines, f"Unknown engine '{eng_id}' in {dom['id']}"
        assert dom["mapped_playbooks"], f"Domain {dom['id']} has no mapped_playbooks"
        for pb_id in dom["mapped_playbooks"]:
            assert pb_id in valid_playbooks, f"Unknown playbook '{pb_id}' in {dom['id']}"
        assert dom["mapped_moves"], f"Domain {dom['id']} has no mapped_moves"
        for mv in dom["mapped_moves"]:
            assert type(mv) is int and 1 <= mv <= 27, f"Invalid move {mv!r} in {dom['id']}"

        # Deep Why Chain (exact 5 layers)
        why_chain = dom["deep_why_chain"]
        assert len(why_chain) == 5, f"Domain {dom['id']} deep_why_chain must have exactly 5 layers"
        for layer_idx, item in enumerate(why_chain, start=1):
            assert item["layer"] == layer_idx
            assert item["question"].strip().endswith("?")
            assert len(item["answer"].strip()) >= 40

        # Techniques (4 per domain)
        techniques = dom["techniques"]
        assert len(techniques) == 4, f"Domain {dom['id']} must have 4 techniques"
        for tech in techniques:
            for req_key in (
                "id",
                "name",
                "trigger_trap",
                "fill_in_blank",
                "prosody_cue",
                "failure_mode",
                "counter_move",
                "epistemic_status",
            ):
                assert tech.get(req_key), f"Missing {req_key} in technique {tech.get('id')}"
            assert tech["epistemic_status"] == "provisional"
        total_techniques += len(techniques)

        # 4-beat playbook
        beats = dom["playbook_4_beats"]
        assert len(beats) == 4, f"Domain {dom['id']} must have 4 playbook beats"
        for beat_idx, beat in enumerate(beats, start=1):
            assert beat["beat"] == beat_idx
            for req_key in ("label", "goal", "script_frame", "prosody_cue"):
                assert beat.get(req_key), f"Missing {req_key} in {dom['id']} beat {beat_idx}"
        total_beats += len(beats)

        # 90-second drill
        drill = dom["drill_90s"]
        for req_key in ("title", "setup", "steps", "self_check"):
            assert drill.get(req_key), f"Missing {req_key} in {dom['id']} drill_90s"
        assert isinstance(drill["steps"], list) and len(drill["steps"]) >= 3

        # Verified transcript links (4 per domain, 100% disk verified)
        links = dom["verified_transcript_links"]
        assert len(links) == 4, f"Domain {dom['id']} must have 4 verified_transcript_links"
        for link in links:
            src_rel = link["source_file"]
            src_abs = ROOT / src_rel
            if not src_abs.is_file():
                raise FileNotFoundError(f"Transcript file missing on disk: {src_rel}")
            raw_text = src_abs.read_text(encoding="utf-8")
            c_start = link["char_start"]
            c_end = link["char_end"]
            assert 0 <= c_start < c_end <= len(raw_text), (
                f"Invalid char offsets {c_start}:{c_end} for {src_rel} (len={len(raw_text)})"
            )
            disk_slice = normalize_ws(raw_text[c_start:c_end])
            expected_quote = link["quote"]
            if disk_slice != expected_quote:
                raise AssertionError(
                    f"Disk quote mismatch for {link['id']} ({src_rel} {c_start}:{c_end}):\n"
                    f"  DISK:     {disk_slice!r}\n"
                    f"  EXPECTED: {expected_quote!r}"
                )
            if FORBIDDEN_QUOTE_ARTIFACT_RE.search(expected_quote):
                raise AssertionError(f"Forbidden artifact in quote {link['id']}: {expected_quote!r}")
            # Verify 1-indexed line span matches char offsets
            calc_line_start = raw_text[:c_start].count("\n") + 1
            calc_line_end = raw_text[:c_end].count("\n") + 1
            assert link["line_start"] == calc_line_start and link["line_end"] == calc_line_end, (
                f"Line span mismatch for {link['id']}: stored L{link['line_start']}-L{link['line_end']}, "
                f"disk L{calc_line_start}-L{calc_line_end}"
            )
            assert link["source_url"].startswith("https://"), f"Invalid source_url for {link['id']}"
            assert link["disk_verified"] is True
            assert link["epistemic_status"] == "provisional"
            disk_verified_count += 1
        total_links += len(links)

    # 4. Verify totals
    totals = pack["totals"]
    assert totals["domains"] == 4
    assert totals["techniques"] == total_techniques == 16
    assert totals["playbook_beats"] == total_beats == 16
    assert totals["drills"] == 4
    assert totals["verified_transcript_links"] == total_links == 16
    assert totals["disk_verified_count"] == disk_verified_count == 16
    assert totals["disk_verified_ratio"] == 1.0

    # 5. Verify zero forbidden acoustic keys & zero buzzwords
    assert_no_forbidden_keys(pack, FORBIDDEN_PROSODY_KEYS)
    assert_plain_language(pack)


def render_markdown(pack: dict[str, Any]) -> str:
    """Render plain-language markdown companion document passing all repo validators."""
    lines: list[str] = [
        "# Applied High-Stakes Speaking Domains Pack (Domains 5–8)",
        "",
        "> **Canonical Move-First Reference:** Built directly on "
        "`analysis/transcript-backed-concrete-speaking-approaches.md` and "
        "`analysis/master-speaking-architecture.json`.",
        ">",
        f"> **Epistemic Status:** `{pack['epistemic_status']}` "
        f"(`{pack['promoted_jobs']}/{pack['total_jobs']}` communication jobs promoted). "
        f"{pack['claim_boundary']}",
        "",
        "## Pack Summary",
        "",
        f"- **Generated:** `{pack['generated_at']}` via `scripts/build_applied_domains_pack.py`",
        f"- **JSON Artifact:** `analysis/applied-domains-pack.json` (Schema `{pack['schema_version']}`)",
        f"- **Coverage:** {pack['totals']['domains']} applied high-stakes domains (Domains 5–8), "
        f"{pack['totals']['techniques']} concrete techniques, "
        f"{pack['totals']['playbook_beats']} playbook beats, "
        f"{pack['totals']['drills']} 90-second drills, and "
        f"{pack['totals']['disk_verified_count']}/{pack['totals']['verified_transcript_links']} "
        f"disk-verified verbatim transcript links (`{pack['totals']['disk_verified_ratio']:.1f}` ratio).",
        "",
        "| # | Domain ID | Domain | Sparring Persona | War-Room Event | Red-Team Sample | Teleprompter Preset |",
        "|---|---|---|---|---|---|---|",
    ]

    for dom in pack["domains"]:
        lines.append(
            f"| {dom['number']} | `{dom['id']}` | {dom['title']} | "
            f"`{dom['sparring_persona_id']}` | `{dom['war_room_event_type']}` | "
            f"`{dom['red_team_sample_id']}` | `{dom['teleprompter_preset']}` |"
        )

    for dom in pack["domains"]:
        lines.extend(
            [
                "",
                "---",
                "",
                f"## Domain {dom['number']}: {dom['title']} (`{dom['id']}`)",
                "",
                dom["plain_summary"],
                "",
                f"- **Mapped Master Engines:** {', '.join(f'`{e}`' for e in dom['mapped_engines'])}",
                f"- **Mapped Concrete Moves (1..27):** {', '.join(str(m) for m in dom['mapped_moves'])}",
                f"- **Mapped Playbooks:** {', '.join(f'`{p}`' for p in dom['mapped_playbooks'])}",
                f"- **Epistemic Status:** `{dom['epistemic_status']}` (`{dom['promoted_jobs']}/18` jobs promoted)",
                "",
                "### Deep 'Why?' Chain",
                "",
            ]
        )
        for item in dom["deep_why_chain"]:
            lines.append(f"{item['layer']}. **{item['question']}** {item['answer']}")

        lines.extend(["", "### 4 Concrete Repeatable Techniques", ""])
        for tech in dom["techniques"]:
            lines.extend(
                [
                    f"#### {tech['name']} (`{tech['id']}`)",
                    f"- **Trigger Trap:** {tech['trigger_trap']}",
                    f"- **Fill-in-the-Blank Script:** \"{tech['fill_in_blank']}\"",
                    f"- **Voice & Pacing Cue:** {tech['prosody_cue']}",
                    f"- **Failure Mode:** {tech['failure_mode']}",
                    f"- **Counter-Move:** {tech['counter_move']}",
                    "",
                ]
            )

        lines.extend(["### 4-Beat End-to-End Playbook", ""])
        for beat in dom["playbook_4_beats"]:
            lines.extend(
                [
                    f"{beat['beat']}. **{beat['label']}** — *{beat['goal']}*",
                    f"   - **Script Frame:** \"{beat['script_frame']}\"",
                    f"   - **Voice & Pacing Cue:** {beat['prosody_cue']}",
                ]
            )

        drill = dom["drill_90s"]
        lines.extend(
            [
                "",
                f"### 90-Second Self-Practice Drill: {drill['title']}",
                "",
                f"- **Setup:** {drill['setup']}",
            ]
        )
        for step in drill["steps"]:
            lines.append(f"- {step}")
        lines.append(f"- **Self-Check:** {drill['self_check']}")

        lines.extend(["", "### Disk-Verified Local Transcript Links", ""])
        for link in dom["verified_transcript_links"]:
            lines.extend(
                [
                    f"- **{link['id']}** — *{link['source_title']}* "
                    f"(`{link['source_file']}`, L{link['line_start']}-L{link['line_end']}, "
                    f"chars `{link['char_start']}:{link['char_end']}`):",
                    f"  > \"{link['quote']}\"",
                    f"  - **Practical Takeaway:** {link['takeaway']}",
                ]
            )

        lines.extend(
            [
                "",
                f"**When Not to Use This Playbook:** {dom['non_fit_warning']}",
            ]
        )

    lines.append("")
    return "\n".join(lines)


def main() -> int:
    generated_at = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    domains = build_domains()
    pack: dict[str, Any] = {
        "schema_version": "1.0",
        "pack_id": "applied-high-stakes-domains-pack",
        "epistemic_status": "provisional",
        "promoted_jobs": 0,
        "total_jobs": 18,
        "generated_at": generated_at,
        "claim_boundary": CLAIM_BOUNDARY,
        "totals": {
            "domains": len(domains),
            "techniques": sum(len(d["techniques"]) for d in domains),
            "playbook_beats": sum(len(d["playbook_4_beats"]) for d in domains),
            "drills": len(domains),
            "verified_transcript_links": sum(len(d["verified_transcript_links"]) for d in domains),
            "disk_verified_count": sum(len(d["verified_transcript_links"]) for d in domains),
            "disk_verified_ratio": 1.0,
        },
        "domains": domains,
    }

    # Fail-closed validation BEFORE writing any output files
    verify_all_gates(pack)
    md_text = render_markdown(pack)

    # Verify markdown guardrails before writing
    assert "analysis/transcript-backed-concrete-speaking-approaches.md" in md_text

    OUT_JSON.write_text(json.dumps(pack, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    OUT_MD.write_text(md_text, encoding="utf-8")

    print(
        f"Applied Domains Pack built successfully:\n"
        f"  JSON: {OUT_JSON.relative_to(ROOT)}\n"
        f"  MD:   {OUT_MD.relative_to(ROOT)}\n"
        f"  Totals: {pack['totals']['domains']} domains, {pack['totals']['techniques']} techniques, "
        f"{pack['totals']['playbook_beats']} playbook beats, {pack['totals']['drills']} drills, "
        f"{pack['totals']['disk_verified_count']}/{pack['totals']['verified_transcript_links']} "
        f"disk-verified transcript links (ratio={pack['totals']['disk_verified_ratio']:.1f})\n"
        f"  Epistemic status: {pack['epistemic_status']} ({pack['promoted_jobs']}/{pack['total_jobs']} jobs promoted)"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
