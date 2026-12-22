(function (root, factory) {
  const api = factory();
  if (typeof window !== "undefined") {
    window.RedTeamCoach = api;
    window.RedTeamCoachEngine = api;
  }
  if (typeof module !== "undefined" && module.exports) {
    module.exports = api;
  }
})(typeof globalThis !== "undefined" ? globalThis : this, function () {
  "use strict";

  const CLAIM_BOUNDARY =
    "Provisional 100% client-side red-team scanner (0/18 communication jobs promoted). Detects lexical absolutes, unanchored figures, and hidden premises to generate practice drills only — not fact-checking or persuasion proof.";

  const SAMPLE_TALKS = {
    product_launch: {
      id: "product_launch",
      label: "Sample: Product Launch Pitch",
      text: [
        "Our new AI onboarding engine guarantees 100% customer retention and completely eliminates churn across every enterprise segment.",
        "Beta teams already doubled activation and saw a 42% jump in productivity, proving that legacy workflows are obsolete.",
        "Clearly, every fast-growing company must either adopt autonomous onboarding this quarter or fall permanently behind competitors.",
        "Nobody in the market can match our reliability, and zero risk remains once teams migrate to our cloud tier.",
      ].join(" "),
    },
    policy_pitch: {
      id: "policy_pitch",
      label: "Sample: Executive Policy Pitch",
      text: [
        "Switching to a four-day engineering sprint always raises output and never slows critical incident response.",
        "Pilot squads cut bugs by 35% and delivered three times more features, which obviously proves the old five-day schedule was broken.",
        "Everyone knows burnout is the only reason projects slip, so either we mandate this policy immediately across all divisions or we accept massive attrition.",
      ].join(" "),
    },
    salary_negotiation: {
      id: "salary_negotiation",
      label: "Sample: Salary & Deal Negotiation",
      text: [
        "I delivered 40% faster launches last year and everyone on the team knows my scope doubled without a title change.",
        "Other companies always pay at least 25% more for this role, so clearly the only fair move is to match my top number immediately.",
        "Either we lock in this compensation package today or it is impossible for me to keep carrying two teams.",
      ].join(" "),
    },
    crisis_1on1: {
      id: "crisis_1on1",
      label: "Sample: Crisis & Hard 1-on-1",
      text: [
        "The outage was completely unavoidable because legacy systems always break under sudden traffic spikes.",
        "Nobody could have predicted a 3x load surge, and obviously our engineers worked around the clock so there is zero risk of a repeat.",
        "Everyone understands we need to move forward immediately instead of relitigating every single mistake from Tuesday.",
      ].join(" "),
    },
    investor_interview_pitch: {
      id: "investor_interview_pitch",
      label: "Sample: Investor / Interview Q&A",
      text: [
        "We tripled pipeline in six months and cut onboarding time in half, proving that incumbents are completely obsolete.",
        "No competitor can ever copy our workflow, and 100% of pilot users said they would never switch back.",
        "Clearly, either we raise this round now to capture the whole category or we leave billions on the table.",
      ].join(" "),
    },
    panel_impromptu: {
      id: "panel_impromptu",
      label: "Sample: Panel & Impromptu Answer",
      text: [
        "AI tools always save teams hours every week and completely remove the need for junior review.",
        "Most leaders saw productivity jump 50% overnight, which obviously proves traditional training is dead.",
        "Everyone in this room knows you either automate everything this year or your business disappears.",
      ].join(" "),
    },
    sales_discovery_pitch: {
      id: "sales_discovery_pitch",
      label: "Sample: Sales Discovery & Objections",
      text: [
        "Our platform always cuts procurement cycles in half and completely removes manual billing errors for every enterprise team.",
        "Customers see a 60% jump in renewal speed right away, which clearly proves your current vendor is holding you back.",
        "Everyone in your industry knows you either upgrade this quarter or lose millions to faster competitors.",
      ].join(" "),
    },
    tech_exec_review: {
      id: "tech_exec_review",
      label: "Sample: Tech-to-Exec Architecture Review",
      text: [
        "Migrating our monolith to event-driven microservices guarantees zero downtime and completely eliminates tail latency.",
        "Benchmarks showed 4x higher throughput under synthetic load, which obviously proves we must pause all product work for two quarters.",
        "Every senior engineer knows you either rewrite the core pipeline now or the whole system will inevitably collapse.",
      ].join(" "),
    },
    hard_feedback_1on1: {
      id: "hard_feedback_1on1",
      label: "Sample: Hard Feedback & Coaching 1-on-1",
      text: [
        "You always miss handoff deadlines and never ask for help until a release is completely blocked.",
        "Everyone on the squad noticed the last two launches slipped, which obviously means you are not taking ownership.",
        "Clearly, you either fix your communication habits immediately or we cannot keep you on lead projects.",
      ].join(" "),
    },
    ceremonial_tribute_speech: {
      id: "ceremonial_tribute_speech",
      label: "Sample: Ceremonial & Tribute Speech",
      text: [
        "Maya is truly the greatest leader in the world and everyone who ever met her was completely inspired every single day.",
        "She never had a bad moment and always solved every crisis without question, proving that nobody can ever fill her shoes.",
        "Clearly, words are impossible here because she changed millions of lives forever.",
      ].join(" "),
    },
  };

  const DOMAIN_ATTACK_PROFILES = {
    negotiation_deal_closing: {
      id: "rt_deal_negotiator",
      persona_id: "deal_negotiator",
      persona_label: "Tough Deal / Salary Negotiator",
      arena_id: "negotiation_deal_closing",
      label: "Negotiation & Deal Closing",
      buildAttack(target) {
        return {
          id: "rt_deal_negotiator",
          persona_id: "deal_negotiator",
          persona_label: "Tough Deal / Salary Negotiator",
          arena_id: "negotiation_deal_closing",
          vulnerability_type: "negotiation_anchor",
          vulnerability_label: "Unanchored Leverage Claim",
          flagged_phrase: target.phrase,
          flagged_sentence: shortenQuote(target.sentence),
          attack_prompt: `You just anchored on "${target.phrase}" ("${shortenQuote(target.sentence, 105)}"). Our budget is frozen and two other candidates will take less. Why shouldn't I hold firm at our current offer?`,
          interruption_prompt:
            "Save the speech — give me one concrete number that pays for itself, or take the offer on the table.",
          track_a_label: "Track A · Label Constraint + Concrete Value Anchor",
          track_a_counter: `It sounds like budget headroom is tight this quarter. Rather than asking for a flat exception, here is the exact measurable outcome I delivered—[verified metric]—and how we can structure base plus milestone upside.`,
          track_b_label: "Track B · Turn 'No' Into 'How' + Clean Boundary",
          track_b_counter: `I hear that base band is capped today. How can we bridge the gap through scope, equity, or a written 6-month review gate? If we cannot align on a path, I will have to pass cleanly.`,
          target_play:
            "Label their constraint calmly, replace vague leverage with one verifiable value number, and ask a 'how' question instead of arguing.",
          trap_keywords: extractKeywords(target.phrase, ["sounds", "constraint", "how", "milestone", "bridge"]),
          epistemic_status: "provisional",
        };
      },
    },
    crisis_conflict_1on1: {
      id: "rt_angry_stakeholder",
      persona_id: "angry_stakeholder",
      persona_label: "Angry Stakeholder / Difficult 1-on-1",
      arena_id: "crisis_conflict_1on1",
      label: "Crisis, Conflict & Hard 1-on-1",
      buildAttack(target) {
        return {
          id: "rt_angry_stakeholder",
          persona_id: "angry_stakeholder",
          persona_label: "Angry Stakeholder / Difficult 1-on-1",
          arena_id: "crisis_conflict_1on1",
          vulnerability_type: "defensive_spin",
          vulnerability_label: "Defensive Spin / Trust Friction",
          flagged_phrase: target.phrase,
          flagged_sentence: shortenQuote(target.sentence),
          attack_prompt: `Hearing "${target.phrase}" ("${shortenQuote(target.sentence, 105)}") sounds like you are dodging blame. My team got burned because of this—why should I trust anything you promise next?`,
          interruption_prompt:
            "Stop making excuses! Tell me plainly what broke and who owns fixing it by Friday.",
          track_a_label: "Track A · Plain Ownership + Zero Spin",
          track_a_counter: `You are right to be frustrated—we missed our mark and your team paid the price. I am not going to spin it: here is the exact failure point and the single fix I own by [date].`,
          track_b_label: "Track B · Calm Boundary + Verifiable Reset",
          track_b_counter: `I want to solve this directly, and I can do that best if we stay focused on the facts rather than personal attacks. Here is our daily check-in schedule so you can verify progress yourself.`,
          target_play:
            "Drop every defensive word, own the miss in one plain sentence, and offer a dated check-in instead of asking for blind trust.",
          trap_keywords: extractKeywords(target.phrase, ["missed", "own", "facts", "verify", "boundary"]),
          epistemic_status: "provisional",
        };
      },
    },
    interview_fundraising_qa: {
      id: "rt_skeptical_vc_bar_raiser",
      persona_id: "skeptical_vc_bar_raiser",
      persona_label: "Skeptical VC / Hiring Bar-Raiser",
      arena_id: "interview_fundraising_qa",
      label: "Interviews & Investor Q&A",
      buildAttack(target) {
        return {
          id: "rt_skeptical_vc_bar_raiser",
          persona_id: "skeptical_vc_bar_raiser",
          persona_label: "Skeptical VC / Hiring Bar-Raiser",
          arena_id: "interview_fundraising_qa",
          vulnerability_type: "credibility_gap",
          vulnerability_label: "Unproven Moat / Hype Claim",
          flagged_phrase: target.phrase,
          flagged_sentence: shortenQuote(target.sentence),
          attack_prompt: `You claimed "${target.phrase}" ("${shortenQuote(target.sentence, 105)}"). Every candidate and founder says that. What happens when a bigger player copies this in six months—why won't they crush you?`,
          interruption_prompt:
            "Don't pitch me vision — give me one hard proof point from real users or a real miss you owned.",
          track_a_label: "Track A · Concrete Proof + Clear Edge",
          track_a_counter: `Fair pushback—features alone are easy to copy. What is hard to copy is [specific distribution/data/execution proof] across [N real users] over [timeframe], which drove [verified retention or outcome].`,
          track_b_label: "Track B · Own the Risk + Testable Milestone",
          track_b_counter: `That is our biggest real risk, not a small footnote. Here is the exact tripwire we watch every month, and the concrete milestone we must hit in the next 90 days to prove the moat holds.`,
          target_play:
            "Agree that hype proves nothing, cite one verifiable user/execution proof point, and name the exact risk you are actively testing.",
          trap_keywords: extractKeywords(target.phrase, ["risk", "proof", "users", "retention", "milestone"]),
          epistemic_status: "provisional",
        };
      },
    },
    panel_facilitation_impromptu: {
      id: "rt_panel_moderator",
      persona_id: "panel_moderator",
      persona_label: "Fast-Moving Panel Moderator",
      arena_id: "panel_facilitation_impromptu",
      label: "Panels & Impromptu Speaking",
      buildAttack(target) {
        return {
          id: "rt_panel_moderator",
          persona_id: "panel_moderator",
          persona_label: "Fast-Moving Panel Moderator",
          arena_id: "panel_facilitation_impromptu",
          vulnerability_type: "airtime_overclaim",
          vulnerability_label: "Sweeping Soundbite / Airtime Risk",
          flagged_phrase: target.phrase,
          flagged_sentence: shortenQuote(target.sentence),
          attack_prompt: `We only have 30 seconds left and you just said "${target.phrase}" ("${shortenQuote(target.sentence, 100)}"). Another panelist is shaking their head—what is your one-sentence point without the sweeping claim?`,
          interruption_prompt:
            "Jump in quick — give the room one crisp headline and one example, then pass the mic!",
          track_a_label: "Track A · 3-Beat Bridge (Point → Example → Pass)",
          track_a_counter: `My core point is narrower: [one plain claim]. For example, [one 10-second concrete case]. That is why I would love to hear how [other panelist] sees the tradeoff.`,
          track_b_label: "Track B · Trim the Absolute + Clean Landing",
          track_b_counter: `Let me sharpen that—it does not apply everywhere. It holds specifically when [clear condition], and outside that box the older method still wins.`,
          target_play:
            "Compress to a 3-beat answer (1-sentence point, 1 concrete example, clean handoff) in under 25 seconds.",
          trap_keywords: extractKeywords(target.phrase, ["point", "example", "narrower", "condition", "tradeoff"]),
          epistemic_status: "provisional",
        };
      },
    },
    sales_discovery_objections: {
      id: "rt_skeptical_enterprise_buyer",
      persona_id: "skeptical_enterprise_buyer",
      persona_label: "Skeptical Enterprise Buyer",
      arena_id: "sales_discovery_objections",
      label: "Sales Discovery & Objection Handling",
      buildAttack(target) {
        return {
          id: "rt_skeptical_enterprise_buyer",
          persona_id: "skeptical_enterprise_buyer",
          persona_label: "Skeptical Enterprise Buyer",
          arena_id: "sales_discovery_objections",
          vulnerability_type: "premature_pitch",
          vulnerability_label: "Premature Pitch / Unverified ROI",
          flagged_phrase: target.phrase,
          flagged_sentence: shortenQuote(target.sentence),
          attack_prompt: `Every vendor tells me "${target.phrase}" ("${shortenQuote(target.sentence, 105)}"). We already have a vendor, we have no budget for a switch, and my team is slammed—just send me a one-pager.`,
          interruption_prompt:
            "Stop pitching features! Tell me in one sentence why this matters to my actual bottleneck, or let's end early.",
          track_a_label: "Track A · Drop the Pitch + Diagnose Real Pain",
          track_a_counter: `Fair—you should not switch vendors over a generic claim. Before I send anything, what is the one place where your current workflow still costs your team hours every week?`,
          track_b_label: "Track B · Price-to-Cost-of-Inaction Check",
          track_b_counter: `I hear that price and switching effort look high right now. If we measure just [one concrete leak] on a 2-week pilot with zero migration, would that be worth a 10-minute look—or should we close the file?`,
          target_play:
            "Stop defending the pitch immediately, ask one plain diagnostic question about their current leak, and offer a low-pressure exit.",
          trap_keywords: extractKeywords(target.phrase, ["fair", "workflow", "bottleneck", "pilot", "cost"]),
          epistemic_status: "provisional",
        };
      },
    },
    tech_to_exec_translation: {
      id: "rt_nontechnical_ceo_review",
      persona_id: "nontechnical_ceo_review",
      persona_label: "Non-Technical CEO in Tech Review",
      arena_id: "tech_to_exec_translation",
      label: "Tech-to-Exec & Data Reviews",
      buildAttack(target) {
        return {
          id: "rt_nontechnical_ceo_review",
          persona_id: "nontechnical_ceo_review",
          persona_label: "Non-Technical CEO in Tech Review",
          arena_id: "tech_to_exec_translation",
          vulnerability_type: "jargon_without_decision",
          vulnerability_label: "Technical Jargon / Missing Business Trade-Off",
          flagged_phrase: target.phrase,
          flagged_sentence: shortenQuote(target.sentence),
          attack_prompt: `You just said "${target.phrase}" ("${shortenQuote(target.sentence, 105)}"), and I still do not know what breaks for customers if we wait six months. Translate that into dollars, risk, and options—no acronyms.`,
          interruption_prompt:
            "Pause the architecture diagram — what exact decision do you need from me today, and what happens if I say no?",
          track_a_label: "Track A · Plain-Language Business Impact First",
          track_a_counter: `In plain terms: if we wait six months, [concrete customer or revenue impact] happens during peak load. Fixing it now takes [exact weeks/cost] and delays [named feature].`,
          track_b_label: "Track B · Three-Option Decision Menu",
          track_b_counter: `I am not asking for a blank check. Option A is do nothing and accept [clear risk]; Option B is a 3-week patch that buys us a year; Option C is the full fix. I recommend Option B because [one plain reason].`,
          target_play:
            "Drop every technical acronym, state the customer/cost consequence of waiting in sentence one, and put three clear options on the table.",
          trap_keywords: extractKeywords(target.phrase, ["plain", "option", "risk", "customer", "decision"]),
          epistemic_status: "provisional",
        };
      },
    },
    teaching_mentoring_feedback: {
      id: "rt_defensive_direct_report",
      persona_id: "defensive_direct_report",
      persona_label: "Defensive Direct Report",
      arena_id: "teaching_mentoring_feedback",
      label: "Teaching, Mentoring & Hard Feedback",
      buildAttack(target) {
        return {
          id: "rt_defensive_direct_report",
          persona_id: "defensive_direct_report",
          persona_label: "Defensive Direct Report",
          arena_id: "teaching_mentoring_feedback",
          vulnerability_type: "identity_label_attack",
          vulnerability_label: "Character Label / Defensiveness Trigger",
          flagged_phrase: target.phrase,
          flagged_sentence: shortenQuote(target.sentence),
          attack_prompt: `When you say "${target.phrase}" ("${shortenQuote(target.sentence, 105)}"), it feels like you are attacking me personally instead of looking at how overloaded our sprint was. Why am I getting blamed for everyone else's delays?`,
          interruption_prompt:
            "That's not fair — give me one specific moment you actually saw, not a blanket label!",
          track_a_label: "Track A · Drop the Label + Name One Concrete Behavior",
          track_a_counter: `You are right—saying "always" was unfair and too broad. Let me be specific: in Tuesday's handoff, the API spec arrived two days late without a heads-up, which stalled QA. I am raising this because I want you leading these launches cleanly.`,
          track_b_label: "Track B · Socratic Check + Shared Next Habit",
          track_b_counter: `Help me see what I missed on your workload that week. Going forward, what early-warning check—like a quick Wednesday ping—would let us spot blockers before Friday?`,
          target_play:
            "Retract blanket words ('always/never'), anchor on one observable timestamped behavior, state care/standards clearly, and ask a genuine Socratic question.",
          trap_keywords: extractKeywords(target.phrase, ["specific", "behavior", "tuesday", "support", "check"]),
          epistemic_status: "provisional",
        };
      },
    },
    ceremonial_tribute_speeches: {
      id: "rt_emotional_tribute_room",
      persona_id: "emotional_tribute_room",
      persona_label: "Emotional Tribute / Town-Hall Room",
      arena_id: "ceremonial_tribute_speeches",
      label: "Ceremonial, Tribute & Life Speeches",
      buildAttack(target) {
        return {
          id: "rt_emotional_tribute_room",
          persona_id: "emotional_tribute_room",
          persona_label: "Emotional Tribute / Town-Hall Room",
          arena_id: "ceremonial_tribute_speeches",
          vulnerability_type: "hollow_cliche",
          vulnerability_label: "Hallmark Cliché / Empty Superlative",
          flagged_phrase: target.phrase,
          flagged_sentence: shortenQuote(target.sentence),
          attack_prompt: `The room hears "${target.phrase}" ("${shortenQuote(target.sentence, 105)}") and feels polite distance—that line could be copied onto any farewell card. Give us one real, human moment only this person lived.`,
          interruption_prompt:
            "Cut the greeting-card adjectives — show us one specific Tuesday morning scene that proves who they are!",
          track_a_label: "Track A · Replace Superlative With One Camera-Ready Scene",
          track_a_counter: `Instead of big adjectives, let me take you to [exact day and place]: [one small, vivid human detail they did when nobody was watching]. That single moment tells you more about them than any trophy.`,
          track_b_label: "Track B · Ground the Room + Simple Shared Toast",
          track_b_counter: `Take a breath with me—what we will actually carry forward from [Name] is one daily habit: [concrete phrase or habit]. Raise your glass to that.`,
          target_play:
            "Cut every generic superlative, put the room inside one specific sensory moment, pause 1.5 seconds if emotion rises, and close with one simple shared line.",
          trap_keywords: extractKeywords(target.phrase, ["moment", "scene", "detail", "habit", "pause"]),
          epistemic_status: "provisional",
        };
      },
    },
  };

  const ABSOLUTE_RE =
    /(?:\b100%(?!\w)|\b(?:always|never|every|everyone|everybody|nobody|no\s+one|guaranteed|guarantees|zero\s+risk|impossible|undeniable|completely|totally|entirely|permanently|only\s+way|only\s+reason|best\s+in\s+the\s+world|obsolete|all\s+(?:customers|teams|users|companies|divisions))\b)/gi;

  const FIGURE_OR_MAGNITUDE_RE =
    /(?:\b\d+(?:\.\d+)?%|\b\d+(?:\.\d+)?x\b|\b(?:doubled|tripled|quadrupled|skyrocketed|plummeted|slashed|surged|three\s+times|two\s+times|ten\s+times|most|majority|massive|huge|millions|thousands|faster|cheaper|higher|lower|more\s+features|jump\s+in|cut\s+\w+\s+by)\b)/gi;

  const DENOMINATOR_ANCHOR_RE =
    /\b(?:out\s+of\s+\d|of\s+\d+\s+\w|baseline|compared\s+to|compared\s+with|versus|vs\.?|per\s+(?:day|week|month|quarter|year|user|customer|team|sprint)|sample\s+of|n\s*=\s*\d|cohort\s+of|denominator|over\s+the\s+(?:last|past)\s+\d|from\s+\d+[\w.%]*\s+to\s+\d+[\w.%]*|across\s+\d+\s+\w)\b/i;

  const HIDDEN_PREMISE_RE =
    /\b(?:obviously|clearly|of\s+course|naturally|inevitably|everyone\s+knows|must\s+therefore|therefore,?\s+(?:we\s+)?(?:must|should|have\s+to|need\s+to)|proves\s+that|proving\s+that|which\s+\w*\s*proves|without\s+question|the\s+only\s+choice|the\s+only\s+reason|either\b[^.!?]{3,120}\bor\b|means\s+we\s+must|anyone\s+who)\b/gi;

  function splitSentences(text) {
    const cleaned = String(text || "").replace(/\s+/g, " ").trim();
    if (!cleaned) return [];
    const parts = cleaned.match(/[^.!?]+[.!?]*/g) || [cleaned];
    return parts.map((s) => s.trim()).filter((s) => s.length > 0);
  }

  function countWords(text) {
    const cleaned = String(text || "").trim();
    if (!cleaned) return 0;
    return cleaned.split(/\s+/).filter(Boolean).length;
  }

  function collectMatches(sentence, regex) {
    const out = [];
    const re = new RegExp(regex.source, regex.flags);
    let m;
    while ((m = re.exec(sentence)) !== null) {
      out.push(m[0].trim());
      if (m.index === re.lastIndex) re.lastIndex++;
    }
    return out;
  }

  function shortenQuote(sentence, maxLen = 150) {
    const s = String(sentence || "").trim();
    if (s.length <= maxLen) return s;
    return s.slice(0, maxLen - 1).trimEnd() + "…";
  }

  function scanText(rawText) {
    const text = String(rawText || "").trim();
    const sentences = splitSentences(text);
    const absolutes = [];
    const missing_denominators = [];
    const hidden_premises = [];

    sentences.forEach((sentence, idx) => {
      const absHits = collectMatches(sentence, ABSOLUTE_RE);
      if (absHits.length > 0) {
        const unique = Array.from(new Set(absHits.map((h) => h.toLowerCase())));
        absolutes.push({
          sentence_index: idx,
          phrase: absHits[0],
          matched_terms: unique,
          sentence,
          reason:
            "Universal quantifier or unhedged absolute invites a single counterexample that collapses credibility.",
        });
      }

      const figHits = collectMatches(sentence, FIGURE_OR_MAGNITUDE_RE);
      if (figHits.length > 0 && !DENOMINATOR_ANCHOR_RE.test(sentence)) {
        const unique = Array.from(new Set(figHits.map((h) => h.toLowerCase())));
        missing_denominators.push({
          sentence_index: idx,
          phrase: figHits[0],
          matched_terms: unique,
          sentence,
          reason:
            "Comparative or numeric claim lacks an explicit baseline, sample size (n=), timeframe, or denominator.",
        });
      }

      const premHits = collectMatches(sentence, HIDDEN_PREMISE_RE);
      if (premHits.length > 0) {
        const unique = Array.from(new Set(premHits.map((h) => h.toLowerCase())));
        hidden_premises.push({
          sentence_index: idx,
          phrase: premHits[0],
          matched_terms: unique,
          sentence,
          reason:
            "Causal leap, false dichotomy, or assumed consensus smuggles an unverified premise into the conclusion.",
        });
      }
    });

    return {
      epistemic_status: "provisional",
      promoted_jobs: 0,
      total_jobs: 18,
      claim_boundary: CLAIM_BOUNDARY,
      word_count: countWords(text),
      sentence_count: sentences.length,
      sentences,
      vulnerabilities: {
        absolutes,
        missing_denominators,
        hidden_premises,
      },
      counts: {
        absolutes: absolutes.length,
        missing_denominators: missing_denominators.length,
        hidden_premises: hidden_premises.length,
        total_flags: absolutes.length + missing_denominators.length + hidden_premises.length,
      },
    };
  }

  function pickTarget(list, fallbackList, sentences, fallbackIdx) {
    if (list && list.length > 0) return list[0];
    if (fallbackList && fallbackList.length > 0) return fallbackList[0];
    const s = sentences[Math.min(fallbackIdx, Math.max(0, sentences.length - 1))] || "";
    const words = s.split(/\s+/).filter(Boolean);
    const snippet = words.slice(0, Math.min(6, words.length)).join(" ");
    return {
      sentence_index: Math.min(fallbackIdx, Math.max(0, sentences.length - 1)),
      phrase: snippet || "your core claim",
      matched_terms: snippet ? [snippet.toLowerCase()] : [],
      sentence: s || "Your opening claim.",
      reason: "Primary assertion tested under adversarial scrutiny.",
    };
  }

  function extractKeywords(phrase, extra) {
    const base = String(phrase || "")
      .toLowerCase()
      .replace(/[^a-z0-9\s%]/g, " ")
      .split(/\s+/)
      .filter((w) => w.length >= 4);
    const combined = Array.from(new Set([...extra, ...base])).slice(0, 6);
    return combined;
  }

  function generateRedTeam(rawText, options = {}, DATA = null) {
    const scan = scanText(rawText);
    const v = scan.vulnerabilities;
    const allFlags = [...v.absolutes, ...v.missing_denominators, ...v.hidden_premises];
    const sents = scan.sentences;

    const absTarget = pickTarget(v.absolutes, allFlags, sents, 0);
    const denomTarget = pickTarget(v.missing_denominators, allFlags, sents, 1);
    const premTarget = pickTarget(v.hidden_premises, allFlags, sents, 2);
    const absTarget2 =
      v.absolutes.length > 1
        ? v.absolutes[1]
        : pickTarget(v.missing_denominators.slice(1), allFlags, sents, 0);
    const premTarget2 =
      v.hidden_premises.length > 1
        ? v.hidden_premises[1]
        : pickTarget(v.absolutes.slice(1), allFlags, sents, Math.max(0, sents.length - 1));

    const attacks = [
      {
        id: "rt_congress_chair",
        persona_id: "congress_chair",
        persona_label: "Congressional Oversight Chair",
        arena_id: "congressional_hearing",
        vulnerability_type: v.absolutes.length > 0 ? "absolutes" : "general_claim",
        vulnerability_label: v.absolutes.length > 0 ? "Unhedged Absolute" : "Categorical Claim",
        flagged_phrase: absTarget.phrase,
        flagged_sentence: shortenQuote(absTarget.sentence),
        attack_prompt: `For the record, you just stated "${absTarget.phrase}" in "${shortenQuote(absTarget.sentence, 110)}". Name one exception where that fails — yes or no, is that statement literally true in every case?`,
        interruption_prompt:
          "Reclaiming my time — don't pivot. Answer whether there are zero exceptions to that claim.",
        track_a_label: "Track A · Direct Answer + Bounded Scope",
        track_a_counter: `No — no real-world system has zero exceptions. Specifically, our observation applies under defined operating conditions, and where edge cases occur we track and disclose them directly.`,
        track_b_label: "Track B · Concede Boundary + Evidence Pivot",
        track_b_counter: `That phrasing was broader than the data supports. Let me state the exact boundary: here is the cohort, timeframe, and failure rate we actually measured.`,
        target_play:
          "Drop the absolute immediately, answer directly in <15 words, and replace the universal quantifier with a bounded condition.",
        trap_keywords: extractKeywords(absTarget.phrase, ["boundary", "scope", "measured", "exception"]),
        epistemic_status: "provisional",
      },
      {
        id: "rt_board_cfo",
        persona_id: "board_cfo",
        persona_label: "Board CFO / Skeptical Investor",
        arena_id: "executive_qa",
        vulnerability_type:
          v.missing_denominators.length > 0 ? "missing_denominators" : "general_claim",
        vulnerability_label:
          v.missing_denominators.length > 0 ? "Missing Denominator" : "Unanchored Metric",
        flagged_phrase: denomTarget.phrase,
        flagged_sentence: shortenQuote(denomTarget.sentence),
        attack_prompt: `You cited "${denomTarget.phrase}" ("${shortenQuote(denomTarget.sentence, 105)}"), but gave no denominator, baseline, or timeframe. What was the starting baseline, sample size (n=), and cost to produce that number?`,
        interruption_prompt:
          "Hold on — give me the exact n-size and baseline period before you move to the next slide.",
        track_a_label: "Track A · Direct Answer + Denominator Anchor",
        track_a_counter: `Here is the exact denominator: [N units] measured over [X weeks] against a baseline of [Y], net of [cost/control]. Without that baseline, the headline figure would be misleading.`,
        track_b_label: "Track B · Boundary + Verification Commitment",
        track_b_counter: `I do not have the disaggregated cohort denominator in front of me — I won't guess. I will treat "${denomTarget.phrase}" as directional until we circulate the audited baseline table today.`,
        target_play:
          "Supply numerator, denominator, baseline, and timeframe in one sentence — or explicitly downgrade the figure to directional.",
        trap_keywords: extractKeywords(denomTarget.phrase, ["baseline", "sample", "cohort", "timeframe"]),
        epistemic_status: "provisional",
      },
      {
        id: "rt_scotus_counsel",
        persona_id: "scotus_counsel",
        persona_label: "SCOTUS Oral Argument Justice",
        arena_id: "courtroom_cross_exam",
        vulnerability_type: v.hidden_premises.length > 0 ? "hidden_premises" : "general_claim",
        vulnerability_label: v.hidden_premises.length > 0 ? "Hidden Premise" : "Causal Leap",
        flagged_phrase: premTarget.phrase,
        flagged_sentence: shortenQuote(premTarget.sentence),
        attack_prompt: `Counsel, your argument hinges on "${premTarget.phrase}" ("${shortenQuote(premTarget.sentence, 105)}"). Doesn't that assume the very conclusion you need to prove? What is your limiting principle if a third option exists?`,
        interruption_prompt:
          "Wait — you haven't answered my limiting-principle question. Where does your rule stop?",
        track_a_label: "Track A · Separate Premise + Limiting Principle",
        track_a_counter: `Your Honor, those are two separate questions. Our claim does not require that all alternatives fail; the limiting principle is [specific threshold], beyond which a different approach governs.`,
        track_b_label: "Track B · Concede Third Option + Narrow Rule",
        track_b_counter: `I agree a third path exists when [condition X] holds. We are asking only for the narrower rule covering [condition Y], where the trade-off is directly evidenced.`,
        target_play:
          "Separate the smuggled premise from the core claim and state an explicit limiting principle.",
        trap_keywords: extractKeywords(premTarget.phrase, ["two", "separate", "principle", "narrow"]),
        epistemic_status: "provisional",
      },
      {
        id: "rt_hostile_journalist",
        persona_id: "hostile_journalist",
        persona_label: "Hostile Broadcast Journalist",
        arena_id: "executive_qa",
        vulnerability_type:
          v.absolutes.length > 1
            ? "absolutes"
            : v.missing_denominators.length > 0
              ? "missing_denominators"
              : "general_claim",
        vulnerability_label: "Soundbite Overclaim",
        flagged_phrase: absTarget2.phrase,
        flagged_sentence: shortenQuote(absTarget2.sentence),
        attack_prompt: `Critics hear "${absTarget2.phrase}" in "${shortenQuote(absTarget2.sentence, 100)}" and call it classic hype. Are you overpromising to the public, or can you point to an independent check that backs this up?`,
        interruption_prompt:
          "Viewers want a straight answer — is this independently verified right now or not?",
        track_a_label: "Track A · Plain-Language Fact Anchor",
        track_a_counter: `It is not independently verified at scale yet, and I want to be plain about that. What is verified today is [specific observed result]; the rest is our target, not a guarantee.`,
        track_b_label: "Track B · Reframe Hype Into Testable Standard",
        track_b_counter: `Fair challenge — big adjectives erode trust. Judge us on one observable benchmark by [date]: [concrete metric], published whether it passes or misses.`,
        target_play:
          "Refuse to defend hype; separate verified observation from future target in plain, quotable language.",
        trap_keywords: extractKeywords(absTarget2.phrase, ["verified", "target", "benchmark", "plain"]),
        epistemic_status: "provisional",
      },
      {
        id: "rt_oxford_debate",
        persona_id: "oxford_debate",
        persona_label: "Oxford Debate Opponent",
        arena_id: "formal_debate",
        vulnerability_type:
          v.hidden_premises.length > 0 ? "hidden_premises" : "tradeoff_blindspot",
        vulnerability_label: "Unstated Trade-Off / Binary Frame",
        flagged_phrase: premTarget2.phrase,
        flagged_sentence: shortenQuote(premTarget2.sentence),
        attack_prompt: `My opponent frames this around "${premTarget2.phrase}" ("${shortenQuote(premTarget2.sentence, 100)}"), hiding who pays the downside cost. Why should this house accept your upside while ignoring the failure mode you left unstated?`,
        interruption_prompt:
          "Point of information — name the single biggest cost of your own proposal right now.",
        track_a_label: "Track A · Steelman Downside + Net Comparison",
        track_a_counter: `The real downside cost is [specific cost]. Even after pricing that cost in, our approach outperforms the status quo because the status quo carries [larger documented cost].`,
        track_b_label: "Track B · Concede Trade-Off + Guardrail",
        track_b_counter: `There is a genuine trade-off here — not a free lunch. That is why we pair the rollout with a reversible guardrail: if [stop metric] triggers, we roll back automatically.`,
        target_play:
          "Name the downside cost yourself before the opponent does, then compare it to the status-quo cost or pair it with a stop-rule.",
        trap_keywords: extractKeywords(premTarget2.phrase, ["cost", "trade-off", "status", "guardrail"]),
        epistemic_status: "provisional",
      },
    ];

    const domainKey = String(options.domain || "").trim();
    const domainProfile = DOMAIN_ATTACK_PROFILES[domainKey] || null;
    const finalAttacks = domainProfile
      ? [domainProfile.buildAttack(absTarget), ...attacks.slice(0, 4)]
      : attacks;

    return {
      ...scan,
      generated_at: new Date().toISOString(),
      title: options.title || "Red-Team Talk Scan",
      domain: domainProfile ? domainKey : "",
      attacks: finalAttacks,
    };
  }

  function buildSparringScenario(redTeamResult) {
    if (!redTeamResult || !Array.isArray(redTeamResult.attacks) || redTeamResult.attacks.length === 0) {
      return null;
    }
    const stamp = Date.now();
    const shortTitle =
      String(redTeamResult.title || "Red-Team Talk")
        .trim()
        .slice(0, 42) || "Red-Team Talk";
    return {
      id: `redteam_${stamp}`,
      isCustom: true,
      isRedTeam: true,
      epistemic_status: "provisional",
      promoted_jobs: 0,
      label: `Red-Team: ${shortTitle}`,
      engine: "Engine 3 · Red-Team Adversarial Defense (Provisional)",
      arena_id: redTeamResult.domain || "executive_qa",
      rounds: redTeamResult.attacks.slice(0, 5).map((atk) => ({
        trap: `${atk.persona_label} · ${atk.vulnerability_label} ("${atk.flagged_phrase}")`,
        prompt: atk.attack_prompt,
        interruption_prompt: atk.interruption_prompt,
        target_play: atk.target_play,
        model_response: `${atk.track_a_label}: ${atk.track_a_counter}\n\n${atk.track_b_label}: ${atk.track_b_counter}`,
        trap_keywords: Array.isArray(atk.trap_keywords) ? atk.trap_keywords : [],
      })),
    };
  }

  return {
    CLAIM_BOUNDARY,
    SAMPLE_TALKS,
    DOMAIN_ATTACK_PROFILES,
    scanText,
    generateRedTeam,
    buildSparringScenario,
  };
});
