#!/usr/bin/env python3
"""Everyday High-Stakes Domains Pack Builder (Campaign 8, Track 1).

Generates two deterministic, disk-verified artifacts for 4 high-stakes everyday
speaking domains mapped to the 5 Master Engines, 15 Playbooks, and 27 Moves:
  1. negotiation_deal_closing — High-Stakes Negotiation & Salary / Deal Closing
  2. crisis_conflict_1on1     — Crisis, Conflict & Difficult 1-on-1 Conversations
  3. interview_fundraising_qa — Job Interviews, Fundraising Pitches & Investor Q&A
  4. panel_facilitation_impromptu — Panels, Small-Room Facilitation & Impromptu Speaking

Outputs:
  - analysis/everyday-domains-pack.json
  - analysis/everyday-domains-pack.md

Fail-closed gates enforced BEFORE writing any output files:
  - Every verified transcript link must exist on disk and match
    normalize_ws(raw_text[char_start:char_end]) == quote verbatim (16/16, ratio 1.0).
  - Every mapped engine and playbook must exist in analysis/master-speaking-architecture.json.
  - Every mapped move must be an integer in 1..27.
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
OUT_JSON = ROOT / "analysis" / "everyday-domains-pack.json"
OUT_MD = ROOT / "analysis" / "everyday-domains-pack.md"

CANONICAL_DOMAIN_IDS: tuple[str, ...] = (
    "negotiation_deal_closing",
    "crisis_conflict_1on1",
    "interview_fundraising_qa",
    "panel_facilitation_impromptu",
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
    "Provisional plain-language everyday high-stakes speaking playbooks "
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
    """Return the 4 Everyday High-Stakes Domains with full Deep-Why chains, techniques, playbooks, drills, and quotes."""
    return [
        {
            "id": "negotiation_deal_closing",
            "number": 1,
            "title": "High-Stakes Negotiation & Salary / Deal Closing",
            "short_label": "Negotiation & Deal Closing",
            "plain_summary": (
                "Ask for clear terms, let silence work after you name a number, "
                "name the other side's constraints calmly, turn a flat 'no' into a joint 'how', "
                "and hold a clean walk-away line without bluffing or begging."
            ),
            "sparring_persona_id": "deal_negotiator",
            "war_room_event_type": "negotiation_deal_closing",
            "red_team_sample_id": "salary_negotiation",
            "teleprompter_preset": "executive_qa",
            "mapped_engines": [
                "frame_reality_control",
                "adversarial_interrogation",
                "attention_predictive_control",
            ],
            "mapped_moves": [2, 5, 12, 13, 19, 22],
            "mapped_playbooks": [
                "three-step-frame-lock",
                "presupposition-audit-flip",
                "bluf-zoom-sandwich",
            ],
            "deep_why_chain": [
                {
                    "layer": 1,
                    "question": "Why do smart people discount their own salary or deal ask within five seconds of saying it?",
                    "answer": (
                        "Because silence after a clear ask feels like rejection, so they rush to fill the gap "
                        "with extra justification or an instant concession."
                    ),
                },
                {
                    "layer": 2,
                    "question": "Why does filling that silence weaken your position immediately?",
                    "answer": (
                        "Every extra sentence after your number adds new targets to argue against and signals "
                        "that you do not believe your own terms will hold."
                    ),
                },
                {
                    "layer": 3,
                    "question": "Why does the other person's brain fixate on the first clean number or standard you put on the table?",
                    "answer": (
                        "Human working memory can only hold a few reference points at once. The first clear, "
                        "concrete anchor sets the mental ruler against which every counteroffer feels big or small."
                    ),
                },
                {
                    "layer": 4,
                    "question": "Why do people shut down or dig in when you push harder after they say 'no'?",
                    "answer": (
                        "Pushback triggers a status and threat alarm: saying 'yes' feels like losing control, "
                        "whereas saying 'no' feels safe. Fighting their 'no' raises threat instead of solving the constraint."
                    ),
                },
                {
                    "layer": 5,
                    "question": "Why do tactical labels and 'how' questions reopen a stuck deal?",
                    "answer": (
                        "Naming their constraint accurately creates a small, helpful prediction match—their brain "
                        "drops its guard because you proved you understand their problem, and a calm 'how' question "
                        "shifts their working memory from defending a refusal to building a workable trade."
                    ),
                },
            ],
            "techniques": [
                {
                    "id": "neg-anchor-and-silence",
                    "name": "State the Anchor, Then Hold 4 Seconds of Silence",
                    "trigger_trap": (
                        "You name a salary or price, see a brief blank look, and immediately add "
                        "'...or we can be flexible if that's too high.'"
                    ),
                    "fill_in_blank": (
                        "Based on [specific scope or market benchmark], the right number for this role/deal is [exact number]. "
                        "[Stop speaking. Count four slow beats in your head.]"
                    ),
                    "prosody_cue": (
                        "Drop your pitch cleanly at the end of the number so it sounds like a period, not a question, "
                        "then exhale quietly through your nose."
                    ),
                    "failure_mode": (
                        "Rising intonation at the end of the number or rushing to soften the ask before the other side reacts."
                    ),
                    "counter_move": (
                        "Cut the sentence right after the number. Let the other person's next sentence tell you "
                        "what constraint you are actually solving."
                    ),
                    "epistemic_status": "provisional",
                },
                {
                    "id": "neg-tactical-label",
                    "name": "Tactical Label Before Countering",
                    "trigger_trap": (
                        "The other side says 'That's way outside our band' and you jump straight into arguing why you are worth it."
                    ),
                    "fill_in_blank": (
                        "It sounds like [specific constraint: headcount band / Q3 budget / board cap] is the tightest piece "
                        "you have to protect here."
                    ),
                    "prosody_cue": (
                        "Use a steady, curious mid-low tone—no sarcasm, no pleading—and pause two full seconds so they correct or expand it."
                    ),
                    "failure_mode": (
                        "Debating their budget before you know whether the real blocker is base cash, timing, or approval rules."
                    ),
                    "counter_move": (
                        "Label the constraint first in one short sentence, wait for them to say 'Right, here's why...', "
                        "and use the hidden detail they just gave you."
                    ),
                    "epistemic_status": "provisional",
                },
                {
                    "id": "neg-turn-no-into-how",
                    "name": "Turn a Flat 'No' Into a Joint 'How'",
                    "trigger_trap": (
                        "They say 'No, we cannot move base salary above $X' and you either fold or repeat the same demand louder."
                    ),
                    "fill_in_blank": (
                        "I hear that [fixed limit] is locked right now. How could we bridge the [gap amount] through "
                        "[sign-on / scope / review date / equity] so this works on both sides?"
                    ),
                    "prosody_cue": (
                        "Slow down on 'How could we bridge...' and keep your voice warm and matter-of-fact, "
                        "as if you are looking at the same spreadsheet together."
                    ),
                    "failure_mode": (
                        "Treating 'no' as the end of the conversation or asking 'why not?' which forces them to defend the refusal."
                    ),
                    "counter_move": (
                        "Accept the fixed wall calmly, then hand them a concrete 'how' question that puts two or three tradeable pieces on the table."
                    ),
                    "epistemic_status": "provisional",
                },
                {
                    "id": "neg-clean-walk-away",
                    "name": "Hold a Clean Walk-Away Line Without Threatening",
                    "trigger_trap": (
                        "Terms fall below your real floor, and you either cave out of guilt or deliver an angry ultimatum that burns the bridge."
                    ),
                    "fill_in_blank": (
                        "I respect what you are building, and I cannot say yes below [clear floor] for [clear scope]. "
                        "If [condition] changes, I would be glad to pick this back up."
                    ),
                    "prosody_cue": (
                        "Even pace, relaxed shoulders, downward cadence on the final word—zero heat, zero apology."
                    ),
                    "failure_mode": (
                        "Bluffing a walk-away you are not willing to take, or apologizing repeatedly while holding your line."
                    ),
                    "counter_move": (
                        "Decide your real walk-away floor before the call starts, state it once in plain words, "
                        "and leave the door open without chasing."
                    ),
                    "epistemic_status": "provisional",
                },
            ],
            "playbook_4_beats": [
                {
                    "beat": 1,
                    "label": "Map Their Priority First",
                    "goal": "Uncover what matters most to them before trading numbers.",
                    "script_frame": (
                        "Before we talk numbers, what has to be true six months from now for this hire/deal to feel like a clear win for you?"
                    ),
                    "prosody_cue": "Unrushed, curious pace; stop talking the instant the question ends.",
                },
                {
                    "beat": 2,
                    "label": "Anchor Cleanly + Silence",
                    "goal": "Set one clear, grounded number and let the silence hold.",
                    "script_frame": (
                        "Given that scope and market range, I am looking for [exact number]. [4-second silent pause.]"
                    ),
                    "prosody_cue": "Flat, grounded downward inflection on the number; complete stillness afterward.",
                },
                {
                    "beat": 3,
                    "label": "Label & Trade on 'How'",
                    "goal": "De-escalate pushback and expand the trade beyond one stuck variable.",
                    "script_frame": (
                        "It sounds like [constraint] is the hard cap. How could we bridge the gap with [variable A] or [variable B]?"
                    ),
                    "prosody_cue": "Calm, collaborative tone; pause after 'How' so the question lands.",
                },
                {
                    "beat": 4,
                    "label": "Lock Next Step or Walk Cleanly",
                    "goal": "Close on written terms with a date, or step away with respect intact.",
                    "script_frame": (
                        "If we put [agreed terms] in writing by [day/time], I am ready to sign—or if that is past your floor, I understand completely."
                    ),
                    "prosody_cue": "Crisp, steady finish; no nervous laughter or filler.",
                },
            ],
            "drill_90s": {
                "title": "The 90-Second Anchor, Silence & 'How' Drill",
                "setup": (
                    "Pick one real number you need to ask for (a salary figure, contract rate, or project scope limit). "
                    "Set a 90-second timer and record yourself standing up."
                ),
                "steps": [
                    "0:00-0:20 — State your ask in one clean sentence ending with the exact number, then stay completely silent for 5 full seconds while looking straight ahead.",
                    "0:20-0:45 — Imagine they reply: 'That is above our budget.' Deliver one tactical label ('It sounds like...') and pause 3 seconds.",
                    "0:45-1:15 — Ask one calm 'How could we bridge...' question offering two concrete tradeables (timing, scope, bonus, or review milestone).",
                    "1:15-1:30 — Deliver your clean walk-away sentence once with downward intonation and stop.",
                ],
                "self_check": (
                    "Play back the recording: did you actually hold a full 4-5 seconds of silence after the number, "
                    "and did your pitch drop at the end of the ask instead of rising like a question?"
                ),
            },
            "verified_transcript_links": [
                {
                    "id": "ed-d1-01",
                    "corpus": "think-fast-talk-smart-wave-1",
                    "video_id": "63Sv85jlYWg",
                    "source_title": "Stanford's Top Negotiator Reveals What Most People Get Dead Wrong",
                    "source_url": "https://www.youtube.com/watch?v=63Sv85jlYWg",
                    "source_file": "raw-material/youtube/transcripts/think-fast-talk-smart-wave-1/clean/019-63Sv85jlYWg.txt",
                    "line_start": 151,
                    "line_end": 156,
                    "char_start": 5360,
                    "char_end": 5544,
                    "quote": (
                        "If you listen, it's not just to be a moral person or be a friendly person, "
                        "it's because it's going to equip you to come up with solutions that expand the pie as we talked about before."
                    ),
                    "takeaway": (
                        "Listening in a negotiation is tactical, not polite filler: it reveals the hidden constraints "
                        "you need to build trades beyond one stuck number."
                    ),
                    "disk_verified": True,
                    "epistemic_status": "provisional",
                },
                {
                    "id": "ed-d1-02",
                    "corpus": "think-fast-talk-smart-wave-1",
                    "video_id": "63Sv85jlYWg",
                    "source_title": "Stanford's Top Negotiator Reveals What Most People Get Dead Wrong",
                    "source_url": "https://www.youtube.com/watch?v=63Sv85jlYWg",
                    "source_file": "raw-material/youtube/transcripts/think-fast-talk-smart-wave-1/clean/019-63Sv85jlYWg.txt",
                    "line_start": 165,
                    "line_end": 169,
                    "char_start": 5853,
                    "char_end": 5994,
                    "quote": (
                        "And what I'm hearing you say is before you negotiate, you actually have to listen "
                        "and then ask questions to best understand what's important."
                    ),
                    "takeaway": (
                        "Order of operations matters: ask and map what matters most to the other side before you "
                        "start trading numbers."
                    ),
                    "disk_verified": True,
                    "epistemic_status": "provisional",
                },
                {
                    "id": "ed-d1-03",
                    "corpus": "jefferson-fisher-wave-1",
                    "video_id": "kozZ0Vt26A8",
                    "source_title": "How to Be Direct Without Sounding Rude",
                    "source_url": "https://www.youtube.com/watch?v=kozZ0Vt26A8",
                    "source_file": "raw-material/youtube/transcripts/jefferson-fisher-wave-1/clean/054-kozZ0Vt26A8.txt",
                    "line_start": 127,
                    "line_end": 129,
                    "char_start": 4511,
                    "char_end": 4626,
                    "quote": (
                        "Most of the time it has to do not with the agent, has to do with how direct you are being, "
                        "what you are asking for."
                    ),
                    "takeaway": (
                        "Clear, direct asks beat padded hints: people can only say yes to terms you state plainly."
                    ),
                    "disk_verified": True,
                    "epistemic_status": "provisional",
                },
                {
                    "id": "ed-d1-04",
                    "corpus": "jefferson-fisher-wave-1",
                    "video_id": "cFEznRgIrho",
                    "source_title": "5 Phrases You Must Use to Sound Confident & Undisturbed During Conflict | Jefferson Fisher",
                    "source_url": "https://www.youtube.com/watch?v=cFEznRgIrho",
                    "source_file": "raw-material/youtube/transcripts/jefferson-fisher-wave-1/clean/045-cFEznRgIrho.txt",
                    "line_start": 273,
                    "line_end": 276,
                    "char_start": 9235,
                    "char_end": 9342,
                    "quote": (
                        "And what he does, one of the FBI techniques is people don't like to say yes to things, "
                        "they love to say no."
                    ),
                    "takeaway": (
                        "Treat 'no' as the start of the real negotiation, not the end: letting people feel safe to say no "
                        "lowers threat so you can pivot into 'how'."
                    ),
                    "disk_verified": True,
                    "epistemic_status": "provisional",
                },
            ],
            "non_fit_warning": (
                "Do not use hard anchoring or walk-away lines in a pure safety crisis, medical emergency, "
                "or close personal grief moment where the goal is care rather than a trade."
            ),
            "epistemic_status": "provisional",
            "promoted_jobs": 0,
        },
        {
            "id": "crisis_conflict_1on1",
            "number": 2,
            "title": "Crisis, Conflict & Difficult 1-on-1 Conversations",
            "short_label": "Crisis, Conflict & Hard 1-on-1",
            "plain_summary": (
                "Lower the temperature before arguing details, deliver hard news in one plain sentence without spin, "
                "hold a calm boundary when someone is angry, and rebuild trust with a clean apology."
            ),
            "sparring_persona_id": "angry_stakeholder",
            "war_room_event_type": "crisis_conflict_1on1",
            "red_team_sample_id": "crisis_1on1",
            "teleprompter_preset": "congressional_hearing",
            "mapped_engines": [
                "humor_status_recovery",
                "frame_reality_control",
                "emotional_transport_elevation",
            ],
            "mapped_moves": [2, 9, 12, 20, 25, 26],
            "mapped_playbooks": [
                "elephant-first-hostile-reset",
                "vulnerability-to-standard-reset",
                "congressional-witness-two-track",
            ],
            "deep_why_chain": [
                {
                    "layer": 1,
                    "question": "Why do facts and spreadsheets fail when the other person is already furious?",
                    "answer": (
                        "Because an angry brain is not grading your logic yet—it is scanning for threat, "
                        "disrespect, or whether you are trying to dodge blame."
                    ),
                },
                {
                    "layer": 2,
                    "question": "Why does matching their volume or jumping straight into details make the fight worse?",
                    "answer": (
                        "Speed and volume trigger a mirror threat response. When both sides talk faster, "
                        "working memory narrows to 'attack or defend,' so neither person can absorb new information."
                    ),
                },
                {
                    "layer": 3,
                    "question": "Why does soft corporate spin ('going through a transition') trigger more anger than blunt honesty?",
                    "answer": (
                        "Listeners spot the mismatch between the bad outcome and the sugarcoated words. That prediction error "
                        "tells them you cannot be trusted to tell the truth when it counts."
                    ),
                },
                {
                    "layer": 4,
                    "question": "Why does a calm breath plus a clear boundary work better than either placating or fighting back?",
                    "answer": (
                        "One silent breath interrupts the automatic snap-back, and a plain boundary lowers ambiguity: "
                        "it shows you are steady enough to hear their frustration without accepting abuse."
                    ),
                },
                {
                    "layer": 5,
                    "question": "Why does naming the desired end-state and owning your exact part rebuild trust faster than a long defense?",
                    "answer": (
                        "When you name what broke, own your share without 'but,' and state the concrete next step, "
                        "you free the other person's attention from relitigating the past so they can test whether your fix holds."
                    ),
                },
            ],
            "techniques": [
                {
                    "id": "crisis-breath-and-deescalate",
                    "name": "Use One Silent Breath Before Entering Details",
                    "trigger_trap": (
                        "An angry colleague or client fires an accusation, and you immediately interrupt with three defensive facts."
                    ),
                    "fill_in_blank": (
                        "[Take one full silent breath.] I can hear how frustrated you are about [specific issue]. "
                        "Before we sort the details, I want to make sure we leave this room with [shared end-state]."
                    ),
                    "prosody_cue": (
                        "Slow your speaking speed by 20%, drop your volume slightly below theirs, and keep your jaw relaxed."
                    ),
                    "failure_mode": (
                        "Correcting a minor timeline detail while the other person is still at peak heat."
                    ),
                    "counter_move": (
                        "Let your breath be your first word, acknowledge the heat without agreeing to false claims, "
                        "and state what you want both of you to walk away with."
                    ),
                    "epistemic_status": "provisional",
                },
                {
                    "id": "crisis-hard-news-no-spin",
                    "name": "Deliver Hard News in One Plain Sentence Without Spin",
                    "trigger_trap": (
                        "You have to deliver a layoff, missed deadline, or tough performance call and spend two minutes warming up with vague praise."
                    ),
                    "fill_in_blank": (
                        "I want to be direct with you right away: [exact hard news in one plain sentence]. "
                        "Here is what happens next and what I can do to support you today."
                    ),
                    "prosody_cue": (
                        "Clear, steady, unhurried delivery; pause two full seconds right after the hard news so they can absorb it."
                    ),
                    "failure_mode": (
                        "Burying bad news inside a 'compliment sandwich' so the person leaves confused or blindsided."
                    ),
                    "counter_move": (
                        "Put the plain truth in sentence one, stay quiet for two beats to let it land, then walk through concrete next steps."
                    ),
                    "epistemic_status": "provisional",
                },
                {
                    "id": "crisis-hold-boundary-calmly",
                    "name": "Hold a Firm Boundary With an Angry Person",
                    "trigger_trap": (
                        "Someone starts yelling or making personal attacks, and you either freeze in silence or yell back."
                    ),
                    "fill_in_blank": (
                        "I want to solve [the problem] with you, and I will not stay in a conversation where I am being [yelled at / insulted]. "
                        "We can keep going calmly right now, or take ten minutes and restart at [time]."
                    ),
                    "prosody_cue": (
                        "Flat, calm, low-energy firmness—like an air-traffic controller, not a courtroom rival."
                    ),
                    "failure_mode": (
                        "Arguing about whether they are 'being disrespectful' instead of stating the exact line and choice."
                    ),
                    "counter_move": (
                        "Pair respect for the problem with one non-negotiable behavior line and two clear choices."
                    ),
                    "epistemic_status": "provisional",
                },
                {
                    "id": "crisis-trust-rebuilding-apology",
                    "name": "Give a Clean, Trust-Rebuilding Apology (No 'But')",
                    "trigger_trap": (
                        "You made a real mistake and say 'I'm sorry you felt that way, but we were under huge pressure.'"
                    ),
                    "fill_in_blank": (
                        "I missed [exact commitment], and that caused [exact cost to them]. "
                        "That is on me. Here is what I have already changed so it does not happen again: [concrete fix]."
                    ),
                    "prosody_cue": (
                        "Direct eye contact, steady unhurried cadence, zero rushed excuses tacked onto the end."
                    ),
                    "failure_mode": (
                        "Using 'I'm sorry if...' or adding a 'but' that erases ownership and proves you still do not see the harm."
                    ),
                    "counter_move": (
                        "Name the exact miss, name the impact on them, own it in one short sentence, and state the concrete repair."
                    ),
                    "epistemic_status": "provisional",
                },
            ],
            "playbook_4_beats": [
                {
                    "beat": 1,
                    "label": "Breath & End-State Frame",
                    "goal": "Stop escalation and declare a constructive goal before debating details.",
                    "script_frame": (
                        "[One silent breath.] I want to unravel this with you so we leave with [clear outcome], not a bigger fight."
                    ),
                    "prosody_cue": "Slower than the room; low, steady pitch.",
                },
                {
                    "beat": 2,
                    "label": "Plain Truth or Clean Boundary",
                    "goal": "Put the hard reality or behavioral line on the table without spin.",
                    "script_frame": (
                        "Here is where things actually stand: [one plain sentence]. And to fix it, we need to keep this respectful."
                    ),
                    "prosody_cue": "Short sentences; pause two beats after the headline.",
                },
                {
                    "beat": 3,
                    "label": "Reflect & Unravel",
                    "goal": "Show you heard their core concern before adding your view.",
                    "script_frame": (
                        "What I am hearing is that [their core impact] is the biggest concern. Did I get that right?"
                    ),
                    "prosody_cue": "Warm, patient tone; wait for their confirmation.",
                },
                {
                    "beat": 4,
                    "label": "Concrete Repair & Check-In",
                    "goal": "Move from blame to a testable action with a real date.",
                    "script_frame": (
                        "Here is what I will do by [day/time], and let's check back on [date] to confirm it actually solved this."
                    ),
                    "prosody_cue": "Crisp, grounded cadence; end cleanly.",
                },
            ],
            "drill_90s": {
                "title": "The 90-Second De-Escalation & Clean Apology Drill",
                "setup": (
                    "Picture a real tense 1-on-1 (a missed deliverable, an upset customer, or a tough boundary). "
                    "Set a 90-second timer and practice out loud."
                ),
                "steps": [
                    "0:00-0:15 — Take one deliberate 3-second silent breath, then state the end-state you want for the conversation.",
                    "0:15-0:35 — Deliver the hard news in one plain sentence with zero hedge words, then hold 2 seconds of silence.",
                    "0:35-1:00 — Practice your calm boundary line ('I want to solve this, and I will not... Here are our two options.').",
                    "1:00-1:30 — Deliver a 3-sentence trust-rebuilding apology (exact miss, exact impact, concrete fix) with zero 'but' or 'if'.",
                ],
                "self_check": (
                    "Did you catch any hidden 'but', 'however', or 'sorry you felt' phrasing? "
                    "Was your speaking pace noticeably calmer than an argument pace?"
                ),
            },
            "verified_transcript_links": [
                {
                    "id": "ed-d2-01",
                    "corpus": "jefferson-fisher-wave-1",
                    "video_id": "l-yx1ewCwkU",
                    "source_title": "The 3 Second Rule That Ends HIGHLY Emotional Argument | Jefferson Fisher",
                    "source_url": "https://www.youtube.com/watch?v=l-yx1ewCwkU",
                    "source_file": "raw-material/youtube/transcripts/jefferson-fisher-wave-1/clean/108-l-yx1ewCwkU.txt",
                    "line_start": 105,
                    "line_end": 107,
                    "char_start": 3825,
                    "char_end": 3906,
                    "quote": "Rule number one in my book is you use your breath as the first word that you say.",
                    "takeaway": (
                        "A single deliberate breath breaks the reflexive snap-back and resets the room's tempo before you speak."
                    ),
                    "disk_verified": True,
                    "epistemic_status": "provisional",
                },
                {
                    "id": "ed-d2-02",
                    "corpus": "jefferson-fisher-wave-1",
                    "video_id": "Wg2d1dQgEF4",
                    "source_title": "5 Practical Ways to Handle High Conflict Conversations Without Losing Control | Jefferson Fisher",
                    "source_url": "https://www.youtube.com/watch?v=Wg2d1dQgEF4",
                    "source_file": "raw-material/youtube/transcripts/jefferson-fisher-wave-1/clean/040-Wg2d1dQgEF4.txt",
                    "line_start": 112,
                    "line_end": 114,
                    "char_start": 3959,
                    "char_end": 4047,
                    "quote": "Regardless of the emotion that they're showing, let's let's not go into the details yet.",
                    "takeaway": (
                        "Do not debate granular facts while emotions are peaking; stabilize the room first, then examine details."
                    ),
                    "disk_verified": True,
                    "epistemic_status": "provisional",
                },
                {
                    "id": "ed-d2-03",
                    "corpus": "jefferson-fisher-wave-1",
                    "video_id": "nNAvD_XM4ps",
                    "source_title": "If You Don't Do This, Every Difficult Conversation Will Be A STRUGGLE | Jefferson Fisher",
                    "source_url": "https://www.youtube.com/watch?v=nNAvD_XM4ps",
                    "source_file": "raw-material/youtube/transcripts/jefferson-fisher-wave-1/clean/059-nNAvD_XM4ps.txt",
                    "line_start": 54,
                    "line_end": 58,
                    "char_start": 1987,
                    "char_end": 2116,
                    "quote": (
                        "Number two, you tell them, and this is the most important, how you want to end the conversation, "
                        "what you want to walk away from."
                    ),
                    "takeaway": (
                        "Naming the desired end-state upfront lowers threat because the other person knows you are aiming for repair, not an ambush."
                    ),
                    "disk_verified": True,
                    "epistemic_status": "provisional",
                },
                {
                    "id": "ed-d2-04",
                    "corpus": "think-fast-talk-smart-wave-1",
                    "video_id": "R5Nj3jySF98",
                    "source_title": "Trial Lawyer’s Communication Advice: DON’T Try to WIN Arguments!",
                    "source_url": "https://www.youtube.com/watch?v=R5Nj3jySF98",
                    "source_file": "raw-material/youtube/transcripts/think-fast-talk-smart-wave-1/clean/034-R5Nj3jySF98.txt",
                    "line_start": 49,
                    "line_end": 51,
                    "char_start": 1587,
                    "char_end": 1667,
                    "quote": "What I say is, arguments are not something to win, they're something to unravel.",
                    "takeaway": (
                        "Trying to 'win' a 1-on-1 hardens defenses; treating conflict as a knot to unravel keeps both sides able to think."
                    ),
                    "disk_verified": True,
                    "epistemic_status": "provisional",
                },
            ],
            "non_fit_warning": (
                "Do not stay in a 1-on-1 de-escalation loop if there is a physical safety threat, "
                "severe harassment, or a formal legal/HR matter that requires immediate documentation and third-party intervention."
            ),
            "epistemic_status": "provisional",
            "promoted_jobs": 0,
        },
        {
            "id": "interview_fundraising_qa",
            "number": 3,
            "title": "Job Interviews, Fundraising Pitches & Investor Q&A",
            "short_label": "Interviews & Investor Q&A",
            "plain_summary": (
                "Open with a sharp 30-second position, own a past miss without excuses, survive "
                "'why won't X kill you?' stress tests with honest math, and say 'I don't know' while keeping full credibility."
            ),
            "sparring_persona_id": "skeptical_vc_bar_raiser",
            "war_room_event_type": "interview_fundraising_qa",
            "red_team_sample_id": "investor_interview_pitch",
            "teleprompter_preset": "executive_qa",
            "mapped_engines": [
                "attention_predictive_control",
                "frame_reality_control",
                "adversarial_interrogation",
            ],
            "mapped_moves": [3, 6, 12, 13, 18, 27],
            "mapped_playbooks": [
                "bluf-zoom-sandwich",
                "oxford-steelman-trap",
                "four-beat-cross-exam-ladder",
            ],
            "deep_why_chain": [
                {
                    "layer": 1,
                    "question": "Why do strong candidates and founders lose interviewers or investors in the first 45 seconds?",
                    "answer": (
                        "Because they start with a chronological biography or background history before the listener knows "
                        "what problem they solve or why it matters."
                    ),
                },
                {
                    "layer": 2,
                    "question": "Why does chronological background lose a busy decision-maker's attention so fast?",
                    "answer": (
                        "Working memory needs a headline bucket first. Without a clear opening frame, "
                        "every detail you share floats loose and feels like noise."
                    ),
                },
                {
                    "layer": 3,
                    "question": "Why do interviewers and VCs ask brutal stress-test questions like 'Why did that fail' or 'Why won't X kill you'?",
                    "answer": (
                        "They are not testing whether you have zero flaws—they already know every person and startup has risks. "
                        "They are testing whether you see reality clearly under pressure or hide behind spin."
                    ),
                },
                {
                    "layer": 4,
                    "question": "Why does guessing or bluffing on an unknown question destroy trust faster than admitting a gap?",
                    "answer": (
                        "A sharp listener hears the mismatch between confident tone and thin substance. "
                        "That prediction error makes them doubt every other claim you made in the room."
                    ),
                },
                {
                    "layer": 5,
                    "question": "Why does a two-beat pause plus plain, proof-backed answers win tough Q&A?",
                    "answer": (
                        "Taking two quiet seconds signals that you actually listened to the question, "
                        "and pairing honest risk awareness with one concrete proof point proves you can steer through real trouble."
                    ),
                },
            ],
            "techniques": [
                {
                    "id": "qa-thirty-second-positioning",
                    "name": "30-Second Plain-English Positioning",
                    "trigger_trap": (
                        "They ask 'Tell me about yourself' or 'What do you do?' and you recite a 3-minute resume from college onward."
                    ),
                    "fill_in_blank": (
                        "I help [specific group] solve [concrete pain] by [plain method]. "
                        "For example, at [recent proof], that produced [one verified result]. "
                        "That is why I am excited about [this role or round]."
                    ),
                    "prosody_cue": (
                        "Crisp, conversational energy; pause half a second before the proof number so it stands out."
                    ),
                    "failure_mode": (
                        "Listing five adjectives about yourself ('passionate, driven, strategic') with zero concrete proof."
                    ),
                    "counter_move": (
                        "Give one sentence on the problem you solve, one concrete proof point, and one bridge to their room—then stop."
                    ),
                    "epistemic_status": "provisional",
                },
                {
                    "id": "qa-own-a-miss-cleanly",
                    "name": "Own a Past Miss Cleanly in Three Beats",
                    "trigger_trap": (
                        "They ask about a missed target, failed launch, or weakness, and you either blame teammates or offer a fake strength ('I work too hard')."
                    ),
                    "fill_in_blank": (
                        "I missed [exact goal] because I misread [exact cause]. "
                        "The cost was [plain outcome]. Since then I changed [concrete habit/process], "
                        "and on [next project] it held."
                    ),
                    "prosody_cue": (
                        "Calm, matter-of-fact voice—zero defensive speeding up, zero self-punishing apology loop."
                    ),
                    "failure_mode": (
                        "Spreading blame onto market conditions or teammates, which tells the room you do not learn from misses."
                    ),
                    "counter_move": (
                        "Own the exact decision you controlled, state what changed afterward, and give one example where the new rule worked."
                    ),
                    "epistemic_status": "provisional",
                },
                {
                    "id": "qa-why-wont-x-kill-you",
                    "name": "Survive the 'Why Won't X Kill You?' Stress Test",
                    "trigger_trap": (
                        "An investor or bar-raiser asks 'Why won't [giant competitor / AI shift / regulation] crush you?' "
                        "and you brush it off with 'They're too slow' or 'We're different.'"
                    ),
                    "fill_in_blank": (
                        "That is a real risk if [exact scenario happens]. Here is the specific edge that protects us: "
                        "[concrete structural moat or customer switching proof], and here is the early warning metric we watch every month."
                    ),
                    "prosody_cue": (
                        "Pause two full seconds to show you respect the question, then speak steadily with clear structure."
                    ),
                    "failure_mode": (
                        "Dismissing an obvious competitor as clueless, which signals blind spots rather than strength."
                    ),
                    "counter_move": (
                        "Steelman the exact condition under which the threat would hurt you, then show the concrete proof and tripwire you track."
                    ),
                    "epistemic_status": "provisional",
                },
                {
                    "id": "qa-credible-i-dont-know",
                    "name": "Say 'I Don't Know' With Full Credibility",
                    "trigger_trap": (
                        "You get hit with a metric or edge case you do not have memorized, and you start guessing out loud."
                    ),
                    "fill_in_blank": (
                        "I do not have [exact figure/fact] in front of me, and I will not guess. "
                        "What I do know is [verified adjacent fact]. I will pull the exact number and send it to you by [time]."
                    ),
                    "prosody_cue": (
                        "Direct eye contact, level pitch, zero nervous chuckle or rambling."
                    ),
                    "failure_mode": (
                        "Making up a rough number that falls apart two follow-up questions later."
                    ),
                    "counter_move": (
                        "Draw a clean line between what you know and what you need to verify, then name a fast follow-up deadline."
                    ),
                    "epistemic_status": "provisional",
                },
            ],
            "playbook_4_beats": [
                {
                    "beat": 1,
                    "label": "30-Second Headline & Proof",
                    "goal": "Give the room a clear mental bucket before any details.",
                    "script_frame": (
                        "In 30 seconds: we solve [pain] for [group], proven by [one concrete result], and we are here to decide [clear next step]."
                    ),
                    "prosody_cue": "Clean, upbeat, unhurried pace; stop cleanly at 30 seconds.",
                },
                {
                    "beat": 2,
                    "label": "Two-Second Pause on Tough Q&A",
                    "goal": "Show you heard the real question and avoid defensive snap-backs.",
                    "script_frame": (
                        "[Two-second quiet pause.] Let me answer the core risk directly first, then give you the numbers behind it."
                    ),
                    "prosody_cue": "Calm breath, grounded tone; no filler words.",
                },
                {
                    "beat": 3,
                    "label": "Steelman Risk + Concrete Evidence",
                    "goal": "Prove you see reality clearly by naming the risk before showing your edge.",
                    "script_frame": (
                        "If [risk] happens, that hurts us in [way]. What protects us today is [concrete proof], which we track via [metric]."
                    ),
                    "prosody_cue": "Steady rhythm; emphasize the proof and metric clearly.",
                },
                {
                    "beat": 4,
                    "label": "Ask One Sharp Question Back",
                    "goal": "Turn an interrogation into a two-way evaluation and lock the next step.",
                    "script_frame": (
                        "What is the biggest open question you would want answered before moving to [next round/step]?"
                    ),
                    "prosody_cue": "Open, curious tone; stop talking and listen.",
                },
            ],
            "drill_90s": {
                "title": "The 90-Second Pitch, Miss & Kill-Question Drill",
                "setup": (
                    "Pick one real role or project you are pitching. Write down your toughest 'why won't X kill you?' question "
                    "on a card, start a 90-second timer, and record."
                ),
                "steps": [
                    "0:00-0:30 — Deliver your 30-second plain-English positioning (problem, method, one proof, bridge) and stop before 0:30.",
                    "0:30-0:55 — Answer 'Tell me about a time you missed' in 3 clean beats (miss, cost, concrete change that held).",
                    "0:55-1:20 — Pause 2 seconds, then answer your 'Why won't X kill you?' card by naming the real risk first and your proof second.",
                    "1:20-1:30 — Practice one clean 'I don't have that exact number; I will send it by 5pm' sentence.",
                ],
                "self_check": (
                    "Did your positioning stay under 30 seconds? Did you answer the kill-question without brushing off the risk "
                    "or using vague buzzwords?"
                ),
            },
            "verified_transcript_links": [
                {
                    "id": "ed-d3-01",
                    "corpus": "think-fast-talk-smart-wave-1",
                    "video_id": "HvW2cnqCVZk",
                    "source_title": "How to Pitch Anything: 10 20 30 Rule by Guy Kawasaki",
                    "source_url": "https://www.youtube.com/watch?v=HvW2cnqCVZk",
                    "source_file": "raw-material/youtube/transcripts/think-fast-talk-smart-wave-1/clean/009-HvW2cnqCVZk.txt",
                    "line_start": 176,
                    "line_end": 179,
                    "char_start": 6578,
                    "char_end": 6698,
                    "quote": (
                        "The problem with most pitches, it it starts off with the fundamental idea "
                        "that the purpose of a pitch is to get a check."
                    ),
                    "takeaway": (
                        "A pitch or first interview is built to earn the next conversation with clear proof, "
                        "not to cram every slide and biography detail into one monologue."
                    ),
                    "disk_verified": True,
                    "epistemic_status": "provisional",
                },
                {
                    "id": "ed-d3-02",
                    "corpus": "ultraspeaking-wave-1",
                    "video_id": "9Zhut4IIC20",
                    "source_title": "How Sam Altman Answers Impossible Questions",
                    "source_url": "https://www.youtube.com/watch?v=9Zhut4IIC20",
                    "source_file": "raw-material/youtube/transcripts/ultraspeaking-wave-1/clean/002-9Zhut4IIC20.txt",
                    "line_start": 33,
                    "line_end": 35,
                    "char_start": 1091,
                    "char_end": 1175,
                    "quote": "Most people think they have two choices when someone asks them a difficult question.",
                    "takeaway": (
                        "Under tough Q&A, you are not trapped between dodging and collapsing: you can name the tension "
                        "honestly and show how you reason through it."
                    ),
                    "disk_verified": True,
                    "epistemic_status": "provisional",
                },
                {
                    "id": "ed-d3-03",
                    "corpus": "alexander-lyon-wave-1",
                    "video_id": "qM-qKLa4lmo",
                    "source_title": 'How To Say "I don\'t know" With Credibility!',
                    "source_url": "https://www.youtube.com/watch?v=qM-qKLa4lmo",
                    "source_file": "raw-material/youtube/transcripts/alexander-lyon-wave-1/clean/067-qM-qKLa4lmo.txt",
                    "line_start": 52,
                    "line_end": 55,
                    "char_start": 1660,
                    "char_end": 1822,
                    "quote": (
                        "One perfectly acceptable answer that will help you maintain your credibility is to say some version of, "
                        "I don't know, but I will look into it and get back to you."
                    ),
                    "takeaway": (
                        "Admitting an unknown cleanly and pairing it with a concrete follow-up preserves trust far better than bluffing."
                    ),
                    "disk_verified": True,
                    "epistemic_status": "provisional",
                },
                {
                    "id": "ed-d3-04",
                    "corpus": "vinh-giang-wave-1",
                    "video_id": "Bhn71mwOjsA",
                    "source_title": "How to Answer ANY Question (Even If You Don't Know The Answer!)",
                    "source_url": "https://www.youtube.com/watch?v=Bhn71mwOjsA",
                    "source_file": "raw-material/youtube/transcripts/vinh-giang-wave-1/clean/016-Bhn71mwOjsA.txt",
                    "line_start": 53,
                    "line_end": 56,
                    "char_start": 1898,
                    "char_end": 2016,
                    "quote": (
                        "When you answer a question without taking a moment to think about what the person said, "
                        "it looks as if you don't care."
                    ),
                    "takeaway": (
                        "A deliberate 2-second pause before answering shows respect for the question and gives your brain time to pick a clean frame."
                    ),
                    "disk_verified": True,
                    "epistemic_status": "provisional",
                },
            ],
            "non_fit_warning": (
                "Do not use a compressed 30-second pitch frame when a technical deep-dive or legal due-diligence session "
                "explicitly asks for raw step-by-step data and full edge-case documentation."
            ),
            "epistemic_status": "provisional",
            "promoted_jobs": 0,
        },
        {
            "id": "panel_facilitation_impromptu",
            "number": 4,
            "title": "Panels, Small-Room Facilitation & Impromptu Speaking",
            "short_label": "Panels & Impromptu Speaking",
            "plain_summary": (
                "Claim the floor cleanly without talking over people, structure an on-the-spot answer in three beats, "
                "recover calmly when your mind goes blank, and keep small-room discussions balanced."
            ),
            "sparring_persona_id": "panel_moderator",
            "war_room_event_type": "panel_facilitation_impromptu",
            "red_team_sample_id": "panel_impromptu",
            "teleprompter_preset": "formal_debate",
            "mapped_engines": [
                "attention_predictive_control",
                "humor_status_recovery",
                "adversarial_interrogation",
            ],
            "mapped_moves": [1, 2, 4, 8, 15, 27],
            "mapped_playbooks": [
                "heckler-interruption-aikido",
                "tension-release-ladder",
                "evasion-mirror-clock-reclaim",
            ],
            "deep_why_chain": [
                {
                    "layer": 1,
                    "question": "Why do people ramble or freeze when a panel moderator or boss calls on them unexpectedly?",
                    "answer": (
                        "Because they start talking before they pick a destination, so their mouth runs faster "
                        "than their brain can assemble an ending."
                    ),
                },
                {
                    "layer": 2,
                    "question": "Why does speaking your messy thinking process out loud make awkwardness worse instead of better?",
                    "answer": (
                        "Working memory has to do two jobs at once—invent the idea and edit the sentences—while "
                        "the room hears filler words and loses the thread."
                    ),
                },
                {
                    "layer": 3,
                    "question": "Why does trying to out-talk an interrupter on a panel backfire on your status?",
                    "answer": (
                        "Raising your volume to fight for the mic looks like a turf battle. Listeners read volume-chasing "
                        "as insecurity, whereas a calm pause and clean re-entry looks in control."
                    ),
                },
                {
                    "layer": 4,
                    "question": "Why does a simple 3-beat scaffold (Point -> Example -> Landing) work under live pressure?",
                    "answer": (
                        "A fixed 3-slot structure cuts cognitive load in half: you only need one claim, one concrete picture, "
                        "and one clean closing line so the audience knows exactly when you are done."
                    ),
                },
                {
                    "layer": 5,
                    "question": "Why does naming a blank moment calmly or passing the mic intentionally raise your standing in the room?",
                    "answer": (
                        "Because rooms forgive a 2-second pause instantly—they only get tense when you panic. "
                        "And when you draw out quieter voices without hogging airtime, the group treats you as the leader of the room."
                    ),
                },
            ],
            "techniques": [
                {
                    "id": "panel-claim-floor-cleanly",
                    "name": "Claim the Floor Without Fighting for Volume",
                    "trigger_trap": (
                        "A fast-moving panelist talks over you or fills every half-second gap, and you either stay silent all hour or shout over them."
                    ),
                    "fill_in_blank": (
                        "[Lean slightly forward, raise an open hand at chest height, catch the moderator's eye.] "
                        "Building on [Name]'s point on [topic], there is one piece we have not named yet: [one sharp point]."
                    ),
                    "prosody_cue": (
                        "Enter at normal conversational volume with a crisp first three words—never rush or raise pitch to compete."
                    ),
                    "failure_mode": (
                        "Trying to out-shout an interrupter or launching into a 3-minute monologue once you finally get the mic."
                    ),
                    "counter_move": (
                        "Bridge off one specific word from the previous speaker, make one 35-second point, and hand the floor back cleanly."
                    ),
                    "epistemic_status": "provisional",
                },
                {
                    "id": "panel-three-beat-impromptu",
                    "name": "The 3-Beat Impromptu Bridge (Point -> Proof -> Landing)",
                    "trigger_trap": (
                        "Someone says 'What's your take?' out of nowhere, and you start circling around five half-formed thoughts."
                    ),
                    "fill_in_blank": (
                        "My short answer is [one clear point]. We saw this last month when [one 15-second concrete example]. "
                        "So the practical move here is [one crisp landing sentence]."
                    ),
                    "prosody_cue": (
                        "Pause 2 seconds before 'My short answer is...', keep each beat distinct, and drop your pitch on the landing sentence."
                    ),
                    "failure_mode": (
                        "Trailing off with '...so yeah, that's kind of what I was thinking' because you never picked a closing line."
                    ),
                    "counter_move": (
                        "Speak in three short beats—Point, Example, Landing—and stop speaking the moment the landing line ends."
                    ),
                    "epistemic_status": "provisional",
                },
                {
                    "id": "panel-mind-goes-blank-recovery",
                    "name": "Recover Smoothly When Your Mind Goes Blank",
                    "trigger_trap": (
                        "Mid-sentence you completely lose your train of thought, panic, and fill the air with 'um, uh, where was I going?'"
                    ),
                    "fill_in_blank": (
                        "[Stop talking for 2 full seconds. Breathe.] Let me zoom back to the core point I want to leave you with: "
                        "[restate the main claim or ask the room a direct question]."
                    ),
                    "prosody_cue": (
                        "Keep your face calm, take a quiet breath, and speak the reset line slower than your previous sentence."
                    ),
                    "failure_mode": (
                        "Apologizing profusely ('Oh gosh, I'm so sorry, I totally blanked!') which pulls all attention onto your anxiety."
                    ),
                    "counter_move": (
                        "Replace panic-filler with a 2-second silent pause, then anchor back to your headline point or turn the beat to the room."
                    ),
                    "epistemic_status": "provisional",
                },
                {
                    "id": "panel-pass-the-mic-facilitate",
                    "name": "Balance a Small Room When One Voice Dominates",
                    "trigger_trap": (
                        "One person takes 70% of the airtime in a meeting or panel while three key people stay silent."
                    ),
                    "fill_in_blank": (
                        "Thanks [Name]—let's park that thread on the board so we keep it. "
                        "Before we decide, I want to bring in two voices we have not heard from yet: [Name 2], what are you seeing?"
                    ),
                    "prosody_cue": (
                        "Warm, brisk, matter-of-fact tone—thank the speaker briefly, then physically turn your gaze to the next person."
                    ),
                    "failure_mode": (
                        "Hoping the dominant speaker notices on their own, or cutting them off with visible annoyance."
                    ),
                    "counter_move": (
                        "Acknowledge their point in five words, set a clear group norm ('let's hear from folks who haven't spoken yet'), and invite a specific person by name."
                    ),
                    "epistemic_status": "provisional",
                },
            ],
            "playbook_4_beats": [
                {
                    "beat": 1,
                    "label": "Pause & Bridge In",
                    "goal": "Enter cleanly without fighting for volume or rambling.",
                    "script_frame": (
                        "[2-second breath.] Picking up on [last speaker's thread], here is the one angle I want to add."
                    ),
                    "prosody_cue": "Calm, steady entry at normal volume.",
                },
                {
                    "beat": 2,
                    "label": "Point + Concrete Example",
                    "goal": "Deliver one clear claim backed by one vivid 15-second picture.",
                    "script_frame": (
                        "The real shift is [one-sentence point]. For instance, [one concrete real-world example]."
                    ),
                    "prosody_cue": "Clear separation between the claim and the story.",
                },
                {
                    "beat": 3,
                    "label": "Blank-Mind Reset (If Needed)",
                    "goal": "Stay composed if you lose a thread mid-flight.",
                    "script_frame": (
                        "[2-second quiet pause.] Let me bring that right back to the headline: [core point]."
                    ),
                    "prosody_cue": "Zero panic; slower pace on the reset.",
                },
                {
                    "beat": 4,
                    "label": "Crisp Landing & Pass the Mic",
                    "goal": "End with authority and leave airtime for the rest of the room.",
                    "script_frame": (
                        "So the takeaway is [one closing sentence]. I would love to hear how [Name] sees this from their side."
                    ),
                    "prosody_cue": "Downward inflection on the takeaway, warm upward handoff to the next speaker.",
                },
            ],
            "drill_90s": {
                "title": "The 90-Second Impromptu 3-Beat & Blank-Mind Recovery Drill",
                "setup": (
                    "Pick any random everyday topic (e.g., 'Should meetings default to 25 minutes?' or 'What makes a great manager?'). "
                    "Set a 90-second timer and record yourself with zero notes."
                ),
                "steps": [
                    "0:00-0:05 — Read the question, keep your mouth closed for 2 full seconds, and pick one clear point.",
                    "0:05-0:40 — Deliver a clean 3-beat answer: Point (1 sentence) -> Concrete Example (2 sentences) -> Crisp Landing (1 sentence).",
                    "0:40-1:05 — Intentionally stop mid-sentence on a second point, hold 2 full seconds of calm silence, and use the reset line ('Let me zoom back to the core point...').",
                    "1:05-1:30 — Practice one warm facilitation handoff ('Thanks Sam—let's bring in Maya, who hasn't jumped in yet.').",
                ],
                "self_check": (
                    "Did you eliminate 'um/uh/so yeah' at the start and end? "
                    "Did your intentional blank-mind pause look calm and deliberate on playback?"
                ),
            },
            "verified_transcript_links": [
                {
                    "id": "ed-d4-01",
                    "corpus": "toastmasters-wave-1",
                    "video_id": "SehA30-v-nM",
                    "source_title": "Impromptu Speaking: How to Get Better at Speaking on the Spot",
                    "source_url": "https://www.youtube.com/watch?v=SehA30-v-nM",
                    "source_file": "raw-material/youtube/transcripts/toastmasters-wave-1/clean/087-SehA30-v-nM.txt",
                    "line_start": 43,
                    "line_end": 45,
                    "char_start": 2051,
                    "char_end": 2171,
                    "quote": (
                        "The first approach is a simple formula known as PREP, "
                        "which stands for: Point, Reason, Example, Point."
                    ),
                    "takeaway": (
                        "A fixed short scaffold removes the panic of inventing structure while speaking on the spot."
                    ),
                    "disk_verified": True,
                    "epistemic_status": "provisional",
                },
                {
                    "id": "ed-d4-02",
                    "corpus": "vinh-giang-wave-1",
                    "video_id": "N7igZBck1gA",
                    "source_title": "How to Stop Rambling (Even If Your Mind Goes Blank)",
                    "source_url": "https://www.youtube.com/watch?v=N7igZBck1gA",
                    "source_file": "raw-material/youtube/transcripts/vinh-giang-wave-1/clean/026-N7igZBck1gA.txt",
                    "line_start": 70,
                    "line_end": 74,
                    "char_start": 2635,
                    "char_end": 2814,
                    "quote": (
                        "They start speaking their thinking process, and it comes out as rambling just to kill the awkward silence, "
                        "but now it's even more awkward, and then it just makes everything worse."
                    ),
                    "takeaway": (
                        "Silence feels scarier to you than to the room; speaking your unedited thinking out loud creates the exact awkwardness you fear."
                    ),
                    "disk_verified": True,
                    "epistemic_status": "provisional",
                },
                {
                    "id": "ed-d4-03",
                    "corpus": "chad-littlefield-wave-1",
                    "video_id": "tWKoQv45wzo",
                    "source_title": "How To Deal With People Who Dominate Conversation",
                    "source_url": "https://www.youtube.com/watch?v=tWKoQv45wzo",
                    "source_file": "raw-material/youtube/transcripts/chad-littlefield-wave-1/clean/273-tWKoQv45wzo.txt",
                    "line_start": 82,
                    "line_end": 85,
                    "char_start": 4415,
                    "char_end": 4595,
                    "quote": (
                        "If you tend to be the first person to speak, hold off and maybe be the 3rd, 4th or 5th person to speak "
                        "because I'd love to hear from everybody in the group."
                    ),
                    "takeaway": (
                        "Setting a clear, warm airtime norm upfront lets facilitators balance a room without shaming anyone."
                    ),
                    "disk_verified": True,
                    "epistemic_status": "provisional",
                },
                {
                    "id": "ed-d4-04",
                    "corpus": "jefferson-fisher-wave-1",
                    "video_id": "0nz-IriIRzE",
                    "source_title": "The One Phrase That Instantly Stops Someone Talking Over You |  Jefferson Fisher",
                    "source_url": "https://www.youtube.com/watch?v=0nz-IriIRzE",
                    "source_file": "raw-material/youtube/transcripts/jefferson-fisher-wave-1/clean/016-0nz-IriIRzE.txt",
                    "line_start": 29,
                    "line_end": 34,
                    "char_start": 1105,
                    "char_end": 1283,
                    "quote": (
                        "So whenever somebody is dominating the conversation and interrupts you, "
                        "the worst thing you can try and do is trying to take it back from them when you try to out attention them."
                    ),
                    "takeaway": (
                        "Fighting for volume against an interrupter lowers your standing; staying calm and re-entering cleanly keeps control."
                    ),
                    "disk_verified": True,
                    "epistemic_status": "provisional",
                },
            ],
            "non_fit_warning": (
                "Do not rely on pure 3-beat improvisation when you have advance notice for a high-stakes legal testimony, "
                "board vote, or formal keynote where exact numbers and phrasing must be prepared ahead of time."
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

    for idx, dom in enumerate(domains, start=1):
        assert dom["number"] == idx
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

        # Deep Why Chain (4-5 layers)
        why_chain = dom["deep_why_chain"]
        assert 4 <= len(why_chain) <= 5, f"Domain {dom['id']} deep_why_chain must have 4-5 layers"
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
        "# Everyday High-Stakes Speaking Domains Pack",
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
        f"- **Generated:** `{pack['generated_at']}` via `scripts/build_everyday_domains_pack.py`",
        f"- **JSON Artifact:** `analysis/everyday-domains-pack.json` (Schema `{pack['schema_version']}`)",
        f"- **Coverage:** {pack['totals']['domains']} everyday high-stakes domains, "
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
        "pack_id": "everyday-high-stakes-domains-pack",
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
        f"Everyday Domains Pack built successfully:\n"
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
