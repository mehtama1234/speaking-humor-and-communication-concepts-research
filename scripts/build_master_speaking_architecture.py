#!/usr/bin/env python3
"""Build the Unified 5-Engine Master Speaking, Interrogation & Persuasion Architecture.

Synthesizes:
- 5 Master Psychological/Strategic Engines
- 20 Deep Repeatable Subthemes (4 per Engine)
- 60 Atomic Micro-Techniques (3 per Subtheme) with templates, prosody cues & failure modes
- 6-Arena Cross-Arena Transfer Matrix per Subtheme
  (Congressional Hearing, Courtroom Cross-Exam, Formal Debate,
   Motivational Keynote, Executive Q&A, Stand-up & Storytelling)
- 15 End-to-End Multi-Beat Strategic Playbooks (3 per Engine) with 90-second drills
- Live Verbatim Discourse Excerpts mined from 480 local transcripts
  via analysis/deep-discourse-excerpts.json

Outputs:
- analysis/master-speaking-architecture.json
- analysis/master-speaking-architecture.md

Epistemic status: provisional — first-principles structural synthesis + corpus
pattern mining; not proof of causal effectiveness until independent review,
learner pilot, and blinded listener gates close.
"""

from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DISCOURSE_PATH = ROOT / "analysis" / "deep-discourse-excerpts.json"
ADVERSARIAL_PATH = ROOT / "analysis" / "adversarial-turn-analysis.json"
OUT_JSON = ROOT / "analysis" / "master-speaking-architecture.json"
OUT_MD = ROOT / "analysis" / "master-speaking-architecture.md"

ARENAS: list[dict[str, str]] = [
    {"id": "congressional_hearing", "label": "Congressional Hearing"},
    {"id": "courtroom_cross_exam", "label": "Courtroom Cross-Exam"},
    {"id": "formal_debate", "label": "Formal Debate"},
    {"id": "motivational_keynote", "label": "Motivational Keynote"},
    {"id": "executive_qa", "label": "Executive Q&A"},
    {"id": "standup_storytelling", "label": "Stand-up & Storytelling"},
]

ENGINES: list[dict[str, Any]] = [
    {
        "id": "attention_predictive_control",
        "number": 1,
        "name": "Attention & Predictive Control",
        "subtitle": "Owning Working Memory & Prediction Error",
        "core_mechanism": (
            "Human attention is a prediction-error engine: listeners tune out predictable "
            "exposition and lock onto unresolved tension followed by low-friction resolution."
        ),
        "primary_question": "Why should the listener's brain spend scarce working memory on my next 15 seconds?",
        "failure_signature": "Throat-clearing, chronological data dumps, or giving the label before the room feels the stakes.",
    },
    {
        "id": "frame_reality_control",
        "number": 2,
        "name": "Frame & Reality Control",
        "subtitle": "Defining the Scoreboard Before Evidence Is Weighed",
        "core_mechanism": (
            "Whoever sets the decision criterion (the scoreboard) wins before individual facts "
            "are argued; fighting inside an opponent's frame validates their premise."
        ),
        "primary_question": "What exact criterion is the room actually using to judge this moment?",
        "failure_signature": "Answering defensive details inside a hostile premise or arguing technical metrics when the room cares about trust.",
    },
    {
        "id": "adversarial_interrogation",
        "number": 3,
        "name": "Adversarial Pressure & Interrogation Dynamics",
        "subtitle": "Closing Escape Valves & Breaking Traps Under Fire",
        "core_mechanism": (
            "Under pressure, speakers flee through escape valves (vagueness, pivoting, abstraction, "
            "false binaries). Command comes from closing valves cleanly on offense and refusing traps calmly on defense."
        ),
        "primary_question": "Where is the escape ramp—and am I closing it (questioner) or dismantling a false binary (responder)?",
        "failure_signature": "Asking 'why' on cross-exam (handing over an escape ramp) or getting baited into defensive rambling.",
    },
    {
        "id": "emotional_transport_elevation",
        "number": 4,
        "name": "Emotional Transport, Identity & Moral Elevation",
        "subtitle": "Moving Rooms From Data to Conviction & Action",
        "core_mechanism": (
            "Facts update spreadsheets; concrete lived scenes coupled with identity alignment "
            "('people like us do X') and clear agency change human behavior."
        ),
        "primary_question": "What concrete human scene makes the stakes felt, and who does the audience become when they act?",
        "failure_signature": "Abstract slogans, lecturing the room on what they're doing wrong, or grandstanding without earned specificity.",
    },
    {
        "id": "humor_status_recovery",
        "number": 5,
        "name": "Humor, Status Calibration & Room Recovery",
        "subtitle": "Dropping Threat Defenses & Turning Listeners Into Co-Authors",
        "core_mechanism": (
            "Humor operates via benign violation and status calibration: it lowers cortical threat "
            "defenses, signals unshakeable composure, and makes listeners co-authors of the insight."
        ),
        "primary_question": "How do I lower tension without lowering authority, or turn a disruption into room-wide alignment?",
        "failure_signature": "Forced jokes disconnected from the room's tension, punching down, or apologizing away your own status.",
    },
]


def _subtheme(
    sid: str,
    engine_id: str,
    name: str,
    mechanism: str,
    blueprint: str,
    techniques: list[tuple[str, str, str, str]],
    transfer: dict[str, str],
    counter_move: str,
    linked_moves: list[int],
    linked_rhetoric: list[str],
    linked_arenas: list[str],
    discourse_pattern_id: str,
) -> dict[str, Any]:
    return {
        "id": sid,
        "engine_id": engine_id,
        "name": name,
        "cognitive_mechanism": mechanism,
        "linguistic_prosody_blueprint": blueprint,
        "micro_techniques": [
            {
                "name": t[0],
                "template": t[1],
                "delivery_cue": t[2],
                "failure_mode": t[3],
            }
            for t in techniques
        ],
        "cross_arena_transfer": transfer,
        "counter_move": counter_move,
        "linked_moves": linked_moves,
        "linked_rhetoric_ids": linked_rhetoric,
        "linked_arena_ids": linked_arenas,
        "discourse_pattern_id": discourse_pattern_id,
    }


SUBTHEMES: list[dict[str, Any]] = [
    # ENGINE 1: ATTENTION & PREDICTIVE CONTROL
    _subtheme(
        "open-loop-architecture",
        "attention_predictive_control",
        "Open-Loop Architecture",
        "Zeigarnik tension: an unanswered concrete anomaly holds working memory open far longer than a declared thesis.",
        "Drop an unexpected fact or 1-sentence scene first; withhold the label for 15-25 seconds; resolve cleanly.",
        [
            (
                "Anomaly-First Opening",
                "Most people assume [X]. In our data, the exact opposite happened: [Y].",
                "Steady pace through [X], 0.6s beat before [Y], crisp downward inflection.",
                "Over-hyping a trivial surprise ('you won't believe this') destroys trust.",
            ),
            (
                "Delayed Label Reveal",
                "Describe 2 concrete symptoms -> pause -> 'What you just heard is [Named Concept].'",
                "Slow down 15% on the name reveal so listeners encode the label.",
                "Holding the loop open too long (>45s) causes executive listeners to lose patience.",
            ),
            (
                "Stakes-Before-Context",
                "Before I show the architecture, here is the one failure mode that costs us [specific stake].",
                "Direct eye contact, flat declarative tone, zero throat-clearing.",
                "Skipping context entirely when the audience lacks basic vocabulary.",
            ),
        ],
        {
            "congressional_hearing": "Open a 5-minute questioning block by holding up a single dated exhibit before naming the policy violation.",
            "courtroom_cross_exam": "Start cross-exam with the single most jarring admitted fact before walking through background.",
            "formal_debate": "Open your constructive with a concrete paradox the opponent's case cannot explain.",
            "motivational_keynote": "Begin mid-action at the exact moment of crisis, withholding the outcome until minute two.",
            "executive_qa": "Lead with the single decision tension ('We can hit date X or scope Y, not both') before slides.",
            "standup_storytelling": "Plant an absurd premise in sentence one so the crowd leans forward waiting for the explanation.",
        },
        "If an opponent uses a dramatic open loop to smuggle in a premise, interrupt the suspense by naming the baseline denominator immediately.",
        [4, 26],
        ["pre-suasion-orientation"],
        ["speech-scene-tension-elevation"],
        "open_loop_curiosity_hook",
    ),
    _subtheme(
        "contrastive-framing",
        "attention_predictive_control",
        "Contrastive Framing (What Is vs. What Could Be)",
        "Human perception is differential, not absolute; placing two realities side by side forces instant evaluation.",
        "Parallel syntax: 'Not [A], but [B]' or alternating 'Today we live with [X]... Imagine instead [Y].'",
        [
            (
                "Sharp Antithesis Pair",
                "The bottleneck isn't [surface symptom]; it is [root constraint].",
                "Slightly faster on [surface symptom], 0.5s pause, slower and lower on [root constraint].",
                "Using false binaries when both factors actually matter.",
            ),
            (
                "Status-Quo vs. Possible-World Oscillation",
                "Right now, [concrete friction]. With [change], [concrete relief].",
                "Visual left-hand / right-hand spatial anchoring when speaking live.",
                "Exaggerating the status quo into a caricature skeptical listeners reject.",
            ),
            (
                "Before/After Metric Contrast",
                "We went from [painful concrete number] to [new concrete number] in [timeframe].",
                "Pause 0.4s right before the second number so the delta lands.",
                "Omitting the baseline denominator so the jump sounds manufactured.",
            ),
        ],
        {
            "congressional_hearing": "Contrast what the company promised publicly in March with what internal memos said in April.",
            "courtroom_cross_exam": "Juxtapose the witness's deposition transcript word-for-word against their courtroom testimony.",
            "formal_debate": "Put both worlds side by side on a single shared metric: 'Under their world X; under ours Y.'",
            "motivational_keynote": "Alternate between the quiet pain of settling and the concrete freedom of stepping up.",
            "executive_qa": "Contrast Option A's reversible cost against Option B's irreversible risk.",
            "standup_storytelling": "Contrast what polite society pretends to think with the blunt internal monologue.",
        },
        "Test whether the contrast is a false dichotomy: 'That assumes we only have A or B; option C combines the upside of both.'",
        [6, 13, 19],
        ["antithesis-sharp-contrast", "contrast-first-recommendation"],
        ["debate-sharp-antithesis-close"],
        "antithesis_frame_flip",
    ),
    _subtheme(
        "cognitive-compression",
        "attention_predictive_control",
        "Cognitive Compression & Sticky Maxims",
        "Working memory holds ~3-4 chunks; compressing a complex mechanism into one sticky maxim makes it repeatable after the room empties.",
        "Explain the mechanism cleanly -> pause -> distill into <= 8 words using concrete nouns and active verbs.",
        [
            (
                "The 8-Word Blade",
                "Build 20+ words of setup -> full pause -> deliver <= 8-word takeaway.",
                "Drop pitch at the end of the blade; hold 1.0s silence.",
                "Delivering slogans without the underlying proof makes you sound hollow.",
            ),
            (
                "Mental-Model Metaphor Anchor",
                "Think of [complex system] like [everyday physical object]: when [X] happens, [Y] breaks.",
                "Use crisp physical verbs (clog, snap, leak, balance) instead of abstract jargon.",
                "Over-extending a metaphor until experts attack the inaccurate edge cases.",
            ),
            (
                "Headline-First Zoom",
                "One-line headline -> 3-point map -> zoom into point 1 only.",
                "Number your signposts audibly ('First...', 'Second...') with crisp transitions.",
                "Cramming all 3 points into one breathless run-on sentence.",
            ),
        ],
        {
            "congressional_hearing": "Distill a 200-page audit into one unforgettable 7-word headline for the record and press.",
            "courtroom_cross_exam": "Give the jury a 5-word case theme ('If it doesn't fit...' / 'Profit over safety') that organizes every exhibit.",
            "formal_debate": "Collapse your 4-minute case into one voting issue the judge can write on the ballot.",
            "motivational_keynote": "Land a repeatable maxim listeners text to a friend after leaving the hall.",
            "executive_qa": "Answer a messy question in one sentence first, then offer: 'Happy to unpack the two drivers.'",
            "standup_storytelling": "Trim every wasted syllable from the punchline so the laugh detonates on the final word.",
        },
        "When an opponent uses a slick slogan to hide complexity, unpack it: 'That phrase is catchy, but let's check the actual denominator underneath.'",
        [1, 6, 14, 23],
        ["metaphor-mental-model-anchor", "glittering-generality-test"],
        ["debate-metaphor-replacement"],
        "cognitive_compression_maxim",
    ),
    _subtheme(
        "cadence-acoustic-sculpting",
        "attention_predictive_control",
        "Cadence, Pause & Acoustic Sculpting",
        "Monotone steady-state audio triggers auditory habituation; pace contrast and post-claim silence force cognitive processing.",
        "Move briskly (~175 WPM) through shared context; slow (~125 WPM) into the key turn; hold 0.8-1.5s silence after.",
        [
            (
                "Post-Blade Silence",
                "Deliver the decisive fact or punchline -> close your mouth completely for 1.2 seconds.",
                "Maintain relaxed eye contact during the silence; never fill with 'um' or 'so yeah.'",
                "Pausing dramatically after weak filler lines feels theatrical and awkward.",
            ),
            (
                "Volume Drop Pull-In",
                "Build energy through a 3-part sequence -> drop volume 30% on the most important sentence.",
                "Lean slightly forward; articulate consonants crisply at low volume.",
                "Dropping volume in a noisy room without a mic so the back row cannot hear.",
            ),
            (
                "Rhythmic Tricolon Cadence",
                "Stack three parallel clauses: [Short A], [Short B], and [Weightier C].",
                "Slight upward inflection on A and B; decisive downward period on C.",
                "Using lists of 4-5 items that blur rhythm and lose punch.",
            ),
        ],
        {
            "congressional_hearing": "After a witness makes an evasive or damning admission, hold 2 full seconds of silence on camera.",
            "courtroom_cross_exam": "Drop your voice after locking a contradiction so every juror leans in.",
            "formal_debate": "Slow down sharply on your final voting criterion while opponents rush at 210 WPM.",
            "motivational_keynote": "Contrast high-energy rhythmic escalation with a near-whispered final imperative.",
            "executive_qa": "Pause 1.5 seconds *before* answering a hostile question to project calm command.",
            "standup_storytelling": "Ride the laugh wave—wait until the laugh crests and begins to fall before speaking the tag.",
        },
        "Do not rush to fill an opponent's strategic silence; hold calm posture and speak only when you have a crisp, deliberate sentence.",
        [2, 10, 20, 21],
        ["tricolon-rule-of-three"],
        ["court-silence-after-contradiction", "speech-anaphora-quiet-drop"],
        "anaphora_escalation",
    ),
    # ENGINE 2: FRAME & REALITY CONTROL
    _subtheme(
        "presupposition-engineering",
        "frame_reality_control",
        "Presupposition Engineering",
        "The brain evaluates explicit claims critically but absorbs embedded background assumptions passively unless challenged.",
        "Anchor uncontested facts inside the clause structure so the conversation starts downstream of your premise.",
        [
            (
                "Timeline Anchor",
                "Once [verified event A] occurred on [date], what steps did you take to prevent [B]?",
                "Calm, matter-of-fact tone—state the timeline as settled history, not an accusation.",
                "Embedding a disputed or false fact invites an instant credibility-destroying correction.",
            ),
            (
                "Choice-Within-Frame",
                "Should we solve [shared goal] via [Option A] or [Option B]?",
                "Open palms, collaborative inflection—presupposes action on the shared goal.",
                "Using manipulative false choices with peers who recognize the tactic immediately.",
            ),
            (
                "Standard-Lock Question",
                "You agree that [universal safety/fairness principle] matters here, right?",
                "Warm, reasonable tone before introducing the contradicting fact.",
                "Making the standard so broad it becomes meaningless.",
            ),
        ],
        {
            "congressional_hearing": "Lock the witness's own public policy statement before asking why an exception was granted.",
            "courtroom_cross_exam": "Embed undisputed exhibit dates into every leading question so the jury absorbs the sequence.",
            "formal_debate": "Frame the opening question around the shared value both sides must defend.",
            "motivational_keynote": "Presuppose the audience's capability: 'The question isn't whether you can lead—it's where you start.'",
            "executive_qa": "Ask 'Which risk are we more willing to own—schedule slip or scope cut?' instead of 'Are we worried?'",
            "standup_storytelling": "Embed an absurd premise as normal background reality to heighten comic contrast.",
        },
        "Always audit the hidden premise before answering: 'Before I answer that, let's check the assumption built into the question—[X] did not happen.'",
        [5, 13, 19],
        ["hostile-premise-refusal", "enthymeme-shared-premise"],
        ["congress-two-track-separation", "court-one-fact-ladder"],
        "adversarial_trap_question",
    ),
    _subtheme(
        "scoreboard-hijacking",
        "frame_reality_control",
        "Scoreboard Hijacking (Reframing the Criterion)",
        "Debates are rarely won on raw data; they are won by shifting which metric the room treats as decisive.",
        "Acknowledge their metric briefly -> expose what it misses -> elevate to the higher-order criterion.",
        [
            (
                "Cost-of-Inaction Flip",
                "We've priced the cost of acting; we haven't priced the compounding cost of waiting six months.",
                "Steady, analytical voice—present the second metric as basic math, not drama.",
                "Ignoring real upfront costs completely makes you sound financially naive.",
            ),
            (
                "Denominator Exposure",
                "Ten incidents sounds alarming until you check the denominator—and tiny until you check who was harmed.",
                "State both numerator and denominator cleanly so you own the math.",
                "Cherry-picking denominators selectively triggers immediate pushback.",
            ),
            (
                "Axis Shift",
                "This isn't a question of [narrow technicality]; it's a question of [trust / reliability / precedent].",
                "Pause 0.5s before naming the new axis.",
                "Shifting away from a concrete technical failure without first owning the fix.",
            ),
        ],
        {
            "congressional_hearing": "Shift from 'Did we follow the minimum legal rule?' to 'Did we protect citizens who relied on us?'",
            "courtroom_cross_exam": "Reframe a minor memory slip into a pattern of selective convenience, or vice versa on redirect.",
            "formal_debate": "Establish a clear weighing mechanism: magnitude × probability × reversibility.",
            "motivational_keynote": "Shift the room's scoreboard from 'avoiding failure' to 'regret of never trying.'",
            "executive_qa": "Reframe an engineering delay from 'missed date' to 'prevented a P0 outage at launch.'",
            "standup_storytelling": "Flip an embarrassing personal failure into proof of absurd resilience.",
        },
        "Hold the original scoreboard gently: 'That's a useful lens for next quarter; right now we still have to answer [original metric].'",
        [7, 13, 24],
        ["value-frame-elevation", "card-stacking-missing-denominator"],
        ["debate-metaphor-replacement"],
        "antithesis_frame_flip",
    ),
    _subtheme(
        "steelman-then-break",
        "frame_reality_control",
        "Steelman-Then-Break (Inoculation)",
        "Stating an opponent's best case better than they can disarms confirmation bias and gives you massive fairness credibility before you pivot.",
        "Name their strongest argument without sarcasm -> validate what is true in it -> isolate the one hidden assumption that fails.",
        [
            (
                "Fair-Point Concession Pivot",
                "The strongest case for [their view] is [best version]. Where that breaks down is [single hidden constraint].",
                "Respectful, unhurried tone on the steelman; crisp precision on the breakpoint.",
                "Conceding so much that you accidentally persuade the room of their side.",
            ),
            (
                "Preemptive Inoculation",
                "If you're skeptical right now, you're probably asking [hardest objection]. Here is the honest answer.",
                "Direct eye contact toward the most skeptical stakeholder in the room.",
                "Raising a weak strawman objection while dodging the real elephant.",
            ),
            (
                "Boundary-Conditions Split",
                "[Their approach] works brilliantly when [Condition A]. We are in [Condition B], where it fails.",
                "Calm analytical tone—turns an ego fight into a context diagnosis.",
                "Failing to prove we are actually in Condition B.",
            ),
        ],
        {
            "congressional_hearing": "Acknowledge the legitimate operational trade-off a witness faced before pinning the specific oversight failure.",
            "courtroom_cross_exam": "Concede a harmless background point early so your challenge on the decisive exhibit looks surgical.",
            "formal_debate": "Even if you grant the opponent's best premise, show why your weighing still wins the round.",
            "motivational_keynote": "Validate why people feel exhausted or cynical before calling them to a higher standard.",
            "executive_qa": "Voice the CFO's exact budget objection out loud before showing the payback sensitivity.",
            "standup_storytelling": "Validate the audience's likely reaction ('I know what you're thinking...') before flipping it.",
        },
        "If an opponent concedes a minor point to pivot away from a major one, thank them and snap back: 'Glad we agree on X—which is exactly why Y still stands.'",
        [5, 13, 19, 25],
        ["strategic-concession-pivot", "tactical-empathy-labeling"],
        ["debate-steelman-premise-flip"],
        "steelman_concession_pivot",
    ),
    _subtheme(
        "category-migration",
        "frame_reality_control",
        "Category Migration (Cooling or Elevating Stakes)",
        "Every issue sits in a mental category (technical, financial, legal, moral, identity); moving it across categories changes the emotional rules of the room.",
        "Elevate to moral/human stakes to mobilize action; migrate down to operational/process stakes to cool down a hostile fight.",
        [
            (
                "Operational Cool-Down",
                "Let's pull this out of blame and treat it as a systems bug: which step in the handoff broke?",
                "Lower vocal pitch, slower cadence, neutral posture.",
                "Using 'systems language' to dodge genuine personal accountability.",
            ),
            (
                "Human-Stakes Elevation",
                "Behind that 2% error rate is a real family waiting on a decision they can't appeal.",
                "Pause 0.6s before 'a real family'; drop jargon completely.",
                "Manipulating emotion when a straightforward technical fix is all that's needed.",
            ),
            (
                "Precedent Scaling",
                "We aren't just deciding today's exception; we are setting the rule every team will cite tomorrow.",
                "Firm, measured cadence—broadens the time horizon.",
                "Slippery-slope exaggeration with no realistic causal chain.",
            ),
        ],
        {
            "congressional_hearing": "Translate an abstract compliance metric into one named constituent's lived harm.",
            "courtroom_cross_exam": "Move a 'paperwork oversight' into 'systemic disregard for safety'—or cool an emotional charge back to strict statutory elements.",
            "formal_debate": "Escalate a policy trade-off into a constitutional or rights-based principle.",
            "motivational_keynote": "Elevate a daily job ('laying bricks') into a shared mission ('building a cathedral').",
            "executive_qa": "Cool a heated cross-team turf war by migrating it into a shared customer-latency metric.",
            "standup_storytelling": "Escalate a tiny mundane annoyance (airport boarding) into mock-epic moral tragedy.",
        },
        "Name the category jump explicitly: 'We can discuss the broader principle next—first let's verify the specific facts of this incident.'",
        [7, 21, 24],
        ["value-frame-elevation", "fear-urgency-deescalation"],
        ["court-scotus-hypothetical-pivot"],
        "audience_mirror_elevation",
    ),
    # ENGINE 3: ADVERSARIAL PRESSURE & INTERROGATION DYNAMICS
    _subtheme(
        "funnel-box-in-sequence",
        "adversarial_interrogation",
        "The Funnel / Box-In Sequence",
        "Asking the big accusation upfront invites an instant denial; locking 3 small undisputed micro-facts closes every escape valve before the collision.",
        "One fact per question -> all leading, verifiable -> lock their own rule -> present contradicting artifact -> stop.",
        [
            (
                "One-Fact-Per-Question Bricklaying",
                "You signed the memo on March 4, correct? And page 2 lists the defect rate at 14%, correct?",
                "Calm, rhythmic, unhurried—never rush ahead before they answer each brick.",
                "Compounding two facts in one question lets the witness deny the whole thing.",
            ),
            (
                "Own-Words Collision",
                "In Exhibit B you wrote '[exact quote].' Today you testified '[contradiction].' Both can't be true.",
                "Read their exact words flatly; drop tone on the final line; hold 2 seconds of silence.",
                "Paraphrasing loosely gives them an instant 'that's not what I said' escape hatch.",
            ),
            (
                "Never Ask 'Why'",
                "Stop one question short of the conclusion—save the 'therefore' for closing argument or summary.",
                "Physical stillness after the final 'yes' or silence.",
                "Asking 'So why did you lie?' hands the witness a 3-minute speech to rationalize.",
            ),
        ],
        {
            "congressional_hearing": "Build a 4-question record lock from public filings, internal emails, and dates before the decisive yes/no.",
            "courtroom_cross_exam": "Classic Irving Younger / trial cross-exam: leading questions only, one fact per question, stop at the collision.",
            "formal_debate": "Cross-examination block: extract two small concessions you will weaponize in your next rebuttal speech.",
            "motivational_keynote": "Use a gentle Socratic funnel ('Have you ever...?') so the audience boxes themselves into self-recognition.",
            "executive_qa": "Walk a skeptical leader through 3 agreed constraints before presenting the inevitable resource trade-off.",
            "standup_storytelling": "Lead the audience through 3 undeniable everyday truths before landing an absurd conclusion.",
        },
        "Spot the funnel early: refuse to let isolated micro-facts strip context—'Yes, I signed it on March 4, and paragraph 3 explicitly ordered the fix.'",
        [3, 12, 13],
        ["hostile-premise-refusal"],
        ["congress-escalating-record-lock", "court-one-fact-ladder"],
        "adversarial_trap_question",
    ),
    _subtheme(
        "precision-interruption-reclaim",
        "adversarial_interrogation",
        "Precision Interruption & Time Reclaim",
        "In timed or hostile exchanges, letting a speaker filibuster surrenders both the clock and the emotional frame; shouting looks petty, while calm surgical reclaim looks authoritative.",
        "Wait for a breath or clause boundary -> 3-word acknowledgment -> firm redirect to the exact narrow question.",
        [
            (
                "Polite Time Reclaim",
                "Thank you—reclaiming my time, my question is specifically about [Exhibit/Date]: yes or no?",
                "Level, unemotional volume; slight raised hand or upright posture; zero anger.",
                "Snapping sarcastically makes the audience sympathize with the witness.",
            ),
            (
                "Pivot-Boundary Marker",
                "That addresses [Topic B]; before we move on, I still need your answer on [Topic A].",
                "Crisp, slow articulation on [Topic A].",
                "Chasing their tangent into Topic B and forgetting your own question.",
            ),
            (
                "Holding the Floor Calmly",
                "Let me finish this one sentence, then I'll hand it right back to you.",
                "Keep steady eye contact and even pitch—do not speed up when talked over.",
                "Raising volume into a shouting match where both speakers lose authority.",
            ),
        ],
        {
            "congressional_hearing": "Reclaim your 5-minute clock cleanly when a witness launches into rehearsed talking points.",
            "courtroom_cross_exam": "Move to strike non-responsive commentary or gently ask the judge to instruct the witness to answer.",
            "formal_debate": "Reclaim the floor during heated crossfire without sounding rattled.",
            "motivational_keynote": "Handle a loud distraction or technical glitch with a 5-word calm reset and keep flowing.",
            "executive_qa": "Interrupt a derailing tangent in a board review: 'Great point for offline—let's lock the Q3 decision first.'",
            "standup_storytelling": "Shut down a loud talker with calm micro-timing so the rest of the room cheers.",
        },
        "When interrupted mid-answer, stay calm: 'I'll give you a direct answer in ten seconds—the short answer is no, because [one fact].'",
        [2, 12, 15, 27],
        ["fear-urgency-deescalation"],
        ["congress-calm-interruption-reclaim"],
        "boundary_and_premise_refusal",
    ),
    _subtheme(
        "evasion-mirror",
        "adversarial_interrogation",
        "The Evasion Mirror",
        "Calling someone 'evasive' sounds like an opinion; repeating the exact unanswered question word-for-word, slower and softer, lets the entire room *hear* the dodge themselves.",
        "Let them finish the dodge -> 1.0s silence -> repeat the exact question verbatim, 20% slower, zero sarcasm.",
        [
            (
                "Verbatim Slow Repeat",
                "I'll repeat the question so the record is clear: [exact 10-word question].",
                "Slower cadence, neutral face, zero eye-rolling.",
                "Changing the wording on repeat lets them pretend it's a brand-new question.",
            ),
            (
                "Record-Stamping the Non-Answer",
                "Let the record reflect that after three asks, you are declining to state whether [X] occurred.",
                "Quiet, factual delivery aimed at the room/transcript, not at provoking a fight.",
                "Overusing this on genuinely nuanced questions looks unfair.",
            ),
            (
                "The Gentle Follow-Up ('And?')",
                "You mentioned you reviewed it—did you approve it, or did you reject it?",
                "Short binary follow-up immediately after a vague verb ('reviewed', 'looked into').",
                "Accepting vague corporate verbs ('monitored', 'engaged with') as answers.",
            ),
        ],
        {
            "congressional_hearing": "Repeat a 9-word accountability question three times with calm precision until the non-answer becomes the clip.",
            "courtroom_cross_exam": "Ask the court reporter to read back the question verbatim after a witness dodges.",
            "formal_debate": "Point out cleanly in rebuttal: 'Notice they spent 90 seconds on X and never once answered Y.'",
            "motivational_keynote": "Mirror the excuses people tell themselves back to them gently so they smile and nod.",
            "executive_qa": "Spot vague status updates ('making progress') and ask: 'Will it ship Friday, yes or no?'",
            "standup_storytelling": "Repeat an absurd quote deadpan so the audience hears how ridiculous it sounds.",
        },
        "Never dodge twice in a row—if you cannot answer yes/no, explain *why* in one sentence and state the exact verified truth.",
        [2, 3, 12],
        ["glittering-generality-test"],
        ["congress-escalating-record-lock", "court-silence-after-contradiction"],
        "adversarial_trap_question",
    ),
    _subtheme(
        "defensive-trap-breaking",
        "adversarial_interrogation",
        "Defensive Trap-Breaking & Two-Track Separation",
        "Hostile questions often weld a false premise to a real question; answering 'yes' or 'no' directly validates the trap, while dodging looks guilty.",
        "Pause 1s -> explicitly separate the two tracks -> answer the real fact crisply -> correct the premise calmly.",
        [
            (
                "Two-Track Separation",
                "That question combines two separate things: [A] and [B]. On [A], the answer is [fact]. On [B], [correction].",
                "Calm, structured tone; use fingers lightly to mark Track 1 and Track 2.",
                "Turning Track 2 into a 3-minute filibuster that makes you look evasive.",
            ),
            (
                "False-Binary Dismantle",
                "Neither [A] nor [B] reflects the record. The actual sequence was [C].",
                "Flat, unhurried conviction; anchor immediately to a date or document.",
                "Refusing a fair binary when a simple 'yes' or 'no' was actually warranted.",
            ),
            (
                "Bounded Honesty ('What I Know vs. Don't')",
                "I don't have the exact number for [X] in front of me; what I can verify today is [Y], and I'll send [X] by 5pm.",
                "Steady eye contact—never sound sheepish when stating a real boundary.",
                "Guessing under pressure and getting caught in a factual contradiction.",
            ),
        ],
        {
            "congressional_hearing": "Defend against a compound loaded question by separating the verifiable fact from the senator's characterization.",
            "courtroom_cross_exam": "Answer the narrow fact accurately without adopting opposing counsel's loaded adjectives.",
            "formal_debate": "Dismantle a loaded crossfire question in 10 seconds before turning the premise back on them.",
            "motivational_keynote": "Reframe a cynical audience question into a constructive shared inquiry.",
            "executive_qa": "Handle a brutal board question ('Did engineering drop the ball?') with calm accountability + root cause.",
            "standup_storytelling": "Defuse a hostile heckle by separating the person's energy from the room's fun.",
        },
        "If a responder uses 'two-track separation' to dodge Track A, pin them back immediately: 'Thank you for Track B—now please answer Track A.'",
        [3, 5, 12, 15, 27],
        ["hostile-premise-refusal", "false-dilemma-disarm"],
        ["congress-two-track-separation", "court-scotus-hypothetical-pivot"],
        "boundary_and_premise_refusal",
    ),
    # ENGINE 4: EMOTIONAL TRANSPORT, IDENTITY & MORAL ELEVATION
    _subtheme(
        "micro-story-macro-truth",
        "emotional_transport_elevation",
        "Micro-Story to Macro-Truth Scaling",
        "The brain experiences 'identifiable victim/hero' empathy: one vivid person in one timestamped room activates mirror networks that statistics alone never reach.",
        "Drop into 1 time, 1 place, 1 sensory detail -> show the turning moment -> zoom out to the universal truth.",
        [
            (
                "In-Medias-Res Scene Drop",
                "Tuesday, 11:40 PM. The monitor is flashing red, and there are three people left in the room.",
                "Present tense, short sentences, slight drop in speed on sensory detail.",
                "Spending 90 seconds on backstory ('So back in 2019 when I first joined...') before anything happens.",
            ),
            (
                "Five-Second Moment of Change",
                "Zoom into the exact 5 seconds where a belief cracked or a decision turned.",
                "Hold 0.8s silence right before the realization line.",
                "Telling a long anecdote with no internal shift or clear point.",
            ),
            (
                "Zoom-Out Bridge",
                "Pause after the scene -> 'That wasn't just one night in Chicago. That's what happens every time we [principle].'",
                "Lift gaze from intimate focus to the whole room as you zoom out.",
                "Moralizing with a heavy-handed cliché instead of a sharp insight.",
            ),
        ],
        {
            "congressional_hearing": "Ground a national policy bill in one named citizen's 30-second experience before citing the macro numbers.",
            "courtroom_cross_exam": "Open or close a trial by walking the jury through the 60 seconds before the incident in present tense.",
            "formal_debate": "Anchor an abstract policy impact in one concrete human consequence so the judge feels the weight.",
            "motivational_keynote": "Build the emotional spine around 2-3 tight micro-stories rather than 40 minutes of advice.",
            "executive_qa": "Open a product review with one real customer support call transcript before showing the dashboard.",
            "standup_storytelling": "Paint a vivid, instantly recognizable 10-second scene so the crowd sees the movie in their head.",
        },
        "When an opponent uses a tear-jerker anecdote to override representative data, honor the story first, then check whether it is typical or an outlier.",
        [14, 18, 21],
        ["denominator-backed-social-proof"],
        ["speech-scene-tension-elevation"],
        "story_scene_transport",
    ),
    _subtheme(
        "vulnerability-to-authority",
        "emotional_transport_elevation",
        "Vulnerability-to-Authority Arc",
        "High-status speakers who admit a real, specific cost or mistake *before* challenging the room trigger trust instead of defensiveness.",
        "Name your own concrete miss -> state what it taught you without self-pity -> pivot cleanly into the standard you now hold.",
        [
            (
                "Scar-Not-Open-Wound Admission",
                "Three years ago I made the exact mistake I'm warning you about: [specific decision]. It cost us [concrete cost].",
                "Matter-of-fact, zero self-deprecation fishing; steady posture.",
                "Oversharing unprocessed anxiety makes the room feel they have to take care of *you*.",
            ),
            (
                "Earned Challenge Pivot",
                "I'm not asking you to do anything I haven't had to learn the hard way myself.",
                "Warm, grounded tone—removes 'holier-than-thou' friction.",
                "Using false humility ('I'm terrible at this, haha') that undercuts your credibility.",
            ),
            (
                "Visible Repair Under Fire",
                "I misstated that figure two minutes ago—the accurate number is [X]. Let's correct the record now.",
                "Crisp, immediate, unapologetic clarity—raises status rather than lowering it.",
                "Hiding a slip and hoping nobody notices until an opponent weaponizes it.",
            ),
        ],
        {
            "congressional_hearing": "Owning a documented miss plainly and immediately denies the questioner 4 minutes of gotcha theater.",
            "courtroom_cross_exam": "Bring out your own witness's weakness on direct examination ('drawing the sting') before opposing counsel can.",
            "formal_debate": "Concede a genuine limit of your own policy upfront so your defense of the core benefits feels rock-solid.",
            "motivational_keynote": "Share the real moment you almost quit before calling the room to resilience.",
            "executive_qa": "Open a post-mortem with 'Here is what I missed as owner' before walking through the fix.",
            "standup_storytelling": "Make yourself the target of the first joke so the crowd relaxes and trusts you.",
        },
        "Do not confuse smooth confession with actual remediation—acknowledge the candor, then ask what structural safeguard prevents a repeat.",
        [9, 15, 18, 25],
        ["strategic-concession-pivot", "tactical-empathy-labeling"],
        ["speech-scene-tension-elevation"],
        "steelman_concession_pivot",
    ),
    _subtheme(
        "rhythmic-escalation-anaphora",
        "emotional_transport_elevation",
        "Rhythmic Escalation (Anaphora & Cadence Build)",
        "Repeating an opening phrase across 3-5 escalating clauses synchronizes listener breathing and expectation, turning prose into collective momentum.",
        "Repeat a 2-4 word syntactic anchor across 3+ parallel lines -> escalate stakes each beat -> break the pattern on the final quiet imperative.",
        [
            (
                "3-Beat Anaphora Build",
                "We are here because [A]. We are here because [B]. And we are here because [highest stake C].",
                "Slightly increase vocal resonance across A -> B -> C; hold 1.0s silence after C.",
                "Using anaphora on mundane logistics ('We updated Jira... We updated Slack...') sounds absurd.",
            ),
            (
                "Loud-to-Quiet Peak Drop",
                "Build rhythmic energy for 3 beats -> pause 1.2s -> deliver the final sentence softly and slowly.",
                "The contrast between peak volume and quiet intimacy creates goosebump attention.",
                "Shouting all the way through the close fatigues ears and feels performative.",
            ),
            (
                "Bookend Callback Close",
                "Return to the exact image or phrase from minute one, now transformed by everything proved in between.",
                "Slow down on the callback phrase so listeners feel the structural click.",
                "Forcing a callback that doesn't actually tie back to your core thesis.",
            ),
        ],
        {
            "congressional_hearing": "Close an opening statement with a 3-beat anaphora summarizing the three failures the committee must address.",
            "courtroom_cross_exam": "Use rhythmic repetition in closing argument ('The documents show... The timeline shows... The testimony shows...').",
            "formal_debate": "Close your final speech with a 3-beat synthesis of why your side wins on every criterion.",
            "motivational_keynote": "Classic keynote climax (MLK / Churchill cadence) landing on one unforgettable quiet line.",
            "executive_qa": "Use a subtle 3-beat parallel close at an all-hands to unify the company around one priority.",
            "standup_storytelling": "Build a comedic escalation list of 3-4 beats where the final beat snaps into absurd contrast.",
        },
        "When an opponent rides rhythmic rhetoric to sweep past missing evidence, pause and say calmly: 'That's moving language—now let's look at the actual numbers.'",
        [10, 21, 22],
        ["anaphora-rhythmic-repetition", "tricolon-rule-of-three"],
        ["speech-anaphora-quiet-drop", "speech-callback-arc"],
        "anaphora_escalation",
    ),
    _subtheme(
        "identity-elevation-agency",
        "emotional_transport_elevation",
        "Identity Elevation & Concrete Agency",
        "People resist guilt-based lecturing ('you are failing') but lean into identity elevation ('we are the kind of people who...') paired with one concrete next step.",
        "Mirror shared identity -> name the worthy standard -> give one unmistakable, low-friction first action.",
        [
            (
                "Identity Mirror ('Who We Are')",
                "Every single one of us has stood in a room where staying quiet was easier. The question is who we decide to be next.",
                "Warm, inclusive eye sweep across the room; avoid pointing fingers.",
                "Flattering an audience dishonestly feels manipulative.",
            ),
            (
                "One-Step Concrete Agency",
                "Don't try to fix the whole system tomorrow. Pick one conversation this week and do [exact 1-sentence behavior].",
                "Crisp, grounded imperative—moves emotion straight into calendar behavior.",
                "Ending with vague inspiration ('go change the world!') that evaporates in 10 minutes.",
            ),
            (
                "Shared-Role Call",
                "I'm not asking you to watch this happen; I'm asking you to own [specific role] starting Monday.",
                "Pause 0.6s before 'starting Monday.'",
                "Issuing a call to action before you have earned trust or proved the stakes.",
            ),
        ],
        {
            "congressional_hearing": "Appeal to institutional duty ('This committee exists to protect...') rather than partisan attacks.",
            "courtroom_cross_exam": "Elevate the jury's civic role in closing: 'You are the conscience of this community.'",
            "formal_debate": "Frame the ballot as a choice about what standard of evidence or fairness the room endorses.",
            "motivational_keynote": "Turn emotional peak into one concrete 24-hour commitment before applause.",
            "executive_qa": "Close a tough restructuring talk by naming the team's core craft identity and the exact next milestone.",
            "standup_storytelling": "End a narrative set by bonding the crowd as co-survivors of the same human absurdity.",
        },
        "Check whether an appeal to identity is being used to silence legitimate dissent ('A real team player wouldn't ask that').",
        [7, 21, 22],
        ["value-frame-elevation", "enthymeme-shared-premise"],
        ["speech-callback-arc"],
        "audience_mirror_elevation",
    ),
    # ENGINE 5: HUMOR, STATUS CALIBRATION & ROOM RECOVERY
    _subtheme(
        "assumption-snap-reinterpretation",
        "humor_status_recovery",
        "Assumption-Snap (Reinterpretation Turn)",
        "The brain predicts the ending of every sentence; walking listeners down Path A and snapping cleanly to Path B on the final word creates benign violation and laughter.",
        "Build a tight, believable Path A setup -> trim filler -> put the surprise reveal word at the very end -> hold silence.",
        [
            (
                "Last-Word Reveal",
                "Write the punchline so the single word that flips the meaning lands as the *final* word of the sentence.",
                "Deadpan delivery on the turn; do not laugh at your own line first.",
                "Explaining the joke or adding 5 extra words after the laugh trigger kills the snap.",
            ),
            (
                "Rule-of-Three Pattern Break",
                "Item 1 (normal), Item 2 (normal, establishes pattern), Item 3 (sharp left turn).",
                "Identical cadence on 1 and 2; micro-pause 0.3s before 3.",
                "Breaking the pattern on item 2 before the room even recognizes a pattern.",
            ),
            (
                "Literal-vs-Figurative Snap",
                "Take an abstract corporate cliché and interpret it with blunt physical literalism.",
                "Straight face, conversational pace.",
                "Over-relying on sarcasm until you sound bitter instead of sharp.",
            ),
        ],
        {
            "congressional_hearing": "Use crisp dry understatement—never broad stand-up—to expose an absurd contradiction.",
            "courtroom_cross_exam": "Use quiet irony only when the witness's own exaggeration hands it to you; never mock serious harm.",
            "formal_debate": "A 1-sentence dry twist exposes a bloated opponent claim faster than 2 minutes of stats.",
            "motivational_keynote": "Place a tight assumption-snap in minute one to prove warmth and intelligence immediately.",
            "executive_qa": "Use a light self-aware Rule-of-Three to break tension in a marathon review.",
            "standup_storytelling": "Core laugh engine: setup establishes assumption, punchline shatters it, tag rides the wave.",
        },
        "If an opponent uses a clever joke to dodge substance, smile briefly so you don't look stiff, then say: 'Great line—now back to the actual numbers.'",
        [11, 17],
        ["antithesis-sharp-contrast", "tricolon-rule-of-three"],
        ["debate-sharp-antithesis-close"],
        "humor_setup_laugh_turn",
    ),
    _subtheme(
        "status-calibration",
        "humor_status_recovery",
        "Status Calibration & Precision Self-Deprecation",
        "High-status speakers who poke fun at their own minor quirks signal abundance and security; insecure speakers either brag (arrogant) or trash their core competence (low-status).",
        "Self-deprecate on *minor personal quirks*, never on your *core competence*; keep posture tall and voice relaxed.",
        [
            (
                "Competence-Safe Self-Deprecation",
                "Joke about your coffee habit or bad handwriting—never joke that you 'don't really know the data.'",
                "Warm half-smile, upright shoulders, zero nervous giggling.",
                "Undermining your own core authority right before asking for a major decision.",
            ),
            (
                "Punch-Up / Shared-Pain Bonding",
                "Target the universal frustration everyone in the room shares (e.g., 47-slide decks, airport security) rather than individuals.",
                "Look across the room inclusively so everyone feels inside the joke.",
                "Punching down at junior staff or outsiders instantly alienates the room.",
            ),
            (
                "Warmth-Before-Authority Calibration",
                "Open with 10 seconds of genuine warmth/acknowledgment before shifting into firm declarative authority.",
                "Relaxed facial expression + grounded lower vocal register.",
                "Being overly chummy in a crisis when the room wants decisive command.",
            ),
        ],
        {
            "congressional_hearing": "Project calm, unhurried status—never trade insults; let composure signal who owns the room.",
            "courtroom_cross_exam": "Stay courteous to every witness and juror; high status never needs to bully.",
            "formal_debate": "Compliment an opponent's wit warmly before dismantling their premise—looks effortlessly superior.",
            "motivational_keynote": "Share a humble, funny personal flaw early so your later authority feels earned.",
            "executive_qa": "Use light shared-pain humor to reset a tense room before delivering hard news.",
            "standup_storytelling": "Play flexibly between high-status observation and low-status confession.",
        },
        "Never get baited into matching someone's condescending status play; stay warm, steady, and focused on verifiable facts.",
        [11, 16, 20],
        ["tactical-empathy-labeling"],
        ["congress-calm-interruption-reclaim"],
        "humor_setup_laugh_turn",
    ),
    _subtheme(
        "callback-insider-architecture",
        "humor_status_recovery",
        "Callback & Insider-Room Architecture",
        "Recalling a funny or vivid detail from 5 minutes earlier rewards attention and creates an instant 'shared inside joke' bond across the entire room.",
        "Plant a distinct concrete image early -> let the room forget it -> drop it back in at an unexpected later beat.",
        [
            (
                "Plant-and-Harvest Callback",
                "Drop a memorable specific detail in minute 1 -> recall it in minute 6 to punctuate a serious or funny turn.",
                "Say the callback phrase with a tiny knowing pause right before it.",
                "Forcing a callback to a moment that didn't land the first time.",
            ),
            (
                "Live-Room Reference",
                "Weave in something that actually happened in *this* room ten minutes ago (a prior speaker's phrase, a noisy door).",
                "Spontaneous, present eye contact—proves you are alive with them, not reciting a script.",
                "Referencing an awkward moment that embarrassed someone in the room.",
            ),
            (
                "Recurring Structural Refrain",
                "Return to one crisp 4-word refrain across three sections so the whole talk feels musically unified.",
                "Let the audience almost anticipate the refrain by beat three.",
                "Repeating a refrain so often it becomes annoying.",
            ),
        ],
        {
            "congressional_hearing": "Callback to the witness's own opening-statement promise during minute four when the exhibit contradicts it.",
            "courtroom_cross_exam": "Callback in closing argument to the exact 3-word phrase the witness used on cross-exam.",
            "formal_debate": "Callback to the opponent's own metaphor and flip it against their conclusion.",
            "motivational_keynote": "Close by harvesting the exact object or person you introduced in your opening story.",
            "executive_qa": "Callback to the CEO's stated top priority from the start of the meeting to anchor your ask.",
            "standup_storytelling": "Harvest an early laugh premise inside your closing bit for the biggest applause break of the set.",
        },
        "If an opponent weaponizes an earlier phrase of yours out of context, restore the full quote calmly in one sentence.",
        [10, 17],
        ["anaphora-rhythmic-repetition"],
        ["speech-callback-arc"],
        "humor_setup_laugh_turn",
    ),
    _subtheme(
        "hostility-aikido-recovery",
        "humor_status_recovery",
        "Hostility Aikido & Live Room Recovery",
        "Fighting hostility head-on raises adrenaline and splits the room; absorbing energy with calm curiosity or dry composure turns the room's sympathy decisively onto your side.",
        "Never flinch -> name the tension calmly -> redirect the energy back to the room's shared goal.",
        [
            (
                "The Elephant-First Reset",
                "Before we dive in, let's name the elephant in the room: [exact skepticism]. Here's why that's fair—and what changed.",
                "Direct, unbothered delivery—disarms silent hostility in 15 seconds.",
                "Naming an elephant you actually have no credible answer for.",
            ),
            (
                "Calm Curiosity Defusal",
                "That's a strong reaction—tell me the exact part of this plan that feels riskiest to you.",
                "Soften vocal edge, lean slightly in, listen without interrupting.",
                "Using faux-curiosity ('Why are you so upset?') that sounds patronizing.",
            ),
            (
                "Graceful Bomb / Glitch Recovery",
                "When a slide dies or a joke misses: 'Well, that landed in complete silence—let's get straight to the point.'",
                "Relaxed smile, immediate forward motion; never dwell for more than 3 seconds.",
                "Apologizing repeatedly or freezing in visible panic.",
            ),
        ],
        {
            "congressional_hearing": "Stay visibly calmer than an angry questioner; the contrast in composure wins the camera.",
            "courtroom_cross_exam": "When a witness snaps at you, pause 1 second and ask softly: 'I understand it's stressful—can you answer whether you sent the email?'",
            "formal_debate": "Absorb a personal jab with dry calm ('Now that the adjectives are out of the way, here is the data').",
            "motivational_keynote": "Turn a mic screech or dropped prop into a live human moment that warms the crowd.",
            "executive_qa": "Name the unspoken skepticism in a tense boardroom upfront before presenting your recovery plan.",
            "standup_storytelling": "Acknowledge a heckler with effortless composure so the crowd bonds with your control.",
        },
        "Do not let smooth charm deflect a real accountability issue—acknowledge the poise, then hold cleanly to the unresolved fact.",
        [2, 9, 11, 15, 20],
        ["tactical-empathy-labeling", "fear-urgency-deescalation"],
        ["congress-calm-interruption-reclaim"],
        "boundary_and_premise_refusal",
    ),
]

PLAYBOOKS: list[dict[str, Any]] = [
    # ENGINE 1 PLAYBOOKS
    {
        "id": "tension-release-ladder",
        "engine_id": "attention_predictive_control",
        "name": "The Tension-Release Ladder",
        "target_arenas": ["motivational_keynote", "executive_qa", "formal_debate"],
        "when_to_deploy": "Opening any talk, pitch, or speech when you have 30 seconds to earn real attention.",
        "escape_valves_closed": "Prevents listener mental drift during throat-clearing and background slides.",
        "beats": [
            {"beat_label": "1. Anomaly Hook", "action": "Open with a concrete expectation violation.", "example_line": "Everyone in this room assumes faster deploys mean more outages. Last quarter, the opposite happened.", "prosody_cue": "Crisp pace, zero filler."},
            {"beat_label": "2. Concrete Zoom", "action": "Narrow to 1 specific case or number.", "example_line": "Team B shipped 4x more often—and cut P0 incidents by 62%.", "prosody_cue": "Pause 0.4s before the second number."},
            {"beat_label": "3. Hidden Cost", "action": "Name what the old model quietly costs.", "example_line": "Our old batch releases weren't safer; they were hiding risk until Friday night.", "prosody_cue": "Slightly lower, grounded register."},
            {"beat_label": "4. <=8-Word Blade + Silence", "action": "Deliver the compressed takeaway and stop.", "example_line": "Small batches don't add risk. They expose it early.", "prosody_cue": "Slow 15%, drop pitch, hold 1.2s silence."},
        ],
        "live_room_signals": "Watch for heads lifting from laptops and eye lock on Beat 2; if eyes stay glazed, cut context and jump straight to Beat 4.",
        "counter_strategy": "Skeptics may say 'Team B was a special case'—have the denominator/control comparison ready immediately.",
        "drill_90s": "Pick one counterintuitive lesson from your work. Deliver Beats 1-4 in 45 seconds, holding a true 1.2s silence after Beat 4.",
        "linked_moves": [4, 6, 14, 2],
    },
    {
        "id": "bluf-zoom-sandwich",
        "engine_id": "attention_predictive_control",
        "name": "The Executive BLUF-Zoom Sandwich",
        "target_arenas": ["executive_qa", "congressional_hearing"],
        "when_to_deploy": "High-stakes updates or Q&A with impatient decision-makers who interrupt rambles.",
        "escape_valves_closed": "Eliminates premature interruptions caused by burying the answer.",
        "beats": [
            {"beat_label": "1. One-Sentence Headline", "action": "Give the exact answer or recommendation first.", "example_line": "My recommendation is to delay launch by 10 days to fix the auth race condition.", "prosody_cue": "Flat, declarative downward inflection."},
            {"beat_label": "2. Two-Driver Map", "action": "Signpost exactly two reasons—no more.", "example_line": "Two drivers: customer blast radius and a clean 6-day fix window.", "prosody_cue": "Clear rhythmic separation."},
            {"beat_label": "3. Concrete Proof", "action": "Give one verifiable metric per driver.", "example_line": "Right now 14% of SSO logins fail under peak load; the patch is already in staging.", "prosody_cue": "Brisk, confident pace."},
            {"beat_label": "4. Decision Hand-Off", "action": "Offer depth only if they want it.", "example_line": "Happy to walk through the load test—or if that's enough, I'm asking for greenlight on May 14.", "prosody_cue": "Pause and let them choose."},
        ],
        "live_room_signals": "If an executive nods at Beat 2, skip Beat 3 and go straight to Beat 4.",
        "counter_strategy": "If pushed on 'Why didn't we catch this earlier?', do not get defensive—answer the root cause in 1 sentence, then return to the May 14 decision.",
        "drill_90s": "Answer a tough status question using all 4 beats in under 40 seconds without saying 'basically' or 'so yeah.'",
        "linked_moves": [1, 4, 6, 22],
    },
    {
        "id": "metaphor-compression-anchor",
        "engine_id": "attention_predictive_control",
        "name": "The Mental-Model Metaphor Anchor",
        "target_arenas": ["motivational_keynote", "formal_debate", "courtroom_cross_exam"],
        "when_to_deploy": "When technical or legal complexity threatens to lose a mixed audience or jury.",
        "escape_valves_closed": "Stops listeners from zoning out when jargon density spikes.",
        "beats": [
            {"beat_label": "1. Name the Jargon Friction", "action": "Acknowledge the complex term briefly.", "example_line": "You'll hear engineers call this 'cascading retry storms.'", "prosody_cue": "Light, accessible tone."},
            {"beat_label": "2. Physical Everyday Anchor", "action": "Map it to one physical system everyone has felt.", "example_line": "Picture 10,000 people hitting 'redial' at the exact second a phone line glitches.", "prosody_cue": "Vivid physical verbs, slight slowdown."},
            {"beat_label": "3. Causal Turn", "action": "Show what breaks inside the metaphor.", "example_line": "The original glitch took two seconds; the redials kept the system down for four hours.", "prosody_cue": "Contrast pace between 'two seconds' and 'four hours.'"},
            {"beat_label": "4. Action Rule", "action": "Translate the metaphor directly into your fix.", "example_line": "That's why our fix adds smart backoff—teaching the system when to pause before redialing.", "prosody_cue": "Crisp downward close."},
        ],
        "live_room_signals": "Look for eyebrows relaxing and slight nods on Beat 2—that confirms the mental model clicked.",
        "counter_strategy": "Experts may nitpick metaphor edge cases—preempt with 'It's a simplified picture, and I have the exact telemetry for the deep dive.'",
        "drill_90s": "Explain one technical concept from your domain to a smart non-expert using Beats 1-4 in 60 seconds.",
        "linked_moves": [6, 14, 23],
    },
    # ENGINE 2 PLAYBOOKS
    {
        "id": "three-step-frame-lock",
        "engine_id": "frame_reality_control",
        "name": "The 3-Step Frame Lock",
        "target_arenas": ["formal_debate", "executive_qa", "congressional_hearing"],
        "when_to_deploy": "When the room or opponent is judging you on a narrow or hostile scoreboard.",
        "escape_valves_closed": "Prevents you from bleeding credibility by arguing inside a losing premise.",
        "beats": [
            {"beat_label": "1. Name Their Frame Calmly", "action": "State the current criterion without mocking it.", "example_line": "So far we've been looking at this purely through Q2 upfront spend.", "prosody_cue": "Neutral, fair tone."},
            {"beat_label": "2. Expose the Blind Spot", "action": "Show the concrete risk their frame hides.", "example_line": "That lens misses the $1.8M in churn already triggered by our current outage rate.", "prosody_cue": "Factual, grounded delivery."},
            {"beat_label": "3. Lock the Higher Scoreboard", "action": "Install a criterion everyone already agrees matters more.", "example_line": "The real scoreboard isn't upfront cost—it's net retained revenue over 12 months.", "prosody_cue": "Pause 0.5s before 'net retained revenue.'"},
            {"beat_label": "4. Prove Inside Your Frame", "action": "Drop your single strongest proof on the new scoreboard.", "example_line": "On that scoreboard, this investment pays back in 11 weeks.", "prosody_cue": "Clean full stop."},
        ],
        "live_room_signals": "Notice when the next question uses *your* vocabulary ('net retained revenue')—that means the frame lock succeeded.",
        "counter_strategy": "If they pull back to Q2 cash constraints, acknowledge liquidity directly and show a phased milestone option.",
        "drill_90s": "Take a pushback you expect next week ('too expensive' or 'too slow') and run all 4 beats in 45 seconds.",
        "linked_moves": [5, 13, 24],
    },
    {
        "id": "oxford-steelman-trap",
        "engine_id": "frame_reality_control",
        "name": "The Oxford Steelman-Then-Break",
        "target_arenas": ["formal_debate", "executive_qa", "courtroom_cross_exam"],
        "when_to_deploy": "When addressing an intelligent, skeptical audience that already leans toward the opposing view.",
        "escape_valves_closed": "Disarms confirmation bias and strips the opponent of their best rebuttal before they speak.",
        "beats": [
            {"beat_label": "1. Best-Version Steelman", "action": "Articulate the opponent's strongest case better than they did.", "example_line": "The strongest argument against open weights is serious: once a capability is released, you cannot recall it.", "prosody_cue": "Unhurried, genuinely respectful."},
            {"beat_label": "2. Grant What Is True", "action": "Explicitly validate the accurate core.", "example_line": "That irreversibility concern is completely real.", "prosody_cue": "Short declarative sentence + 0.5s pause."},
            {"beat_label": "3. Isolate the Breaking Assumption", "action": "Pin the single hidden premise where their case fails.", "example_line": "Where that argument breaks is assuming closed labs have a monopoly on safety discovery.", "prosody_cue": "Crisp, surgical emphasis."},
            {"beat_label": "4. Flip the Conclusion", "action": "Show why the shared value actually supports your side.", "example_line": "If safety depends on independent red-teaming, secrecy increases the very risk we're trying to prevent.", "prosody_cue": "Downward period + 1.0s silence."},
        ],
        "live_room_signals": "Watch skeptical listeners nod during Beats 1-2; that physical nod lowers their guard right before Beat 3.",
        "counter_strategy": "If opponent accuses you of agreeing with them, repeat Beat 3 cleanly without rushing.",
        "drill_90s": "Pick a controversial work or policy topic. Spend 20s steelmanning the opposite side, then 25s executing Beats 3-4.",
        "linked_moves": [5, 13, 19, 25],
    },
    {
        "id": "presupposition-audit-flip",
        "engine_id": "frame_reality_control",
        "name": "The Presupposition Audit & Flip",
        "target_arenas": ["congressional_hearing", "formal_debate", "executive_qa"],
        "when_to_deploy": "When hit with a loaded 'when did you stop...' question that smuggles in a false premise.",
        "escape_valves_closed": "Blocks the trap where answering 'yes' or 'no' validates an untrue accusation.",
        "beats": [
            {"beat_label": "1. Pause & De-escalate", "action": "Take 1 full second of calm silence before speaking.", "example_line": "[1.0s calm silence, steady gaze]", "prosody_cue": "Visible stillness removes urgency panic."},
            {"beat_label": "2. Extract the Hidden Premise", "action": "Name the baked-in assumption calmly.", "example_line": "That question assumes we ignored the April warning.", "prosody_cue": "Neutral, non-defensive tone."},
            {"beat_label": "3. Anchor the Verified Record", "action": "Replace the premise with one timestamped fact.", "example_line": "In fact, we halted rollout 48 hours after that memo—it's on page 4 of the log.", "prosody_cue": "Specific, crisp dates/numbers."},
            {"beat_label": "4. Answer the Real Question", "action": "Close by answering the legitimate underlying concern.", "example_line": "What we did miss was communicating that halt to partners quickly enough, and here's how we fixed it.", "prosody_cue": "Calm authority."},
        ],
        "live_room_signals": "Watch if the questioner tries to talk over Beat 2—hold steady cadence without raising pitch.",
        "counter_strategy": "Never sound outraged by a loaded question; cool factual precision makes the questioner look overreaching.",
        "drill_90s": "Have a partner ask a loaded question about a missed deadline; execute Beats 1-4 in 35 seconds.",
        "linked_moves": [2, 3, 12, 13],
    },
    # ENGINE 3 PLAYBOOKS
    {
        "id": "four-beat-cross-exam-ladder",
        "engine_id": "adversarial_interrogation",
        "name": "The 4-Beat Cross-Examination Ladder",
        "target_arenas": ["courtroom_cross_exam", "congressional_hearing", "formal_debate"],
        "when_to_deploy": "Questioning an adverse witness, executive, or debater when you hold a contradicting exhibit or quote.",
        "escape_valves_closed": "Closes the 'explain it away' and 'that's out of context' escape valves.",
        "beats": [
            {"beat_label": "1. Lock Baseline Fact", "action": "Establish one undeniable, harmless fact.", "example_line": "You were VP of Safety in March 2025, correct?", "prosody_cue": "Calm, conversational, leading."},
            {"beat_label": "2. Lock Their Own Standard", "action": "Get them to endorse the rule in the abstract.", "example_line": "And your published policy says critical defects must be disclosed within 72 hours, right?", "prosody_cue": "Reasonable, unhurried."},
            {"beat_label": "3. Present Contradicting Artifact", "action": "Put the dated exhibit or quote directly on the table.", "example_line": "Exhibit 4 shows you received the critical defect report on March 3, and disclosure happened on April 19—47 days later, correct?", "prosody_cue": "Slow down on the dates and '47 days later.'"},
            {"beat_label": "4. Stop Talking (Zero 'Why')", "action": "Do NOT ask 'why did you do that?'—let the silence land.", "example_line": "No further questions on Exhibit 4.", "prosody_cue": "2.0s stillness; save the conclusion for summary."},
        ],
        "live_room_signals": "If they try to pivot on Beat 3 ('Well, it's complicated...'), use the Evasion Mirror: 'Is the date on Exhibit 4 March 3, yes or no?'",
        "counter_strategy": "If they deny the exhibit, have the authenticating signature/email header ready as your next single-fact brick.",
        "drill_90s": "Draft 4 leading questions from a real contradiction; practice asking them slowly without adding a single 'why' question.",
        "linked_moves": [2, 3, 12, 13],
    },
    {
        "id": "congressional-witness-two-track",
        "engine_id": "adversarial_interrogation",
        "name": "The Congressional Two-Track Witness Defense",
        "target_arenas": ["congressional_hearing", "executive_qa", "courtroom_cross_exam"],
        "when_to_deploy": "Defending yourself or your organization under hostile, clipped, yes-or-no questioning.",
        "escape_valves_closed": "Prevents both fatal traps: looking evasive OR agreeing to a distorted soundbite.",
        "beats": [
            {"beat_label": "1. 1-Second Composure Buffer", "action": "Breathe and pause 1s so adrenaline doesn't spike your pitch.", "example_line": "[Steady posture, relaxed jaw]", "prosody_cue": "Slow exhale before first word."},
            {"beat_label": "2. Split the Compound Track", "action": "Separate the verifiable fact from the loaded label in 8 words.", "example_line": "Senator, that blends two distinct issues: timing and intent.", "prosody_cue": "Respectful, crisp, zero irritation."},
            {"beat_label": "3. Direct Short Answer on Track 1", "action": "Give an unmistakable direct answer on the factual track.", "example_line": "On timing, yes—the alert went out 18 hours late, and that was unacceptable.", "prosody_cue": "Direct, unhedged."},
            {"beat_label": "4. Firm Correction on Track 2", "action": "Reject the false characterization cleanly and stop.", "example_line": "On intent, no—there was zero directive to conceal it, as the engineering logs show.", "prosody_cue": "Firm downward close; stop talking."},
        ],
        "live_room_signals": "If the questioner cuts you off during Beat 3, pause, smile calmly, and say: 'The short answer on timing is yes; on intent, no.'",
        "counter_strategy": "Never argue tone with a committee chair; keep every sentence under 15 words so it cannot be clipped out of context.",
        "drill_90s": "Practice splitting 3 hostile compound questions into 10-second Track 1 / Track 2 answers.",
        "linked_moves": [2, 3, 12, 15, 27],
    },
    {
        "id": "evasion-mirror-clock-reclaim",
        "engine_id": "adversarial_interrogation",
        "name": "The Evasion Mirror & Clock Reclaim",
        "target_arenas": ["congressional_hearing", "formal_debate", "executive_qa"],
        "when_to_deploy": "When an interviewee, witness, or peer dodges your direct question with rehearsed talking points.",
        "escape_valves_closed": "Closes the filibuster and topic-change escape valves without making you look hostile.",
        "beats": [
            {"beat_label": "1. Let the Dodge Become Audible", "action": "Wait 5-8 seconds so the room hears they aren't answering.", "example_line": "[Calm listening posture]", "prosody_cue": "No eye-rolling or interrupting on word 2."},
            {"beat_label": "2. Surgical Reclaim", "action": "Step in on a breath with a 3-word acknowledgment.", "example_line": "Thank you—reclaiming my time.", "prosody_cue": "Even, calm authority."},
            {"beat_label": "3. Verbatim Slow Mirror", "action": "Repeat the exact question word-for-word, 20% slower.", "example_line": "My question was simpler: did you authorize the transfer on June 2, yes or no?", "prosody_cue": "Lower pitch, slower pace."},
            {"beat_label": "4. Record Stamp if Dodged Again", "action": "Stamp the non-answer neutrally and move on.", "example_line": "I'll take that as a refusal to answer for the record—moving to Exhibit 5.", "prosody_cue": "Zero anger; instant pivot."},
        ],
        "live_room_signals": "Watch the room/audience shift leaning forward on Beat 3—everyone hears the exact contrast between your clarity and their dodge.",
        "counter_strategy": "Ensure your original question is truly short and fair (<12 words); mirroring a rambling question backfires.",
        "drill_90s": "Ask a 10-word question, simulate a 10-second filibuster, then execute Beats 2-4 with total vocal calm.",
        "linked_moves": [2, 3, 12, 19],
    },
    # ENGINE 4 PLAYBOOKS
    {
        "id": "story-mirror-call-arc",
        "engine_id": "emotional_transport_elevation",
        "name": "The Story-Mirror-Call Arc",
        "target_arenas": ["motivational_keynote", "courtroom_cross_exam", "executive_qa"],
        "when_to_deploy": "Closing a keynote, all-hands, or persuasive speech when you want lasting action, not polite applause.",
        "escape_valves_closed": "Closes the 'that was inspiring, now back to business as usual' gap.",
        "beats": [
            {"beat_label": "1. 20-Second Concrete Scene", "action": "Drop straight into 1 person, 1 place, 1 sensory detail.", "example_line": "Hospital waiting room, 3 AM. Fluorescent lights buzzing. A nurse kneels to eye level and says four quiet words.", "prosody_cue": "Present tense, intimate pace."},
            {"beat_label": "2. Human Stakes Pause", "action": "Let the emotional weight register before explaining.", "example_line": "[1.0s silence]", "prosody_cue": "Hold steady gaze."},
            {"beat_label": "3. Room Mirror", "action": "Connect the scene directly to the audience's own identity.", "example_line": "Every single one of us has a moment this week where someone needs us to kneel to eye level instead of hiding behind policy.", "prosody_cue": "Sweep gaze across the room."},
            {"beat_label": "4. Unmistakable First Action", "action": "Land one concrete 24-hour behavior.", "example_line": "Pick one person tomorrow. Show up in person. Say the quiet truth.", "prosody_cue": "Drop volume 20% on final 4 words + silence."},
        ],
        "live_room_signals": "Dead-quiet stillness in the room during Beat 2 means narrative transport is locked in.",
        "counter_strategy": "Keep Beat 1 completely true and specific—invented or sentimental stories break trust instantly.",
        "drill_90s": "Deliver a 60-second Story-Mirror-Call using a real moment from your own life, ending on a quiet 4-word imperative.",
        "linked_moves": [18, 21, 22, 2],
    },
    {
        "id": "anaphora-quiet-drop-close",
        "engine_id": "emotional_transport_elevation",
        "name": "The Anaphora-to-Quiet-Drop Close",
        "target_arenas": ["motivational_keynote", "courtroom_cross_exam", "formal_debate"],
        "when_to_deploy": "The final 45 seconds of a major speech, closing argument, or debate rebuttal.",
        "escape_valves_closed": "Prevents weak, trailing endings ('So yeah, thank you, any questions?').",
        "beats": [
            {"beat_label": "1. Anchor Beat 1", "action": "Launch the repeating opening phrase on a concrete proof.", "example_line": "We didn't build this because it was easy.", "prosody_cue": "Grounded, rhythmic start."},
            {"beat_label": "2. Anchor Beat 2 (Escalate)", "action": "Repeat the opening phrase with wider stakes.", "example_line": "We didn't build this because it was popular.", "prosody_cue": "Slightly fuller vocal projection."},
            {"beat_label": "3. Anchor Beat 3 (Peak)", "action": "Peak on the deepest shared value.", "example_line": "We built it because the people counting on us deserve better than excuses.", "prosody_cue": "Peak resonance, then full 1.2s stop."},
            {"beat_label": "4. Quiet Callback Imperative", "action": "Drop volume 30% for the final unforgettable line.", "example_line": "Now let's go prove it.", "prosody_cue": "Soft, crisp, zero rush into 'thank you.'"},
        ],
        "live_room_signals": "Hold stillness for 1.5 seconds after Beat 4 before saying 'Thank you'—never step on your own landing.",
        "counter_strategy": "Earn the emotional peak with concrete evidence earlier in the talk; anaphora without earlier proof rings hollow.",
        "drill_90s": "Write and deliver a 4-beat Anaphora-to-Quiet-Drop close for your next presentation; check the volume drop on Acoustic Mirror.",
        "linked_moves": [10, 21, 22],
    },
    {
        "id": "vulnerability-to-standard-reset",
        "engine_id": "emotional_transport_elevation",
        "name": "The Vulnerability-to-Standard Leadership Reset",
        "target_arenas": ["executive_qa", "motivational_keynote", "congressional_hearing"],
        "when_to_deploy": "After a public failure, missed quarter, or loss of trust when the room expects spin.",
        "escape_valves_closed": "Disarms cynicism by replacing corporate deflection with visible ownership.",
        "beats": [
            {"beat_label": "1. Unvarnished Ownership", "action": "Name the failure plainly without passive voice.", "example_line": "We missed the reliability bar last month, and that starts with my decision to ship early.", "prosody_cue": "Direct, unhurried, zero excuses."},
            {"beat_label": "2. Name the Human Cost", "action": "Show you felt the impact on customers or teammates.", "example_line": "Support teams worked two weekends cleaning up a mess engineering created.", "prosody_cue": "Sincere, grounded tone."},
            {"beat_label": "3. Concrete Structural Change", "action": "State the exact guardrails now in place.", "example_line": "Starting today, zero release goes out without automated rollback verified in staging.", "prosody_cue": "Crisp, operational authority."},
            {"beat_label": "4. Elevate Back to Standard", "action": "Call the room forward into shared pride.", "example_line": "We don't lower our bar after a miss—we build a stronger floor.", "prosody_cue": "Firm downward close."},
        ],
        "live_room_signals": "Tension visibly drops in people's shoulders on Beat 1 when they realize you aren't going to spin.",
        "counter_strategy": "Follow through visibly within 7 days—candor without behavioral follow-through destroys trust twice as fast.",
        "drill_90s": "Rehearse a 45-second ownership reset for a real setback without using the passive phrase 'mistakes were made.'",
        "linked_moves": [9, 15, 22, 25],
    },
    # ENGINE 5 PLAYBOOKS
    {
        "id": "elephant-first-hostile-reset",
        "engine_id": "humor_status_recovery",
        "name": "The Elephant-First Hostile Room Reset",
        "target_arenas": ["executive_qa", "standup_storytelling", "motivational_keynote"],
        "when_to_deploy": "Walking into a cold, skeptical, or fatigued room where everyone is thinking the same unspoken objection.",
        "escape_valves_closed": "Stops the audience from tuning you out while mentally rehearsing their objection.",
        "beats": [
            {"beat_label": "1. Name the Elephant Deadpan", "action": "Voice the room's exact skepticism with dry precision.", "example_line": "I know what half of you are thinking: 'Great, another process talk at 4 PM on a Thursday.'", "prosody_cue": "Dry warmth, tiny pause after 'Thursday.'"},
            {"beat_label": "2. Validate Why They're Right", "action": "Agree with the sane core of their skepticism.", "example_line": "Honestly, after last quarter's 60-slide deck, I'd be skeptical too.", "prosody_cue": "Shared-pain humor, relaxed posture."},
            {"beat_label": "3. Contrast Promise", "action": "Set a tight, surprising boundary for this session.", "example_line": "So here's the deal: zero slides, three concrete fixes, and we finish ten minutes early.", "prosody_cue": "Crisp Rule-of-Three rhythm."},
            {"beat_label": "4. Instant First Proof", "action": "Deliver immediate value in the very next sentence.", "example_line": "Fix number one cuts your weekly reporting time in half starting Monday.", "prosody_cue": "Brisk forward momentum."},
        ],
        "live_room_signals": "A collective chuckle or exhale on Beats 1-2 tells you the room's threat shield just dropped.",
        "counter_strategy": "You MUST keep the Beat 3 promise (actually finish early / keep it tight) or you burn the goodwill instantly.",
        "drill_90s": "Open a talk to a tired, skeptical room using Beats 1-4 in 30 seconds.",
        "linked_moves": [11, 16, 20, 4],
    },
    {
        "id": "setup-snap-callback-engine",
        "engine_id": "humor_status_recovery",
        "name": "The Setup-Snap-Callback Comedy Engine",
        "target_arenas": ["standup_storytelling", "motivational_keynote", "formal_debate"],
        "when_to_deploy": "When you want genuine laughs that reinforce your point rather than distracting from it.",
        "escape_valves_closed": "Eliminates flat, over-explained jokes that drain stage authority.",
        "beats": [
            {"beat_label": "1. Clean Path-A Setup", "action": "Establish one normal, relatable assumption in <=15 words.", "example_line": "Our company loves 'radical transparency'—right up until someone asks about the snack budget.", "prosody_cue": "Straight face, crisp cadence."},
            {"beat_label": "2. Last-Word Snap + Ride", "action": "Land the turn word last and stay completely silent during the laugh.", "example_line": "[Wait for laugh crest to fall before speaking]", "prosody_cue": "Zero self-chuckle, hold stillness."},
            {"beat_label": "3. Quick Tag", "action": "Drop a 4-6 word topper while energy is still high.", "example_line": "Suddenly it's classified like nuclear codes.", "prosody_cue": "Dry throwaway inflection."},
            {"beat_label": "4. Later Callback Harvest", "action": "Recall 'the snack budget' 5 minutes later to bond the whole room.", "example_line": "And yes, this dashboard is even more protected than the snack budget.", "prosody_cue": "Tiny knowing pause before the callback."},
        ],
        "live_room_signals": "If Beat 1 gets a smile instead of a laugh, skip Beat 3 and glide straight into your main point with zero awkwardness.",
        "counter_strategy": "Never force humor in moments of real grief or crisis—read the room's emotional temperature first.",
        "drill_90s": "Take one workplace absurdity, trim the setup to <=15 words, put the turn word last, and practice holding silence.",
        "linked_moves": [10, 11, 17],
    },
    {
        "id": "heckler-interruption-aikido",
        "engine_id": "humor_status_recovery",
        "name": "Hostile Interruption & Heckler Aikido",
        "target_arenas": ["standup_storytelling", "formal_debate", "executive_qa", "congressional_hearing"],
        "when_to_deploy": "When someone interrupts aggressively, heckles, or tries to hijack the room's status.",
        "escape_valves_closed": "Prevents defensive escalation that lowers your status to the disrupter's level.",
        "beats": [
            {"beat_label": "1. Absorb Without Flinching", "action": "Pause 1 second, drop shoulders, look calmly at the interrupter.", "example_line": "[1.0s relaxed silence]", "prosody_cue": "Stillness signals unshakeable status."},
            {"beat_label": "2. Label or Dry Acknowledge", "action": "Acknowledge the energy without fighting it.", "example_line": "You clearly care deeply about this—and I appreciate the passion.", "prosody_cue": "Warm, steady, zero sarcasm."},
            {"beat_label": "3. Set a Clean Room Boundary", "action": "Protect the rest of the room's time cleanly.", "example_line": "Give me 60 seconds to finish this point for everyone here, and you'll get the very first question.", "prosody_cue": "Inclusive eye sweep back to the room."},
            {"beat_label": "4. Seamless Re-Entry", "action": "Resume your exact sentence without losing rhythm.", "example_line": "As we were looking at the second constraint...", "prosody_cue": "Immediate calm flow."},
        ],
        "live_room_signals": "Notice the rest of the room leaning toward you on Beat 3—protecting *their* time makes them your allies.",
        "counter_strategy": "If the disrupter keeps shouting through Beat 3, stay calm and let the moderator/room handle removal while you remain composed.",
        "drill_90s": "Run Surprise Interruption Mode in Practice Lab and execute Beats 1-4 smoothly without rushing.",
        "linked_moves": [2, 9, 15, 20, 27],
    },
]


PRIMARY_PROOF_ENGINES: frozenset[str] = frozenset({"frame_reality_control", "adversarial_interrogation"})

_PRESUPP_RE = re.compile(r"\b(?:assume|suppose|do\s+you\s+agree|would\s+you\s+agree|did\s+you|isn't\s+it|aren't\s+you|yes\s+or\s+no)\b", re.I)
_REFRAME_CUE_RE = re.compile(
    r"\b(?:not\s+a\s+question\s+of|rather\s+than|instead\s+of|distinction|"
    r"two\s+(?:things|separate|different|distinct)|that's\s+not|the\s+real\s+(?:question|issue)|actually)\b",
    re.I,
)
_CONCESSION_OPEN_RE = re.compile(
    r"\b(?:yes|right|correct|that's\s+right|that's\s+correct|i\s+agree|we\s+agree|certainly|fair\s+enough)\b",
    re.I,
)
_PIVOT_CONJ_RE = re.compile(r"\b(?:but|however|except|yet|though|although|still|nonetheless)\b", re.I)
_CATEGORY_SCALE_RE = re.compile(
    r"\b(?:constitution|constitutional|amendment|precedent|congress|statute|public|principle|standard|rule|state|states|citizens|country|nation|federal|rights)\b",
    re.I,
)
_CUTOFF_OR_RECLAIM_RE = re.compile(
    r"(?:--|—)\s*$|\b(?:reclaim(?:ing)?\s+my\s+time|let\s+me\s+finish|if\s+i\s+(?:may|could)\s+finish|as\s+i\s+was\s+saying|hold\s+on)\b",
    re.I,
)


def load_discourse_excerpts() -> dict[str, dict[str, Any]]:
    if not DISCOURSE_PATH.exists():
        return {}
    data = json.loads(DISCOURSE_PATH.read_text(encoding="utf-8"))
    return {p["id"]: p for p in data.get("patterns", [])}


def load_adversarial_analysis() -> dict[str, Any]:
    if not ADVERSARIAL_PATH.exists():
        return {}
    return json.loads(ADVERSARIAL_PATH.read_text(encoding="utf-8"))


def _exchange_sig(ex: dict[str, Any]) -> tuple[str, int, str]:
    turns = ex.get("turns", [])
    first_txt = turns[0].get("text", "")[:80] if turns else ""
    return (ex.get("source_id", ""), int(ex.get("turn_index", -1)), first_txt)


def _score_exchange_for_subtheme(subtheme_id: str, ex: dict[str, Any]) -> float:
    turns = ex.get("turns", [])
    t0 = turns[0]["text"] if len(turns) > 0 else ""
    t1 = turns[1]["text"] if len(turns) > 1 else ""
    t2 = turns[2]["text"] if len(turns) > 2 else ""
    first_14_t1 = " ".join(t1.split()[:14])
    q_type = ex.get("question_type", "")
    r_class = ex.get("response_class", "")
    stance = ex.get("frame_stance", "unclassified")
    overlap = ex.get("frame_lexical_overlap")
    int_rec = bool(ex.get("interruption_recovery"))

    score = 1.0
    # Slight preference for crisp readable multi-turn exchanges
    if len(turns) >= 2 and 12 <= len(t0.split()) <= 85 and 10 <= len(t1.split()) <= 110:
        score += 1.0

    if subtheme_id == "presupposition-engineering":
        if q_type in ("binary_record_lock", "hypothetical_stress_test"):
            score += 5.0
        if _PRESUPP_RE.search(t0):
            score += 4.0
        if stance in ("frame_adopted", "frame_partial_negotiation"):
            score += 1.5
    elif subtheme_id == "scoreboard-hijacking":
        if stance == "frame_resisted":
            score += 5.0
        if _REFRAME_CUE_RE.search(t1):
            score += 5.0
        if overlap is not None and overlap < 0.15:
            score += 2.5
    elif subtheme_id == "steelman-then-break":
        if _CONCESSION_OPEN_RE.search(first_14_t1) and _PIVOT_CONJ_RE.search(t1):
            score += 9.0
        elif _CONCESSION_OPEN_RE.search(first_14_t1):
            score += 4.0
        elif _PIVOT_CONJ_RE.search(t1):
            score += 2.0
        if stance in ("frame_partial_negotiation", "frame_resisted"):
            score += 1.5
    elif subtheme_id == "category-migration":
        if q_type == "hypothetical_stress_test":
            score += 6.0
        cat_hits = len(_CATEGORY_SCALE_RE.findall(t0 + " " + t1))
        score += min(cat_hits * 1.2, 6.0)
    elif subtheme_id == "funnel-box-in-sequence":
        if q_type == "binary_record_lock":
            score += 6.0
        if len(turns) == 3:
            score += 4.0
        if r_class == "direct_closed_answer":
            score += 3.5
    elif subtheme_id == "precision-interruption-reclaim":
        if int_rec:
            score += 7.0
        if q_type == "interruption_floor_reclaim":
            score += 4.0
        if any(_CUTOFF_OR_RECLAIM_RE.search(tr.get("text", "")) for tr in turns):
            score += 3.0
    elif subtheme_id == "evasion-mirror":
        if len(turns) == 3 and "?" in t2:
            score += 6.0
        if r_class == "long_pivot_or_filibuster":
            score += 5.0
        elif stance == "frame_resisted":
            score += 3.0
        if len(turns) == 3:
            score += 2.0
    elif subtheme_id == "defensive-trap-breaking":
        if r_class == "premise_separation_or_pushback":
            score += 9.0
        if _REFRAME_CUE_RE.search(t1):
            score += 3.0
        if q_type in ("binary_record_lock", "hypothetical_stress_test"):
            score += 2.0

    return round(score, 3)


def _format_primary_proof(ex: dict[str, Any]) -> dict[str, Any]:
    return {
        "arena": ex["arena"],
        "portal": ex["portal"],
        "source_id": ex["source_id"],
        "title": ex["title"],
        "source_url": ex["source_url"],
        "question_type": ex["question_type"],
        "response_class": ex["response_class"],
        "frame_stance": ex.get("frame_stance", "unclassified"),
        "frame_lexical_overlap": ex.get("frame_lexical_overlap"),
        "interruption_recovery": bool(ex.get("interruption_recovery", False)),
        "turns": ex["turns"],
    }


def _select_primary_proofs_for_subthemes(
    subthemes: list[dict[str, Any]], adversarial_data: dict[str, Any]
) -> dict[str, list[dict[str, Any]]]:
    # Combine subtheme_exchange_pool and featured_exchanges, deduplicated
    raw_pool = list(adversarial_data.get("subtheme_exchange_pool", [])) + list(
        adversarial_data.get("featured_exchanges", [])
    )
    pool_by_arena: dict[str, list[dict[str, Any]]] = {
        "courtroom_cross_exam": [],
        "congressional_hearing": [],
    }
    seen_pool: set[tuple[str, int, str]] = set()
    for ex in raw_pool:
        arena = ex.get("arena")
        if arena not in pool_by_arena:
            continue
        sig = _exchange_sig(ex)
        if sig in seen_pool:
            continue
        seen_pool.add(sig)
        pool_by_arena[arena].append(ex)

    # Order the 8 Engine 2 & Engine 3 subthemes so rarest/most-specific patterns pick first
    priority_order = [
        "defensive-trap-breaking",
        "precision-interruption-reclaim",
        "steelman-then-break",
        "evasion-mirror",
        "funnel-box-in-sequence",
        "category-migration",
        "scoreboard-hijacking",
        "presupposition-engineering",
    ]
    target_ids = {
        st["id"] for st in subthemes if st["engine_id"] in PRIMARY_PROOF_ENGINES
    }
    ordered_ids = [sid for sid in priority_order if sid in target_ids] + [
        sid for sid in sorted(target_ids) if sid not in priority_order
    ]

    used_sigs: set[tuple[str, int, str]] = set()
    used_sources_by_arena: dict[str, dict[str, int]] = {
        "courtroom_cross_exam": {},
        "congressional_hearing": {},
    }
    result: dict[str, list[dict[str, Any]]] = {}

    for sid in ordered_ids:
        picked: list[dict[str, Any]] = []
        for arena in ("courtroom_cross_exam", "congressional_hearing"):
            candidates = [
                ex for ex in pool_by_arena[arena] if _exchange_sig(ex) not in used_sigs
            ]
            if not candidates:
                continue
            # Prefer unused source_id slightly to spread proofs across distinct cases/hearings
            candidates.sort(
                key=lambda ex: (
                    -_score_exchange_for_subtheme(sid, ex),
                    used_sources_by_arena[arena].get(ex["source_id"], 0),
                    ex["source_id"],
                    int(ex.get("turn_index", 0)),
                )
            )
            best = candidates[0]
            sig = _exchange_sig(best)
            used_sigs.add(sig)
            used_sources_by_arena[arena][best["source_id"]] = (
                used_sources_by_arena[arena].get(best["source_id"], 0) + 1
            )
            picked.append(_format_primary_proof(best))
        result[sid] = picked

    return result


def build_architecture() -> dict[str, Any]:
    discourse_map = load_discourse_excerpts()
    adversarial_data = load_adversarial_analysis()
    adv_totals = adversarial_data.get("totals", {})
    primary_proofs_map = _select_primary_proofs_for_subthemes(SUBTHEMES, adversarial_data)

    # Attach live mined excerpts to every subtheme + primary-source SCOTUS/Senate proofs to Engines 2 & 3
    enriched_subthemes: list[dict[str, Any]] = []
    for st in SUBTHEMES:
        item = dict(st)
        pinfo = discourse_map.get(st["discourse_pattern_id"], {})
        item["corpus_signal"] = {
            "pattern_id": st["discourse_pattern_id"],
            "total_window_matches": pinfo.get("total_window_matches", 0),
            "corpora_covered": pinfo.get("corpora_covered", 0),
            "top_excerpts": pinfo.get("top_excerpts", [])[:3],
        }
        item["primary_source_proofs"] = primary_proofs_map.get(st["id"], [])
        enriched_subthemes.append(item)

    total_micro = sum(len(s["micro_techniques"]) for s in enriched_subthemes)
    total_primary_proofs = sum(len(s["primary_source_proofs"]) for s in enriched_subthemes)
    primary_transcripts_count = adv_totals.get("primary_transcripts", 0)
    payload: dict[str, Any] = {
        "schema_version": "1.0",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "epistemic_status": "provisional",
        "epistemic_note": (
            "Unified 5-Engine Master Speaking Architecture synthesizing cognitive mechanisms, "
            "20 repeatable subthemes, 60 atomic micro-techniques, 6-arena cross-transfer matrices, "
            "15 multi-beat strategic playbooks, verbatim excerpts mined from 480 local transcripts "
            f"across 14 corpora, and {total_primary_proofs} primary-source verbatim exchanges wired "
            f"directly from {primary_transcripts_count} real primary-source transcripts spanning "
            "Oyez U.S. Supreme Court oral arguments, GovInfo U.S. Congressional oversight hearings, "
            "Commission on Presidential Debates formal debates, and Miller Center landmark speeches "
            "(analysis/adversarial-turn-analysis.json). All findings remain provisional until "
            "independent review, learner pilot, and blinded listener gates close."
        ),
        "summary": {
            "engines": len(ENGINES),
            "subthemes": len(enriched_subthemes),
            "micro_techniques": total_micro,
            "playbooks": len(PLAYBOOKS),
            "arenas": len(ARENAS),
            "primary_source_proofs_wired": total_primary_proofs,
        },
        "arenas": ARENAS,
        "engines": ENGINES,
        "subthemes": enriched_subthemes,
        "playbooks": PLAYBOOKS,
    }
    return payload


def _fmt_overlap(val: float | None) -> str:
    return f"{val * 100:.1f}%" if val is not None else "n/a"


def render_markdown(data: dict[str, Any]) -> str:
    lines: list[str] = [
        "# Unified 5-Engine Master Speaking, Interrogation & Persuasion Architecture",
        "",
        "> **Epistemic Status: `provisional`.** Built on top of the 27 concrete speaking moves in "
        "[transcript-backed-concrete-speaking-approaches.md](transcript-backed-concrete-speaking-approaches.md), "
        "grounded in verbatim discourse excerpts mined from 480 local transcripts (14 corpora), and wired "
        "with real primary-source verbatim exchanges from Oyez U.S. Supreme Court oral arguments and "
        "GovInfo U.S. Senate oversight hearings (`analysis/adversarial-turn-analysis.json`) across all 8 "
        "Engine 2 & Engine 3 subthemes. All structural claims remain provisional until independent review, "
        "learner pilot, and blinded listener outcome gates close.",
        "",
        "## Architecture Overview",
        "",
        f"- **Master Engines:** `{data['summary']['engines']}`",
        f"- **Repeatable Subthemes:** `{data['summary']['subthemes']}` (4 per engine)",
        f"- **Atomic Micro-Techniques:** `{data['summary']['micro_techniques']}` (3 per subtheme, with templates, delivery cues & failure modes)",
        f"- **End-to-End Strategic Playbooks:** `{data['summary']['playbooks']}` (3 per engine, each with 4 beats & a 90-second drill)",
        f"- **Cross-Arena Transfer Matrix:** `{data['summary']['arenas']}` arenas (Congressional Hearing, Courtroom Cross-Exam, Formal Debate, Motivational Keynote, Executive Q&A, Stand-up & Storytelling)",
        f"- **Primary-Source Verbatim Proofs Wired (Engines 2 & 3):** `{data['summary']['primary_source_proofs_wired']}` distinct exchanges (1 Oyez SCOTUS + 1 GovInfo U.S. Senate per subtheme)",
        "",
    ]

    subthemes_by_engine: dict[str, list[dict[str, Any]]] = {}
    for st in data["subthemes"]:
        subthemes_by_engine.setdefault(st["engine_id"], []).append(st)

    playbooks_by_engine: dict[str, list[dict[str, Any]]] = {}
    for pb in data["playbooks"]:
        playbooks_by_engine.setdefault(pb["engine_id"], []).append(pb)

    for eng in data["engines"]:
        lines.extend(
            [
                "---",
                f"## Engine {eng['number']}: {eng['name']} — *{eng['subtitle']}*",
                "",
                f"- **Core Psychological Mechanism:** {eng['core_mechanism']}",
                f"- **Primary Diagnostic Question:** {eng['primary_question']}",
                f"- **Failure Signature:** {eng['failure_signature']}",
                "",
                "### Repeatable Subthemes & Micro-Techniques",
                "",
            ]
        )
        for st in subthemes_by_engine.get(eng["id"], []):
            sig = st["corpus_signal"]
            lines.extend(
                [
                    f"#### {st['name']} (`{st['id']}`)",
                    f"- **Why it works:** {st['cognitive_mechanism']}",
                    f"- **Linguistic & Prosody Blueprint:** {st['linguistic_prosody_blueprint']}",
                    f"- **Counter-Move (Defense):** {st['counter_move']}",
                    f"- **Corpus Signal:** `{sig['total_window_matches']}` multi-turn matches across `{sig['corpora_covered']}/14` corpora | Linked Moves: `{st['linked_moves']}`",
                    "- **Micro-Techniques:**",
                ]
            )
            for mt in st["micro_techniques"]:
                lines.append(
                    f"  - **{mt['name']}:** *\"{mt['template']}\"* — **Cue:** {mt['delivery_cue']} | **Failure mode:** {mt['failure_mode']}"
                )
            lines.append("- **Cross-Arena Transfer:**")
            for arena in ARENAS:
                aid = arena["id"]
                lines.append(f"  - **{arena['label']}:** {st['cross_arena_transfer'].get(aid, '')}")
            if sig["top_excerpts"]:
                ex = sig["top_excerpts"][0]
                lines.append(
                    f"- **Verbatim Local Proof (`{ex['corpus']}` @ `{ex['start']}`):** \"{ex['excerpt']}\""
                )
            proofs = st.get("primary_source_proofs", [])
            if proofs:
                lines.append("- **Primary-Source Verbatim Proofs (SCOTUS & U.S. Senate):**")
                for pr in proofs:
                    arena_tag = "SCOTUS" if pr["arena"] == "courtroom_cross_exam" else "U.S. Senate"
                    ov_str = _fmt_overlap(pr.get("frame_lexical_overlap"))
                    rec_str = ", interruption recovery: `true`" if pr.get("interruption_recovery") else ""
                    lines.append(
                        f"  - **[{arena_tag} — {pr['title']}]** (`{pr['question_type']}` → `{pr['response_class']}`, "
                        f"frame: `{pr.get('frame_stance', 'unclassified')}`, overlap: `{ov_str}`{rec_str}):"
                    )
                    for tr in pr["turns"]:
                        ts = f" @ `{tr['start_seconds']}s`" if tr.get("start_seconds") is not None else ""
                        lines.append(f"    - **{tr['speaker']}{ts}:** \"{tr['text']}\"")
            lines.append("")

        lines.extend(["### End-to-End Strategic Playbooks", ""])
        for pb in playbooks_by_engine.get(eng["id"], []):
            lines.extend(
                [
                    f"#### {pb['name']} (`{pb['id']}`)",
                    f"- **When to deploy:** {pb['when_to_deploy']}",
                    f"- **Escape valves closed:** {pb['escape_valves_closed']}",
                    "- **Step-by-Step Beats:**",
                ]
            )
            for b in pb["beats"]:
                lines.append(
                    f"  - **{b['beat_label']}:** {b['action']} — *\"{b['example_line']}\"* *(Cue: {b['prosody_cue']})*"
                )
            lines.extend(
                [
                    f"- **Live Room Signal:** {pb['live_room_signals']}",
                    f"- **Counter / Recovery:** {pb['counter_strategy']}",
                    f"- **90-Second Drill:** {pb['drill_90s']}",
                    "",
                ]
            )

    return "\n".join(lines).rstrip() + "\n"


def main() -> None:
    payload = build_architecture()
    assert payload["summary"]["engines"] == 5
    assert payload["summary"]["subthemes"] == 20
    assert payload["summary"]["micro_techniques"] == 60
    assert payload["summary"]["playbooks"] == 15

    # Verify all 8 Engine 2 & Engine 3 subthemes have >= 2 distinct primary-source proofs (1 SCOTUS + 1 Senate)
    target_subthemes = [
        st for st in payload["subthemes"] if st["engine_id"] in PRIMARY_PROOF_ENGINES
    ]
    assert len(target_subthemes) == 8, f"Expected 8 Engine 2 & 3 subthemes, found {len(target_subthemes)}"
    seen_proof_sigs: set[tuple[str, str]] = set()
    for st in target_subthemes:
        proofs = st.get("primary_source_proofs", [])
        assert len(proofs) >= 2, f"Subtheme {st['id']} has only {len(proofs)} primary_source_proofs"
        arenas = {p["arena"] for p in proofs}
        assert "courtroom_cross_exam" in arenas, f"Subtheme {st['id']} missing SCOTUS proof"
        assert "congressional_hearing" in arenas, f"Subtheme {st['id']} missing Senate proof"
        for p in proofs:
            first_txt = p["turns"][0]["text"][:80] if p.get("turns") else ""
            sig = (p["source_id"], first_txt)
            assert sig not in seen_proof_sigs, f"Duplicate primary-source proof {sig} on {st['id']}"
            seen_proof_sigs.add(sig)
    assert payload["summary"]["primary_source_proofs_wired"] == len(seen_proof_sigs)

    OUT_JSON.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    OUT_MD.write_text(render_markdown(payload), encoding="utf-8")
    print(
        f"Built Unified 5-Engine Master Speaking Architecture: "
        f"{payload['summary']['engines']} engines, "
        f"{payload['summary']['subthemes']} subthemes, "
        f"{payload['summary']['micro_techniques']} micro-techniques, "
        f"{payload['summary']['playbooks']} playbooks, "
        f"{payload['summary']['primary_source_proofs_wired']} primary-source proofs wired -> "
        f"{OUT_JSON.relative_to(ROOT)} & {OUT_MD.relative_to(ROOT)}"
    )


if __name__ == "__main__":
    main()
