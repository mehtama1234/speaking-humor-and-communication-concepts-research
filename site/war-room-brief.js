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
