(function (root, factory) {
  const api = factory();
  if (typeof window !== "undefined") {
    window.WarRoomBriefEngine = api;
  }
  if (typeof module !== "undefined" && module.exports) {
    module.exports = api;
  }
})(typeof globalThis !== "undefined" ? globalThis : this, function () {
  "use strict";

  const CLAIM_BOUNDARY =
    "Provisional 1-page pre-event preparation brief (0/18 communication jobs promoted). Synthesizes local 585-transcript arena signatures and structural playbooks — not validated persuasion or outcome proof.";

  const EVENT_PROFILES = {
    executive_qa: {
      id: "executive_qa",
      label: "Executive & Board Q&A",
      arena_id: "executive_qa",
      wpm_band: "140–155 WPM (crisp executive)",
      opening_pause: "1.2–1.5s grounded silence before your first word",
      pause_cadence: "1 deliberate pause (>=0.6s) after the headline and after every hard number",
      acoustic_boundary: "Stay concise; avoid speeding up when interrupted or asked for a bottom-line number.",
      non_fit:
        "Do not use abrupt BLUF compression during open-ended relationship repair or exploratory brainstorming where premature closure shuts down trust.",
      opening_beat_templates: [
        {
          beat_number: 1,
          beat_name: "Headline / BLUF First",
          purpose: "Deliver the decision or recommendation in sentence one before any backstory.",
          script_template:
            "For {audience}: our core call on {topic_stakes} is clear — lead with the single recommendation in 15 words or fewer.",
          delivery_cue: "Drop pitch on the final word of sentence one; hold a 0.8s beat so the room absorbs the headline.",
        },
        {
          beat_number: 2,
          beat_name: "Concrete Record Anchor",
          purpose: "Pin the headline to one verifiable metric, date, or operating boundary.",
          script_template:
            "Ground {topic_stakes} with one exact number, owner, or milestone so skeptics debate the data rather than your framing.",
          delivery_cue: "Slow by ~10% on the metric itself; avoid hedging words ('basically', 'sort of', 'kind of').",
        },
        {
          beat_number: 3,
          beat_name: "Frame Lock & Decision Route",
          purpose: "Name the tradeoff explicitly and route the room to the next decision.",
          script_template:
            "Close the opening for {audience} by naming the two concrete options on the table and asking for alignment on the next gate.",
          delivery_cue: "Keep your final sentence under 16 words and invite the first question cleanly.",
        },
      ],
      expected_traps: [
        {
          trap_name: "Premature 'Yes/No' False Binary",
          attacker_pattern: "Demands a flat yes/no on a bundled question that hides an unstated tradeoff.",
          track_a_label: "Track A (Direct Headline)",
          track_a_script: "Give the narrowest honest answer in word one ('Yes on scope; no on the Q3 date').",
          track_b_label: "Track B (Boundary & Anchor)",
          track_b_script: "Separate the two variables immediately and anchor to the resource or timeline constraint for {topic_stakes}.",
          two_track_counter:
            "Answer the narrow binary in word one (Track A), then split the bundled premise into two clean variables anchored to {topic_stakes} (Track B).",
          linked_approach_num: 13,
        },
        {
          trap_name: "Scope Creep / Moving Goalposts",
          attacker_pattern: "Pivots from the main decision to an edge-case risk to stall commitment.",
          track_a_label: "Track A (Acknowledge Edge Case)",
          track_a_script: "Validate that the edge case matters without conceding the core recommendation.",
          track_b_label: "Track B (Return to Core Tradeoff)",
          track_b_script: "Place the edge case on a dated follow-up owner and route {audience} back to the primary decision on {topic_stakes}.",
          two_track_counter:
            "Acknowledge the edge case in one clause (Track A), assign it a concrete follow-up gate, and return {audience} to the core decision on {topic_stakes} (Track B).",
          linked_approach_num: 3,
        },
        {
          trap_name: "Gotcha Metric / Isolated Number",
          attacker_pattern: "Cites one negative data point out of context to imply systemic failure.",
          track_a_label: "Track A (Own the Exact Number)",
          track_a_script: "Confirm the exact number cleanly without defensiveness or filler.",
          track_b_label: "Track B (Denominator & Trend Reset)",
          track_b_script: "Supply the denominator, baseline trend, and corrective action already underway for {topic_stakes}.",
          two_track_counter:
            "Confirm the exact figure calmly (Track A), then supply the missing denominator and active remediation timeline for {topic_stakes} (Track B).",
          linked_approach_num: 6,
        },
      ],
    },

    congressional_hearing: {
      id: "congressional_hearing",
      label: "Congressional / Oversight Hearing",
      arena_id: "congressional_hearing",
      wpm_band: "125–140 WPM (measured record authority)",
      opening_pause: "1.5–2.0s deliberate silence after the questioner stops before speaking",
      pause_cadence: "1 pause (>=0.7s) after every statutory, budget, or record citation",
      acoustic_boundary: "Never race a 5-minute clock into breathless hedging; crisp 12–16 word sentences survive interruption.",
      non_fit:
        "Do not bring formal two-track oversight defensiveness into collaborative team check-ins where candor and shared exploration are expected.",
      opening_beat_templates: [
        {
          beat_number: 1,
          beat_name: "Record-Safe Direct Answer",
          purpose: "Establish composure and answer what you can verify on the record immediately.",
          script_template:
            "Address {audience} with a calm, direct 1-sentence position on {topic_stakes} that stands on its own if clipped.",
          delivery_cue: "Wait 1.5s after the microphone opens; keep volume steady and flat against hostility.",
        },
        {
          beat_number: 2,
          beat_name: "Statutory / Factual Record Anchor",
          purpose: "Cite the exact document, date, statute, or audit line that governs the issue.",
          script_template:
            "Anchor {topic_stakes} to one verifiable record citation so the transcript reflects facts rather than characterization.",
          delivery_cue: "Name the document or date cleanly; avoid qualifiers like 'I think' or 'probably'.",
        },
        {
          beat_number: 3,
          beat_name: "Scope Boundary & Follow-Up Offer",
          purpose: "Draw the line between what is confirmed today and what requires written follow-up.",
          script_template:
            "State clearly what is within your authority on {topic_stakes} and offer a dated written supplement for anything outside the record.",
          delivery_cue: "End on a downward inflection; do not fill silence after your boundary lands.",
        },
      ],
      expected_traps: [
        {
          trap_name: "Hostile 'Yes or No' Interruption",
          attacker_pattern: "Cuts you off mid-sentence demanding 'Yes or no — reclaiming my time!'",
          track_a_label: "Track A (Clean Record Word)",
          track_a_script: "State the narrow accurate answer ('No, Senator, that is not what the directive says').",
          track_b_label: "Track B (1-Sentence Context)",
          track_b_script: "Add one concise factual sentence anchored to the record on {topic_stakes} before yielding.",
          two_track_counter:
            "Deliver the narrow accurate answer in word one (Track A), followed by a single clipped-proof factual anchor on {topic_stakes} (Track B).",
          linked_approach_num: 13,
        },
        {
          trap_name: "Loaded Premise / Guilt-by-Label",
          attacker_pattern: "Embeds a hostile conclusion inside the question ('Why did you cover up X?').",
          track_a_label: "Track A (Reject the Label Calmly)",
          track_a_script: "Respectfully reject the premise without repeating the hostile label verbatim.",
          track_b_label: "Track B (State Verified Sequence)",
          track_b_script: "Walk {audience} through the two dated steps actually taken on {topic_stakes}.",
          two_track_counter:
            "Decline the loaded characterization calmly without echoing it (Track A), and state the verified chronology for {topic_stakes} (Track B).",
          linked_approach_num: 13,
        },
        {
          trap_name: "Speculation / Out-of-Scope Trap",
          attacker_pattern: "Pushes you to speculate on another agency's motives or unverified figures.",
          track_a_label: "Track A (Jurisdiction Boundary)",
          track_a_script: "Name cleanly what you can attest to personally versus what sits outside your remit.",
          track_b_label: "Track B (Written Record Offer)",
          track_b_script: "Commit to providing the exact verified figure on {topic_stakes} in writing for the committee record.",
          two_track_counter:
            "Hold the exact jurisdiction boundary without guessing (Track A), and commit to a dated written record submission on {topic_stakes} (Track B).",
          linked_approach_num: 14,
        },
      ],
    },

    courtroom_cross_exam: {
      id: "courtroom_cross_exam",
      label: "Courtroom Cross-Exam & Oral Argument",
      arena_id: "courtroom_cross_exam",
      wpm_band: "130–145 WPM (disciplined appellate cadence)",
      opening_pause: "1.0–1.5s pause to parse the exact question before answering",
      pause_cadence: "1 crisp beat (0.5–0.8s) after stating the governing rule or precedent",
      acoustic_boundary: "Never talk over the bench; stop immediately on interruption and resume with the single governing distinction.",
      non_fit:
        "Do not deploy bright-line doctrinal refusal in collaborative discovery or mediation where flexible trade-space is the goal.",
      opening_beat_templates: [
        {
          beat_number: 1,
          beat_name: "Direct Word-One Answer",
          purpose: "Answer the bench's exact question in word one ('Yes', 'No', or 'Two distinct rules').",
          script_template:
            "Open for {audience} by answering the threshold question on {topic_stakes} in the very first breath.",
          delivery_cue: "No throat-clearing ('Well, Your Honor, I think...'); hit the answer word first.",
        },
        {
          beat_number: 2,
          beat_name: "Governing Rule & Precedent Anchor",
          purpose: "Tie your answer immediately to text, structure, or settled precedent.",
          script_template:
            "Connect your position on {topic_stakes} to the controlling text or precedent in one clean sentence.",
          delivery_cue: "Name the authority cleanly; let the citation carry the weight.",
        },
        {
          beat_number: 3,
          beat_name: "Limiting Principle / Edge-Case Guard",
          purpose: "Pre-empt the slippery slope by stating where your rule stops.",
          script_template:
            "Tell {audience} the exact boundary where your rule on {topic_stakes} stops so the extreme hypothetical cannot break it.",
          delivery_cue: "Slow down on the limiting clause; make it easy to quote back.",
        },
      ],
      expected_traps: [
        {
          trap_name: "Extreme Edge-Case Hypothetical",
          attacker_pattern: "Constructs a worst-case scenario to force your rule to look absurd.",
          track_a_label: "Track A (Direct Answer)",
          track_a_script: "Answer the hypothetical directly without dodging or fighting the facts.",
          track_b_label: "Track B (Limiting Principle)",
          track_b_script: "Explain the constitutional, statutory, or practical safeguard that contains {topic_stakes}.",
          two_track_counter:
            "Accept the hypothetical's facts and answer directly (Track A), then anchor the boundary to the controlling safeguard on {topic_stakes} (Track B).",
          linked_approach_num: 13,
        },
        {
          trap_name: "Concession-into-Collapse",
          attacker_pattern: "Extracts a small factual concession and argues it proves their entire theory.",
          track_a_label: "Track A (Narrow Concession)",
          track_a_script: "Concede only the narrow factual point explicitly.",
          track_b_label: "Track B (Distinction Lock)",
          track_b_script: "Draw the bright line separating that concession from the governing standard in {topic_stakes}.",
          two_track_counter:
            "Concede the narrow fact cleanly (Track A), then immediately lock the distinction that preserves your rule on {topic_stakes} (Track B).",
          linked_approach_num: 14,
        },
        {
          trap_name: "Premature Policy Pivot",
          attacker_pattern: "Invites you to argue outcomes when the bench is testing textual or procedural authority.",
          track_a_label: "Track A (Textual Anchor)",
          track_a_script: "Return first to the controlling rule or standard.",
          track_b_label: "Track B (Practical Workability)",
          track_b_script: "Show in one concrete sentence why that rule also works cleanly in practice for {topic_stakes}.",
          two_track_counter:
            "Lead with the controlling rule (Track A), then reinforce it with a 1-sentence practical workability check for {topic_stakes} (Track B).",
          linked_approach_num: 3,
        },
      ],
    },

    formal_debate: {
      id: "formal_debate",
      label: "Formal / Live Debate",
      arena_id: "formal_debate",
      wpm_band: "135–150 WPM (punchy contrast cadence)",
      opening_pause: "1.0s calm reset before rebutting so you look composed, not rattled",
      pause_cadence: "1 beat (0.6s) right before your contrast pivot ('Here is the difference...')",
      acoustic_boundary: "Protect clarity over speed; short 10–15 word contrast sentences land harder than rushed lists.",
      non_fit:
        "Do not use adversarial contrast pivots in low-conflict team coaching or consensus workshops where polarizing framing creates unnecessary friction.",
      opening_beat_templates: [
        {
          beat_number: 1,
          beat_name: "Crisp Frame Contrast",
          purpose: "Define the real choice for the audience in one sharp 'Not X — Y' contrast.",
          script_template:
            "Tell {audience} the real choice on {topic_stakes} is not the opponent's strawman, but one concrete test.",
          delivery_cue: "Pause 0.6s between the rejected frame and your proposed frame.",
        },
        {
          beat_number: 2,
          beat_name: "Concrete Proof Point",
          purpose: "Anchor the frame in one undeniable fact, timeline, or lived consequence.",
          script_template:
            "Back your contrast on {topic_stakes} with one specific number or verifiable example the opponent cannot wave away.",
          delivery_cue: "Deliver the proof point in plain everyday words; drop jargon.",
        },
        {
          beat_number: 3,
          beat_name: "Audience-Stakes Close",
          purpose: "Translate the clash into what changes for the listener tomorrow.",
          script_template:
            "Tie {topic_stakes} directly back to what {audience} actually cares about and what happens next.",
          delivery_cue: "Slow down on the final 8 words so the closing line lands cleanly.",
        },
      ],
      expected_traps: [
        {
          trap_name: "Gish Gallop / Multi-Claim Flood",
          attacker_pattern: "Throws 4–5 rapid claims to force you to spend your whole turn playing defense.",
          track_a_label: "Track A (Name the Pattern)",
          track_a_script: "Briefly flag the flood without chasing every minor claim.",
          track_b_label: "Track B (Pin the One Load-Bearing Fact)",
          track_b_script: "Disprove the single load-bearing premise on {topic_stakes} and pivot back to your core frame.",
          two_track_counter:
            "Refuse to chase all five claims (Track A); dismantle the single load-bearing premise on {topic_stakes} and reclaim the frame (Track B).",
          linked_approach_num: 13,
        },
        {
          trap_name: "Personal Bait / Tone Trap",
          attacker_pattern: "Uses a personal jab to pull you off message and into visible frustration.",
          track_a_label: "Track A (Composed Deflection)",
          track_a_script: "Absorb the jab with a 1-second pause and a calm one-line dismissal.",
          track_b_label: "Track B (Return to Audience Stakes)",
          track_b_script: "Redirect immediately to what {audience} needs answered on {topic_stakes}.",
          two_track_counter:
            "Hold a 1-second calm pause to neutralize the bait (Track A), then pivot straight back to {audience}'s stakes on {topic_stakes} (Track B).",
          linked_approach_num: 18,
        },
        {
          trap_name: "Cherry-Picked Past Quote",
          attacker_pattern: "Reads an old line out of context to claim contradiction.",
          track_a_label: "Track A (Own the Context)",
          track_a_script: "Acknowledge the exact context or changed facts in one sentence.",
          track_b_label: "Track B (Current Record Standard)",
          track_b_script: "State the consistent principle and current verified plan for {topic_stakes}.",
          two_track_counter:
            "Clarify the exact context in one sentence without hedging (Track A), then anchor {audience} on today's verified plan for {topic_stakes} (Track B).",
          linked_approach_num: 6,
        },
      ],
    },

    motivational_keynote: {
      id: "motivational_keynote",
      label: "Keynote & Landmark Speech",
      arena_id: "motivational_keynote",
      wpm_band: "120–138 WPM (resonant keynote cadence)",
      opening_pause: "2.0s deliberate stage silence while making eye contact before the first word",
      pause_cadence: "1.0–1.5s pause after every core contrast, rhythmic triad, or story turn",
      acoustic_boundary: "Leave real air around your key lines; rushing a keynote flattens emotional contrast.",
      non_fit:
        "Do not use elevated keynote rhetoric in a terse crisis briefing or technical post-mortem where concrete facts and owners must come first.",
      opening_beat_templates: [
        {
          beat_number: 1,
          beat_name: "Concrete Scene / Shared Reality",
          purpose: "Open inside a vivid moment or undeniable shared fact — never 'Thank you for having me.'",
          script_template:
            "Put {audience} inside one concrete moment that makes {topic_stakes} immediately felt.",
          delivery_cue: "Hold 2 seconds of silence, then deliver the opening scene at a calm 125 WPM.",
        },
        {
          beat_number: 2,
          beat_name: "Tension & Core Thesis",
          purpose: "Name the gap between what is and what could be in one memorable line.",
          script_template:
            "State the central tension of {topic_stakes} using a short, repeatable contrast that {audience} can quote later.",
          delivery_cue: "Use a crisp 0.8s pause right before the turn word ('but', 'yet', 'instead').",
        },
        {
          beat_number: 3,
          beat_name: "Proof Anchor & Forward Call",
          purpose: "Ground the elevation in real evidence and one concrete next step.",
          script_template:
            "Back the vision for {topic_stakes} with one real proof point and name the exact action you want from {audience}.",
          delivery_cue: "Land the final sentence with steady volume and a clean stop.",
        },
      ],
      expected_traps: [
        {
          trap_name: "Abstract Platitude Drift",
          attacker_pattern: "Audience tunes out if big claims arrive without a concrete scene or number.",
          track_a_label: "Track A (Concrete Detail First)",
          track_a_script: "Replace any abstract noun with a specific place, person, or date.",
          track_b_label: "Track B (Elevate to Shared Meaning)",
          track_b_script: "Only after the concrete detail lands, widen the lens to what {topic_stakes} means for {audience}.",
          two_track_counter:
            "Anchor every big claim in a concrete scene or number first (Track A), then widen to shared meaning on {topic_stakes} (Track B).",
          linked_approach_num: 1,
        },
        {
          trap_name: "Skeptical Room / Cynicism",
          attacker_pattern: "Listeners resist inspirational tone if you ignore the obvious obstacle.",
          track_a_label: "Track A (Name the Hard Truth)",
          track_a_script: "Voice the room's toughest objection honestly before they do.",
          track_b_label: "Track B (Show the Credible Path)",
          track_b_script: "Follow immediately with one concrete proof that progress on {topic_stakes} is achievable.",
          two_track_counter:
            "Name the room's real objection candidly (Track A), then pair it with one grounded proof of movement on {topic_stakes} (Track B).",
          linked_approach_num: 14,
        },
        {
          trap_name: "Weak / Trailing Ending",
          attacker_pattern: "Momentum evaporates when a speaker trails off with 'So yeah, that's all I have.'",
          track_a_label: "Track A (Callback Line)",
          track_a_script: "Echo the opening image or thesis in one tight 10-word sentence.",
          track_b_label: "Track B (Clean Stop + Silence)",
          track_b_script: "Deliver the final call on {topic_stakes}, stop cleanly, and hold 2 seconds of silence.",
          two_track_counter:
            "Callback to your opening frame in <=12 words (Track A), then stop cleanly on your closing call for {topic_stakes} (Track B).",
          linked_approach_num: 8,
        },
      ],
    },

    interview_panel: {
      id: "interview_panel",
      label: "Media / High-Stakes Interview Panel",
      arena_id: "executive_qa",
      wpm_band: "135–150 WPM (conversational authority)",
      opening_pause: "1.0s composed breath before answering tough or rapid-fire questions",
      pause_cadence: "0.6s pause after every quotable headline so it stays clip-clean",
      acoustic_boundary: "Keep answers to 30–45 seconds; long windups invite interruption and dilute your main line.",
      non_fit:
        "Do not use tight media bridging in intimate 1-on-1 feedback conversations where rigid message discipline feels evasive.",
      opening_beat_templates: [
        {
          beat_number: 1,
          beat_name: "Quotable 1-Sentence Takeaway",
          purpose: "Give the interviewer and audience a clear headline in the first 10 seconds.",
          script_template:
            "Answer the core question for {audience} on {topic_stakes} in one plain-English sentence.",
          delivery_cue: "Treat sentence one as the standalone quote; keep it under 18 words.",
        },
        {
          beat_number: 2,
          beat_name: "Concrete Example / Proof",
          purpose: "Illustrate the takeaway with one real example or verified figure.",
          script_template:
            "Support your headline on {topic_stakes} with one crisp real-world example or metric.",
          delivery_cue: "Use everyday words; translate internal acronyms immediately.",
        },
        {
          beat_number: 3,
          beat_name: "Forward Bridge",
          purpose: "Close on what matters next so you stay ahead of the follow-up.",
          script_template:
            "Bridge cleanly to the next milestone on {topic_stakes} that {audience} should watch.",
          delivery_cue: "Stop cleanly once the bridge lands; avoid rambling into unforced errors.",
        },
      ],
      expected_traps: [
        {
          trap_name: "Leading / Gotcha Question",
          attacker_pattern: "Frames a rumor or negative headline as an established fact.",
          track_a_label: "Track A (Calm Correction)",
          track_a_script: "Correct the factual premise plainly without repeating the rumor verbatim.",
          track_b_label: "Track B (Verified Bridge)",
          track_b_script: "Bridge immediately to the verified reality and user impact of {topic_stakes}.",
          two_track_counter:
            "Correct the false premise in one calm clause without echoing the rumor (Track A), then bridge to verified facts on {topic_stakes} (Track B).",
          linked_approach_num: 13,
        },
        {
          trap_name: "Dead-Air Silence Trap",
          attacker_pattern: "Interviewer stays silent after your answer hoping you will over-explain and slip.",
          track_a_label: "Track A (Finish the Sentence)",
          track_a_script: "Land your headline and proof point cleanly in 35 seconds.",
          track_b_label: "Track B (Hold the Silence)",
          track_b_script: "Stop speaking and hold comfortable eye contact instead of improvising extra caveats on {topic_stakes}.",
          two_track_counter:
            "Deliver your planned headline + proof (Track A), then hold silence confidently rather than over-explaining {topic_stakes} (Track B).",
          linked_approach_num: 3,
        },
        {
          trap_name: "Hypothetical / 'What If' Bait",
          attacker_pattern: "Pushes you to comment on unannounced plans or worst-case rumors.",
          track_a_label: "Track A (Decline Speculation)",
          track_a_script: "State plainly that you do not speculate on hypotheticals.",
          track_b_label: "Track B (Anchor to Today's Facts)",
          track_b_script: "Pivot straight to what is confirmed and active today for {topic_stakes}.",
          two_track_counter:
            "Decline the hypothetical cleanly in one line (Track A), and anchor {audience} in what is verified today on {topic_stakes} (Track B).",
          linked_approach_num: 14,
        },
      ],
    },

    negotiation_deal_closing: {
      id: "negotiation_deal_closing",
      label: "Negotiation & Deal Closing",
      arena_id: "executive_qa",
      wpm_band: "130–145 WPM (calm, unhurried anchor cadence)",
      opening_pause: "1.5–2.0s grounded silence before stating your number or counter",
      pause_cadence: "Hold 2.0–3.0s of full silence immediately after stating an offer or boundary",
      acoustic_boundary: "Do not talk past your own offer; rushing to fill silence signals you are willing to bid against yourself.",
      non_fit:
        "Do not use hard price-anchoring or walk-away pressure in routine collaborative planning with teammates where shared trust matters more than squeezing a single term.",
      opening_beat_templates: [
        {
          beat_number: 1,
          beat_name: "Shared Goal & Constraint Label",
          purpose: "Show {audience} you understand their side before naming your number.",
          script_template:
            "Open with {audience} by naming the shared goal on {topic_stakes} and labeling their main constraint in plain words.",
          delivery_cue: "Warm, steady tone; pause 1 second after the label so they can confirm or correct it.",
        },
        {
          beat_number: 2,
          beat_name: "Value-Backed Anchor + Silence",
          purpose: "State one concrete number tied to verified value, then stop talking.",
          script_template:
            "Present your anchor on {topic_stakes} tied to one measurable result, then stop cleanly without adding apologies or filler.",
          delivery_cue: "Drop pitch on the number and hold 2–3 seconds of calm silence.",
        },
        {
          beat_number: 3,
          beat_name: "Collaborative 'How' & Walk-Away Boundary",
          purpose: "Invite problem-solving without hiding your bottom line.",
          script_template:
            "Ask {audience} how both sides can bridge any gap on {topic_stakes} through terms, timing, or milestones while keeping your boundary clear.",
          delivery_cue: "Keep your voice curious, not confrontational, when asking 'How can we make that work?'",
        },
      ],
      expected_traps: [
        {
          trap_name: "Lowball Anchor / 'Budget Is Frozen'",
          attacker_pattern: "Opens far below market or claims policy leaves zero room to move.",
          track_a_label: "Track A (Label the Constraint)",
          track_a_script: "Acknowledge the budget squeeze calmly without accepting the lowball number as fair.",
          track_b_label: "Track B (Turn 'No' Into 'How')",
          track_b_script: "Ask how {audience} can bridge {topic_stakes} via scope, milestone review, or non-cash terms.",
          two_track_counter:
            "Label their budget constraint calmly (Track A), then ask a calibrated 'how' question to expand the deal levers on {topic_stakes} (Track B).",
          linked_approach_num: 3,
        },
        {
          trap_name: "False Urgency / Exploding Deadline",
          attacker_pattern: "Demands you sign today or lose the deal so you skip checking the terms.",
          track_a_label: "Track A (Slow the Clock)",
          track_a_script: "Name the rush calmly and refuse to sign blind.",
          track_b_label: "Track B (Exact Review Gate)",
          track_b_script: "Offer a concrete 24-hour decision window once the written terms for {topic_stakes} are clear.",
          two_track_counter:
            "Decline artificial urgency calmly (Track A), and propose a specific short review deadline to close {topic_stakes} cleanly (Track B).",
          linked_approach_num: 14,
        },
        {
          trap_name: "Awkward Silence / Flinch Test",
          attacker_pattern: "Stares silently after your offer hoping you will discount yourself.",
          track_a_label: "Track A (Hold the Offer)",
          track_a_script: "State your number once and stop talking.",
          track_b_label: "Track B (Curiosity Prompt)",
          track_b_script: "If silence stretches past 5 seconds, ask calmly what part of {topic_stakes} feels hardest for {audience} to support.",
          two_track_counter:
            "Hold your anchor without bidding against yourself (Track A), then ask one calm diagnostic question about {topic_stakes} (Track B).",
          linked_approach_num: 12,
        },
      ],
    },

    crisis_conflict_1on1: {
      id: "crisis_conflict_1on1",
      label: "Crisis, Conflict & Hard 1-on-1",
      arena_id: "congressional_hearing",
      wpm_band: "120–135 WPM (low-heat, grounded cadence)",
      opening_pause: "1.5s slow breath before responding to anger or blame",
      pause_cadence: "1.0s pause after owning a fact or setting a boundary so heat drops",
      acoustic_boundary: "Lower your speed and volume slightly when the other person escalates; matching volume fuels the fire.",
      non_fit:
        "Do not use clinical crisis de-escalation scripts during celebratory wins or casual team brainstorming where warmth and spontaneity build energy.",
      opening_beat_templates: [
        {
          beat_number: 1,
          beat_name: "Hard News Plainly, Zero Spin",
          purpose: "Deliver the real headline in sentence one without burying it in excuses.",
          script_template:
            "Tell {audience} the plain truth about {topic_stakes} in one clear sentence before explaining context.",
          delivery_cue: "Slow down to ~125 WPM; avoid softening phrases like 'unfortunately' or 'mistakes were made.'",
        },
        {
          beat_number: 2,
          beat_name: "Direct Ownership & Impact Check",
          purpose: "Name what broke and acknowledge how it hit the other person.",
          script_template:
            "State clearly what went wrong on {topic_stakes}, own your part directly, and name the real impact on {audience}.",
          delivery_cue: "Pause 1 second after owning the miss so they know you are not rushing past it.",
        },
        {
          beat_number: 3,
          beat_name: "Concrete Fix & Verification Gate",
          purpose: "Replace vague promises with one dated action they can verify.",
          script_template:
            "Close by naming the exact next fix for {topic_stakes}, who owns it, and the date {audience} will see proof.",
          delivery_cue: "End on a steady downward tone; invite their reaction without getting defensive.",
        },
      ],
      expected_traps: [
        {
          trap_name: "Volume Escalation / Personal Attack",
          attacker_pattern: "Raises voice or attacks your character instead of the problem.",
          track_a_label: "Track A (De-Escalate + Boundary)",
          track_a_script: "Acknowledge the frustration while calmly holding a line against personal insults.",
          track_b_label: "Track B (Return to Actionable Fix)",
          track_b_script: "Redirect {audience} to the concrete fix and timeline for {topic_stakes}.",
          two_track_counter:
            "Hold a calm boundary against personal attacks without matching their heat (Track A), then steer {audience} back to fixing {topic_stakes} (Track B).",
          linked_approach_num: 13,
        },
        {
          trap_name: "Blame Loop / Relitigating History",
          attacker_pattern: "Keeps circling back to old grievances to block any forward plan.",
          track_a_label: "Track A (Validate Once Plainly)",
          track_a_script: "Confirm the past miss directly so they do not feel unheard.",
          track_b_label: "Track B (Pivot to Next Gate)",
          track_b_script: "Ask what concrete check-in on {topic_stakes} would let {audience} judge progress by facts.",
          two_track_counter:
            "Own the past miss once without spin (Track A), then anchor {audience} on a verifiable check-in for {topic_stakes} (Track B).",
          linked_approach_num: 14,
        },
        {
          trap_name: "Premature 'Promise It Will Never Happen Again'",
          attacker_pattern: "Pushes you into an absolute guarantee that will destroy trust if anything slips.",
          track_a_label: "Track A (Refuse Fake Guarantees)",
          track_a_script: "Decline to make an empty 100% promise.",
          track_b_label: "Track B (Name the Safeguard)",
          track_b_script: "Explain the specific structural guardrail and monitoring alert now protecting {topic_stakes}.",
          two_track_counter:
            "Refuse to offer a fake guarantee (Track A), and name the exact safeguard now guarding {topic_stakes} (Track B).",
          linked_approach_num: 6,
        },
      ],
    },

    interview_fundraising_qa: {
      id: "interview_fundraising_qa",
      label: "Interviews & Investor Q&A",
      arena_id: "executive_qa",
      wpm_band: "140–155 WPM (sharp, proof-first cadence)",
      opening_pause: "1.0s calm beat before answering a tough stress-test question",
      pause_cadence: "0.6s pause after your 1-sentence headline and after your key metric",
      acoustic_boundary: "Keep answers to 30–45 seconds; over-talking after a good proof point invites nitpicking.",
      non_fit:
        "Do not use crisp investor pitch compression during deep peer design reviews where showing messy work-in-progress builds better solutions.",
      opening_beat_templates: [
        {
          beat_number: 1,
          beat_name: "30-Second Sharp Positioning",
          purpose: "Tell {audience} what problem you solve, for whom, and what changed—in plain words.",
          script_template:
            "Give {audience} a 1-sentence plain-English headline on {topic_stakes} with zero buzzwords.",
          delivery_cue: "Land sentence one under 18 words; pause 0.6s so it registers.",
        },
        {
          beat_number: 2,
          beat_name: "Hard Proof With Denominator",
          purpose: "Anchor the claim in one verified number, baseline, and timeframe.",
          script_template:
            "Back {topic_stakes} with one exact result including baseline, sample size, and timeframe.",
          delivery_cue: "Slow slightly on the numbers so {audience} can write them down.",
        },
        {
          beat_number: 3,
          beat_name: "Risk Awareness & Next Milestone",
          purpose: "Show maturity by naming the real risk and the next 90-day test.",
          script_template:
            "Name the top risk on {topic_stakes} honestly and tell {audience} the exact milestone that proves it out.",
          delivery_cue: "Stop cleanly once the milestone lands; leave space for their follow-up.",
        },
      ],
      expected_traps: [
        {
          trap_name: "The 'Why Won't BigCo Kill You?' Stress Test",
          attacker_pattern: "Tests whether your advantage is real or just a feature an incumbent can copy.",
          track_a_label: "Track A (Concede the Feature Risk)",
          track_a_script: "Agree plainly that a single feature is never a moat.",
          track_b_label: "Track B (Pin the Hard-to-Copy Edge)",
          track_b_script: "Point to the specific workflow lock, distribution proof, or execution speed you already have on {topic_stakes}.",
          two_track_counter:
            "Agree that features alone are copyable (Track A), then show the concrete execution or distribution proof protecting {topic_stakes} (Track B).",
          linked_approach_num: 6,
        },
        {
          trap_name: "Past Miss / Failure Probe",
          attacker_pattern: "Digs into a missed target or failed project to see if you spin or own it.",
          track_a_label: "Track A (Clean 1-Sentence Ownership)",
          track_a_script: "State what went wrong and your exact role in one plain sentence.",
          track_b_label: "Track B (System Change Proof)",
          track_b_script: "Name the concrete habit or system you changed afterward and how it shows up in {topic_stakes}.",
          two_track_counter:
            "Own the miss plainly without blaming others (Track A), then show the specific safeguard that improved {topic_stakes} (Track B).",
          linked_approach_num: 14,
        },
        {
          trap_name: "Vanity Metric / Denominator Trap",
          attacker_pattern: "Challenges a headline percentage by asking for churn, CAC, or retention cohort.",
          track_a_label: "Track A (Give Exact Baseline)",
          track_a_script: "Supply the denominator and timeframe immediately, or say 'I don't have the split here.'",
          track_b_label: "Track B (Connect to Unit Health)",
          track_b_script: "Tie the verified cohort number back to why {topic_stakes} scales sustainably.",
          two_track_counter:
            "Give the exact denominator without guessing (Track A), then tie it to unit health for {topic_stakes} (Track B).",
          linked_approach_num: 3,
        },
      ],
    },

    panel_facilitation_impromptu: {
      id: "panel_facilitation_impromptu",
      label: "Panels & Impromptu Speaking",
      arena_id: "formal_debate",
      wpm_band: "145–160 WPM (crisp, energetic room cadence)",
      opening_pause: "0.8–1.0s calm breath to pick your 1-sentence headline before speaking",
      pause_cadence: "0.5s beat between your headline, your example, and your clean handoff",
      acoustic_boundary: "Keep each turn to 25–40 seconds; hogging the mic loses the room faster than a short answer.",
      non_fit:
        "Do not use rapid 30-second panel handoffs when you are the sole speaker delivering a deep technical walkthrough that requires step-by-step buildup.",
      opening_beat_templates: [
        {
          beat_number: 1,
          beat_name: "Beat 1 · One-Sentence Point",
          purpose: "Claim the floor with one clear headline the room can follow instantly.",
          script_template:
            "Open for {audience} with a single clear take on {topic_stakes} in 15 words or fewer.",
          delivery_cue: "Sit forward, make eye contact with the moderator, and drop pitch on your headline.",
        },
        {
          beat_number: 2,
          beat_name: "Beat 2 · One Concrete Example",
          purpose: "Make the point real in 15 seconds with one specific story or number.",
          script_template:
            "Back your point on {topic_stakes} with one short, vivid example from real work.",
          delivery_cue: "Skip long backstory; start right at the turning point.",
        },
        {
          beat_number: 3,
          beat_name: "Beat 3 · Clean Landing & Pass",
          purpose: "End cleanly and invite another voice so you look generous and sharp.",
          script_template:
            "Summarize the takeaway on {topic_stakes} in one short line and hand the floor cleanly back to {audience} or the panel.",
          delivery_cue: "Stop cleanly; never trail off with 'so yeah, that's my thought.'",
        },
      ],
      expected_traps: [
        {
          trap_name: "Airtime Hog / Rapid Cross-Talk",
          attacker_pattern: "Another panelist talks over the room, leaving you no natural gap.",
          track_a_label: "Track A (Bridge-In Entry)",
          track_a_script: "Build on one phrase they just used ('To build on that exact point...') to step in cleanly.",
          track_b_label: "Track B (Crisp 20-Second Contrast)",
          track_b_script: "Deliver one tight contrast on {topic_stakes} and pass the mic back.",
          two_track_counter:
            "Enter by echoing one phrase cleanly (Track A), then deliver a tight 20-second contrast on {topic_stakes} (Track B).",
          linked_approach_num: 3,
        },
        {
          trap_name: "Sudden Cold-Call / Mind Goes Blank",
          attacker_pattern: "Moderator puts you on the spot with a surprise question and zero prep.",
          track_a_label: "Track A (Buy 2 Seconds Cleanly)",
          track_a_script: "Pause 1 second and frame the question ('That comes down to one real tradeoff...').",
          track_b_label: "Track B (3-Beat Bridge)",
          track_b_script: "Give one point, one example, and one takeaway on {topic_stakes}—then stop.",
          two_track_counter:
            "Use a 1-second breath and a clean framing stem to steady your thoughts (Track A), then run the 3-beat bridge on {topic_stakes} (Track B).",
          linked_approach_num: 1,
        },
        {
          trap_name: "Moderator Time-Cut ('15 Seconds Left!')",
          attacker_pattern: "Cuts your turn short right before you reach your conclusion.",
          track_a_label: "Track A (Skip to Headline)",
          track_a_script: "Drop the remaining middle bullets immediately without apologizing.",
          track_b_label: "Track B (One-Line Takeaway)",
          track_b_script: "Land the single most useful takeaway for {audience} on {topic_stakes} in 12 words.",
          two_track_counter:
            "Drop the middle bullets without fluster (Track A), and land your 12-word takeaway on {topic_stakes} cleanly (Track B).",
          linked_approach_num: 8,
        },
      ],
    },

    sales_discovery_objections: {
      id: "sales_discovery_objections",
      label: "Sales Discovery & Objection Handling",
      arena_id: "executive_qa",
      wpm_band: "125–145 WPM (calm, curious discovery pace; slow down when naming price or risk)",
      opening_pause: "1.0–1.5s pause after every diagnostic question so the buyer fills the silence with real pain",
      pause_cadence: "1.5s full stop after asking 'what happens if nothing changes?' — never answer your own question",
      acoustic_boundary: "Keep your voice level and unhurried; rushing after a price objection signals desperation, not value.",
      non_fit:
        "Do not run long multi-question discovery scripts when a buyer has already signed off on scope and only needs a 2-minute procurement confirmation.",
      opening_beat_templates: [
        {
          beat_number: 1,
          beat_name: "Beat 1 · Upfront Agenda & Safe Exit",
          purpose: "Lower buyer guard in 15 seconds by making it safe to say no.",
          script_template:
            "Open with {audience} by stating a 20-minute agenda on {topic_stakes} and saying it is completely fine if we decide today is not a fit.",
          delivery_cue: "Warm, even tone; downward pitch on 'not a fit' so it sounds genuine.",
        },
        {
          beat_number: 2,
          beat_name: "Beat 2 · Diagnose Cost of Inaction Before Pitching",
          purpose: "Let the buyer quantify the real leak before you show a single slide.",
          script_template:
            "Ask {audience} where {topic_stakes} currently costs their team time, money, or missed targets—and stay quiet for 2 full seconds while they think.",
          delivery_cue: "Ask one short question at a time; never stack three questions in one breath.",
        },
        {
          beat_number: 3,
          beat_name: "Beat 3 · Co-Create One Measurable Next Step",
          purpose: "Anchor urgency in their timeline, not your end-of-quarter quota.",
          script_template:
            "Summarize the exact leak {audience} named on {topic_stakes} and propose one small, dated verification step they control.",
          delivery_cue: "Pause cleanly after the proposal and let them react first.",
        },
      ],
      expected_traps: [
        {
          trap_name: "Brush-Off ('Just Send Me an Email')",
          attacker_pattern: "Tries to end the conversation politely without revealing whether real pain exists.",
          track_a_label: "Track A (Agree + Make Saying No Safe)",
          track_a_script: "Agree immediately to send a short note instead of pushing harder.",
          track_b_label: "Track B (One-Line Diagnostic Filter)",
          track_b_script: "Ask one plain question so the email actually fits {topic_stakes}: 'So I don't spam you, is this a priority this quarter or should I close the loop?'",
          two_track_counter:
            "Agree to send a brief note without pushiness (Track A), then ask one clean filter question about {topic_stakes} (Track B).",
          linked_approach_num: 13,
        },
        {
          trap_name: "Price Shock ('You're Way Too Expensive')",
          attacker_pattern: "Anchors on sticker price before comparing it to the cost of keeping the broken workflow.",
          track_a_label: "Track A (Label Without Discounting)",
          track_a_script: "Acknowledge the sticker shock calmly ('It sounds like the upfront number feels steep next to your current tool').",
          track_b_label: "Track B (Re-Anchor on Cost of Inaction)",
          track_b_script: "Compare the fee directly to the measurable leak {audience} named on {topic_stakes} and offer a small pilot gate.",
          two_track_counter:
            "Label the price concern without reflexively discounting (Track A), then compare it to the ongoing cost of {topic_stakes} (Track B).",
          linked_approach_num: 6,
        },
        {
          trap_name: "Status-Quo Shield ('We Already Have a Vendor')",
          attacker_pattern: "Uses existing contract inertia to shut down evaluation.",
          track_a_label: "Track A (Respect the Current Setup)",
          track_a_script: "Credit what their current vendor already handles well—never trash a competitor.",
          track_b_label: "Track B (Isolate One Unsolved Gap)",
          track_b_script: "Ask what one edge case around {topic_stakes} still forces manual workarounds today.",
          two_track_counter:
            "Respect their current vendor cleanly (Track A), then ask about the one gap still causing manual work on {topic_stakes} (Track B).",
          linked_approach_num: 3,
        },
      ],
    },

    tech_to_exec_translation: {
      id: "tech_to_exec_translation",
      label: "Tech-to-Exec & Data Reviews",
      arena_id: "executive_qa",
      wpm_band: "130–145 WPM (measured executive brief; slow down on risk thresholds and options)",
      opening_pause: "1.0s breath before delivering the 1-sentence business decision in plain words",
      pause_cadence: "0.8–1.0s beat between the decision headline, the cost of waiting, and the 3-option menu",
      acoustic_boundary: "Keep acoustic delivery steady and plain; technical depth is shown by clarity of tradeoffs, not fast jargon.",
      non_fit:
        "Do not strip away low-level protocol or statistical detail when presenting to a peer engineering review committee that specifically asked for proofs.",
      opening_beat_templates: [
        {
          beat_number: 1,
          beat_name: "Beat 1 · Decision Headline in Plain Words",
          purpose: "Give executives the decision and business stake in the first 15 seconds with zero acronyms.",
          script_template:
            "Tell {audience} in one plain sentence what decision you need today on {topic_stakes} and what breaks for customers if we do nothing.",
          delivery_cue: "Drop pitch on the decision sentence; hold 1 second before explaining why.",
        },
        {
          beat_number: 2,
          beat_name: "Beat 2 · Translate Risk Into Time, Dollars, or Customer Impact",
          purpose: "Bridge engineering reality to executive scoreboards without dumbing down the truth.",
          script_template:
            "State the honest probability, blast radius, and cost of {topic_stakes} in everyday business units {audience} tracks.",
          delivery_cue: "State uncertainty bands plainly—never pretend an estimate is a certainty.",
        },
        {
          beat_number: 3,
          beat_name: "Beat 3 · Three-Option Tradeoff Menu",
          purpose: "Give the decision-maker real agency instead of a single take-it-or-leave-it demand.",
          script_template:
            "Lay out Option A (wait + named risk), Option B (targeted patch + cost), and Option C (full fix) for {topic_stakes}, then state your recommendation.",
          delivery_cue: "Pause cleanly after naming your recommendation and let {audience} ask the first question.",
        },
      ],
      expected_traps: [
        {
          trap_name: "Impatient Cut-Off ('Skip the Tech — What's the Bottom Line?')",
          attacker_pattern: "Interrupts mid-walkthrough because the business impact was buried behind architecture details.",
          track_a_label: "Track A (Instant 1-Sentence Headline)",
          track_a_script: "Stop the technical walkthrough immediately and state the dollar, timeline, or outage stake in one sentence.",
          track_b_label: "Track B (Offer Deep Dive On Demand)",
          track_b_script: "State the recommendation on {topic_stakes} and offer to show the technical backup only if they want it.",
          two_track_counter:
            "Drop the walkthrough and deliver the 1-sentence business stake (Track A), then offer technical depth only on request for {topic_stakes} (Track B).",
          linked_approach_num: 8,
        },
        {
          trap_name: "False Certainty Demand ('Just Guarantee It Won't Fail')",
          attacker_pattern: "Pushes an engineer or analyst to promise 100% safety on an uncertain system.",
          track_a_label: "Track A (Refuse Fake Zero-Risk)",
          track_a_script: "Say plainly that no complex system has zero risk, and give the honest failure rate or confidence band.",
          track_b_label: "Track B (Pair Risk With Concrete Guardrail)",
          track_b_script: "Name the automated rollback or monitoring tripwire protecting {topic_stakes} if the edge case triggers.",
          two_track_counter:
            "Refuse to promise fake zero-risk (Track A), and name the exact guardrail and rollback plan protecting {topic_stakes} (Track B).",
          linked_approach_num: 14,
        },
        {
          trap_name: "Scope-Creep Squeeze ('Can't We Do Both Features AND the Fix?')",
          attacker_pattern: "Assumes engineering capacity is elastic and tries to avoid choosing a tradeoff.",
          track_a_label: "Track A (Validate Goal Without Overpromising)",
          track_a_script: "Acknowledge why both matter, then show the fixed capacity math plainly.",
          track_b_label: "Track B (Force an Explicit Sequence Choice)",
          track_b_script: "Ask {audience} which single risk on {topic_stakes} they want to carry if we pull engineers off the fix.",
          two_track_counter:
            "Show fixed team capacity without defensiveness (Track A), and ask {audience} to pick the explicit sequence for {topic_stakes} (Track B).",
          linked_approach_num: 6,
        },
      ],
    },

    teaching_mentoring_feedback: {
      id: "teaching_mentoring_feedback",
      label: "Teaching, Mentoring & Hard Feedback",
      arena_id: "crisis_conflict_1on1",
      wpm_band: "120–138 WPM (calm, steady coaching pace; zero rush during tough observations)",
      opening_pause: "1.2s calm breath to lower heat before naming the specific behavior",
      pause_cadence: "1.5–2.0s pause after asking a Socratic question so the learner thinks out loud",
      acoustic_boundary: "Keep vocal volume gentle and steady; sharpness or sarcasm triggers fight-or-flight and shuts down learning.",
      non_fit:
        "Do not use open-ended Socratic discovery questions during an active safety emergency or compliance breach where an immediate direct instruction is required.",
      opening_beat_templates: [
        {
          beat_number: 1,
          beat_name: "Beat 1 · Care + Clear Standard First",
          purpose: "Signal respect and high expectations before naming the miss so threat drops.",
          script_template:
            "Open with {audience} by stating plainly that you want them to succeed on {topic_stakes}, which is why you are being direct.",
          delivery_cue: "Warm, steady voice; avoid the 'compliment sandwich'—go straight to care + observation.",
        },
        {
          beat_number: 2,
          beat_name: "Beat 2 · One Observable Behavior & Impact",
          purpose: "Describe what a camera would have recorded—zero mind-reading or character labels.",
          script_template:
            "Name one specific, dated moment from {topic_stakes} and its concrete impact on the team or work—never 'always' or 'never'.",
          delivery_cue: "Stop after two sentences and pause 1.5 seconds.",
        },
        {
          beat_number: 3,
          beat_name: "Beat 3 · Socratic Question + One Shared Next Habit",
          purpose: "Turn compliance into ownership by letting them help build the next check.",
          script_template:
            "Ask {audience} how they saw {topic_stakes} unfold, then agree on one observable habit to test before your next check-in.",
          delivery_cue: "Hold silence after the question; let them speak without rescuing or lecturing.",
        },
      ],
      expected_traps: [
        {
          trap_name: "Instant Defensiveness ('You're Blaming Me for Everyone Else!')",
          attacker_pattern: "Reacts to perceived character judgment by deflecting blame onto workload or teammates.",
          track_a_label: "Track A (Separate Person From Moment)",
          track_a_script: "Clarify immediately that you are looking at one specific behavior, not questioning their effort or intent.",
          track_b_label: "Track B (Anchor on What They Control Next)",
          track_b_script: "Acknowledge the real workload pressure, then ask what single early-warning habit on {topic_stakes} is inside their control.",
          two_track_counter:
            "Separate the person from the single observed moment (Track A), then narrow to one controllable next habit on {topic_stakes} (Track B).",
          linked_approach_num: 13,
        },
        {
          trap_name: "Shutdown / Silent Compliance ('Fine, Whatever You Want')",
          attacker_pattern: "Agrees on the surface while mentally checking out so nothing actually sticks.",
          track_a_label: "Track A (Name the Tension Gently)",
          track_a_script: "Pause and check in plainly ('I hear you saying fine, and it sounds like this landed hard—tell me what feels unfair').",
          track_b_label: "Track B (Co-Design the Experiment)",
          track_b_script: "Invite {audience} to propose one concrete adjustment on {topic_stakes} that works for both of you.",
          two_track_counter:
            "Surface the unspoken friction calmly (Track A), then invite {audience} to co-design the next step on {topic_stakes} (Track B).",
          linked_approach_num: 11,
        },
        {
          trap_name: "Expert Curse / Information Overload",
          attacker_pattern: "Learner nods politely while drowning in abstract terms or five fixes at once.",
          track_a_label: "Track A (One Mental Model + One Example)",
          track_a_script: "Cut back to a single everyday analogy and one concrete before-and-after example.",
          track_b_label: "Track B (Teach-Back Check)",
          track_b_script: "Ask {audience} to walk through the next rep of {topic_stakes} in their own words.",
          two_track_counter:
            "Trim down to one concrete example (Track A), then verify understanding with a quick teach-back on {topic_stakes} (Track B).",
          linked_approach_num: 1,
        },
      ],
    },

    ceremonial_tribute_speeches: {
      id: "ceremonial_tribute_speeches",
      label: "Ceremonial, Tribute & Life Speeches",
      arena_id: "motivational_keynote",
      wpm_band: "110–130 WPM (unhurried, grounded human cadence with room for breath and laughter)",
      opening_pause: "1.5–2.0s quiet scan of the room before the first word so the room settles with you",
      pause_cadence: "1.2–2.0s pause after a vivid human detail or emotional turn; never rush through feeling",
      acoustic_boundary: "Do not chase theatrical polish or fake emotion; steady breath and honest pauses carry a room far better than loud volume.",
      non_fit:
        "Do not use extended narrative tribute pacing during a rapid operational status check or hostile cross-examination.",
      opening_beat_templates: [
        {
          beat_number: 1,
          beat_name: "Beat 1 · One Specific Camera-Ready Scene",
          purpose: "Skip Hallmark clichés and drop the room straight into one real, lived moment.",
          script_template:
            "Open for {audience} with one concrete, sensory moment from {topic_stakes}—where we were, what was said, and one small human detail.",
          delivery_cue: "Slow down on the small detail; look at one friendly face as you speak.",
        },
        {
          beat_number: 2,
          beat_name: "Beat 2 · Name the Human Trait Without Superlatives",
          purpose: "Let the lived scene prove who they are instead of listing generic adjectives.",
          script_template:
            "Connect that one scene on {topic_stakes} to the everyday habit or kindness everyone in {audience} recognizes.",
          delivery_cue: "Keep sentences short (10–16 words); pause if the room laughs or tears up.",
        },
        {
          beat_number: 3,
          beat_name: "Beat 3 · Simple Shared Carry-Forward & Close",
          purpose: "Give the room one warm, memorable line they can hold onto after you sit down.",
          script_template:
            "Close {topic_stakes} by naming one thing {audience} will carry forward—and land cleanly on a simple toast or thank-you.",
          delivery_cue: "Hold eye contact for 1.5 seconds after the final word before stepping back.",
        },
      ],
      expected_traps: [
        {
          trap_name: "Voice Cracking / Emotion Rising Mid-Speech",
          attacker_pattern: "Throat tightens mid-sentence, tempting you to rush, apologize, or abandon your notes.",
          track_a_label: "Track A (Pause & Breathe Without Apology)",
          track_a_script: "Stop speaking for 2 full seconds, take one slow nose breath, and let the room sit with you—the room is on your side.",
          track_b_label: "Track B (Return to One Short Sentence)",
          track_b_script: "Resume on a short, concrete line from {topic_stakes} rather than a long abstract clause.",
          two_track_counter:
            "Hold a calm 2-second breath without apologizing (Track A), then resume on the next short concrete line of {topic_stakes} (Track B).",
          linked_approach_num: 17,
        },
        {
          trap_name: "Inside-Joke Exclusion / Losing Half the Room",
          attacker_pattern: "A private anecdote makes three friends laugh while 80% of the room feels left out.",
          track_a_label: "Track A (One-Line Context Bridge)",
          track_a_script: "Give a 10-word setup so every stranger in the room understands why the moment mattered.",
          track_b_label: "Track B (Pivot to Universal Human Meaning)",
          track_b_script: "Tie the small story on {topic_stakes} back to a trait everyone in {audience} can feel.",
          two_track_counter:
            "Add a 10-word plain setup for the whole room (Track A), then connect {topic_stakes} to a universal human detail (Track B).",
          linked_approach_num: 1,
        },
        {
          trap_name: "Rambling Ending / Cliché Drift",
          attacker_pattern: "Stretches past 4 minutes with generic 'words cannot express' filler that drains the room's warmth.",
          track_a_label: "Track A (Cut to the Anchor Line)",
          track_a_script: "Skip extra anecdotes immediately once the core emotion has landed.",
          track_b_label: "Track B (One-Breath Closing Toast)",
          track_b_script: "Deliver one crisp 12-word closing line for {audience} on {topic_stakes} and stop.",
          two_track_counter:
            "Stop adding extra stories once the moment lands (Track A), and close {topic_stakes} with one crisp 12-word line (Track B).",
          linked_approach_num: 8,
        },
      ],
    },
  };

  const SAMPLE_BRIEFS = {
    board_qa: {
      id: "board_qa",
      label: "Board Q&A: Q3 Reliability & Migration",
      eventType: "executive_qa",
      canonicalJob: "answer_or_response",
      audience: "Board Audit Committee & CFO",
      topicStakes:
        "Justify pausing two new features for 6 weeks to finish the Q3 database migration and cut p99 latency by 40%",
    },
    oversight_hearing: {
      id: "oversight_hearing",
      label: "Senate Oversight Hearing: Safety Audit",
      eventType: "congressional_hearing",
      canonicalJob: "correction_or_reframe",
      audience: "Senate Subcommittee Members & Public Record",
      topicStakes:
        "Clarify the timeline of our March safety audit findings and separate verified remediation steps from unverified press claims",
    },
    negotiation_deal_closing: {
      id: "negotiation_deal_closing",
      label: "Negotiation: Senior Role Comp & Scope",
      eventType: "negotiation_deal_closing",
      canonicalJob: "proposal_or_recommendation",
      audience: "VP of Engineering & Comp Partner",
      topicStakes:
        "Close a 15% base adjustment and written 6-month milestone review tied to leading two core platform launches",
    },
    crisis_conflict_1on1: {
      id: "crisis_conflict_1on1",
      label: "Crisis 1-on-1: Missed Delivery & Trust Reset",
      eventType: "crisis_conflict_1on1",
      canonicalJob: "correction_or_reframe",
      audience: "Frustrated Enterprise Customer Lead",
      topicStakes:
        "Own Tuesday's 4-hour billing outage plainly, drop spin, and lock in a verified Friday fix with daily status checks",
    },
    interview_fundraising_qa: {
      id: "interview_fundraising_qa",
      label: "Investor Q&A: Series A Moat Stress Test",
      eventType: "interview_fundraising_qa",
      canonicalJob: "answer_or_response",
      audience: "Lead Series A Partner & Hiring Bar-Raiser",
      topicStakes:
        "Defend our 92% 6-month customer retention across 48 teams and explain why incumbents cannot replicate our workflow overnight",
    },
    panel_facilitation_impromptu: {
      id: "panel_facilitation_impromptu",
      label: "Panel: Live 30-Second Impromptu Turn",
      eventType: "panel_facilitation_impromptu",
      canonicalJob: "opening_hook",
      audience: "200 Industry Attendees & Fast-Moving Moderator",
      topicStakes:
        "Claim the floor cleanly on AI team workflows using a 3-beat answer (point, real example, clean handoff) in under 35 seconds",
    },
    sales_discovery_objections: {
      id: "sales_discovery_objections",
      label: "Sales Discovery: Disarming Price & Vendor Inertia",
      eventType: "sales_discovery_objections",
      canonicalJob: "proposal_or_recommendation",
      audience: "VP of Operations & Procurement Lead",
      topicStakes:
        "Diagnose the real weekly cost of manual invoice reconciliation before pitching and earn a 2-week low-risk pilot",
    },
    tech_to_exec_translation: {
      id: "tech_to_exec_translation",
      label: "Tech-to-Exec: 6-Week Reliability Tradeoff Review",
      eventType: "tech_to_exec_translation",
      canonicalJob: "proposal_or_recommendation",
      audience: "Non-Technical CEO & Revenue Leadership",
      topicStakes:
        "Translate checkout database saturation into plain customer-impact risk and win approval for a 3-week targeted fix before peak season",
    },
    teaching_mentoring_feedback: {
      id: "teaching_mentoring_feedback",
      label: "Hard Feedback 1-on-1: Missed Handoffs Without Defensiveness",
      eventType: "teaching_mentoring_feedback",
      canonicalJob: "correction_or_reframe",
      audience: "Senior Engineer Leading Cross-Team Launches",
      topicStakes:
        "Address two late API handoffs using one concrete timestamped moment and co-design a Wednesday blocker check-in",
    },
    ceremonial_tribute_speeches: {
      id: "ceremonial_tribute_speeches",
      label: "Ceremonial Tribute: 3-Minute Retirement Toast",
      eventType: "ceremonial_tribute_speeches",
      canonicalJob: "opening_hook",
      audience: "120 Colleagues, Family & Community Members",
      topicStakes:
        "Honor a retiring mentor with one vivid Tuesday-morning scene instead of clichés and land a warm, steady 3-minute farewell",
    },
  };

  function interpolate(template, audience, topicStakes) {
    return String(template || "")
      .replace(/\{audience\}/g, audience)
      .replace(/\{topic_stakes\}/g, topicStakes);
  }

  function findArenaSignature(arenaId, studioData) {
    const sigs =
      (studioData &&
        studioData.speaker_archetypes &&
        studioData.speaker_archetypes.arena_signatures) ||
      [];
    for (let i = 0; i < sigs.length; i++) {
      if (sigs[i].arena_id === arenaId) return sigs[i];
    }
    return sigs[0] || null;
  }

  function findCommunicationJob(canonicalJob, studioData) {
    const jobs = (studioData && studioData.communication_jobs) || [];
    for (let i = 0; i < jobs.length; i++) {
      if (jobs[i].canonical_job === canonicalJob) return jobs[i];
    }
    return null;
  }

  function generateBrief(input, studioData) {
    const opts = input || {};
    const profile = EVENT_PROFILES[opts.eventType] || EVENT_PROFILES.executive_qa;
    const audience =
      String(opts.audience || "").trim() || "Decision-makers and key stakeholders";
    const topicStakes =
      String(opts.topicStakes || "").trim() ||
      "your primary recommendation, timeline, and risk boundary";
    const jobObj = findCommunicationJob(opts.canonicalJob, studioData);
    const arenaSig = findArenaSignature(profile.arena_id, studioData);

    const openingBeats = profile.opening_beat_templates.map((b) => ({
      beat_number: b.beat_number,
      beat_name: b.beat_name,
      purpose: b.purpose,
      script_cue: interpolate(b.script_template, audience, topicStakes),
      delivery_cue: b.delivery_cue,
    }));

    const expectedTraps = profile.expected_traps.map((t, idx) => ({
      trap_number: idx + 1,
      trap_name: t.trap_name,
      attacker_pattern: t.attacker_pattern,
      track_a_label: t.track_a_label,
      track_a_script: interpolate(t.track_a_script, audience, topicStakes),
      track_b_label: t.track_b_label,
      track_b_script: interpolate(t.track_b_script, audience, topicStakes),
      two_track_counter: interpolate(t.two_track_counter, audience, topicStakes),
      linked_approach_num: t.linked_approach_num,
    }));

    const medianSentence =
      arenaSig && arenaSig.median_sentence_words != null
        ? `${arenaSig.median_sentence_words} words/sentence (${arenaSig.label} median across ${arenaSig.transcript_count} transcripts)`
        : "12–16 words/sentence (concise high-stakes target)";
    const anchorTarget =
      arenaSig && arenaSig.anchor_rate_per_1k != null
        ? `>= ${arenaSig.anchor_rate_per_1k} concrete anchors / 1k words (hedge cap <= ${arenaSig.hedge_rate_per_1k ?? 4.0}/1k)`
        : "Anchor every core claim with a specific number, date, or record citation";

    const nonFitParts = [profile.non_fit];
    if (jobObj && jobObj.non_fit) {
      nonFitParts.push(`Job non-fit (${jobObj.label}): ${jobObj.non_fit}`);
    }

    return {
      id: `wr-${Date.now()}-${Math.random().toString(36).slice(2, 6)}`,
      generated_at: new Date().toISOString(),
      event_type: profile.id,
      event_label: profile.label,
      arena_id: profile.arena_id,
      arena_label: (arenaSig && arenaSig.label) || profile.label,
      canonical_job: jobObj ? jobObj.canonical_job : opts.canonicalJob || "answer_or_response",
      job_label: jobObj ? jobObj.label : "Answer / Direct Response",
      job_repeatable_form: jobObj ? jobObj.repeatable_form : "",
      audience: audience,
      topic_stakes: topicStakes,
      opening_beats: openingBeats,
      expected_traps: expectedTraps,
      cadence_guidance: {
        wpm_band: profile.wpm_band,
        opening_pause: profile.opening_pause,
        pause_cadence: profile.pause_cadence,
        sentence_target: medianSentence,
        anchor_target: anchorTarget,
        acoustic_boundary: profile.acoustic_boundary,
      },
      non_fit_warning: nonFitParts.join(" "),
      epistemic_status: "provisional",
      promoted_jobs: 0,
      total_jobs: 18,
      claim_boundary: CLAIM_BOUNDARY,
    };
  }

  return {
    EVENT_PROFILES: EVENT_PROFILES,
    SAMPLE_BRIEFS: SAMPLE_BRIEFS,
    CLAIM_BOUNDARY: CLAIM_BOUNDARY,
    generateBrief: generateBrief,
  };
});
