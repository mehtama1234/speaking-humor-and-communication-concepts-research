# Primary-Source Masterclass Case Studies (8 Multi-Turn Beat-Annotated Breakdowns)

> **Epistemic Status: `provisional` (`0/18` canonical communication jobs promoted).** All 8 masterclasses and all tactical annotations remain provisional until independent human reviewer, learner pilot, and blinded listener outcome gates close (see `analysis/promotion-status.json`).

For the move-first speaking taxonomy and evidence spine, start with [analysis/transcript-backed-concrete-speaking-approaches.md](transcript-backed-concrete-speaking-approaches.md).

## Corpus & Verification Summary

- **Masterclasses:** 8 (2 per primary portal across 4 portals / 4 arenas)
- **Annotated Beats:** 56 (`56/56` = **100.0%** `exact_literal` disk-verified)
- **Builder:** `scripts/build_masterclass_case_studies.py`
- **Structured JSON:** `analysis/masterclass-case-studies.json`
- **Claim Boundary:** Provisional multi-turn primary-source masterclasses (8 case studies across 4 portals; 100% exact_literal disk-verified against raw-material/portals/; 0/18 communication jobs promoted until independent human reviewer, learner pilot, and blinded listener outcome gates close).

| Portal | Arena | Masterclasses | Verified Beats |
|---|---|---:|---:|
| `oyez-scotus` | Courtroom Cross-Exam | 2 | 14/14 |
| `govinfo-congress` | Congressional Hearing | 2 | 14/14 |
| `cpd-debates` | Formal Debate | 2 | 14/14 |
| `millercenter-speeches` | Landmark Keynote | 2 | 14/14 |

## 1. Trump v. Anderson: Surviving the Extreme Hypothetical

- **ID:** `mc-01-scotus-trump-v-anderson` | **Portal:** `oyez-scotus` (Courtroom Cross-Exam) | **Status:** `provisional` (`0/18` promoted)
- **Exchange:** Chief Justice Roberts vs. Jonathan F. Mitchell (SCOTUS Oral Argument, Feb 8, 2024)
- **Primary Source:** `raw-material/portals/oyez-scotus/clean/scotus-2023-23-719.txt` (turns: `raw-material/portals/oyez-scotus/turns/scotus-2023-23-719.json`)
- **Executive Takeaway:** Answer an extreme edge-case hypothetical directly in word one, concede its unlikeliness without surrendering the governing rule, and anchor the boundary to a settled analogy.
- **Non-Fit Boundary:** Do not use bright-line doctrinal refusal in collaborative product discovery or relationship repair where flexibility is more valuable than a rigid limiting principle.

### Beat 1 (`mc-01-b01`) — John G. Roberts, Jr. · Extreme Edge-Case Hypothetical

- **Turn:** `4` (220.17s–243.87s) | **Offsets:** `chars 3488..3783` (lines `9..9`) | **Mode:** `exact_literal`
- **Move Family:** `question_hook` (Direct Listener Question) | **Canonical Job:** `question`

> "Counsel, what if somebody came into a state secretary of state's office and said, I took the oath specified in Section 3, I participated in an insurrection, and I want to be on the ballot? Can the --does the secretary of state have the authority in that situation to say no, you're disqualified?"

- **Predict the Next Move:** You are Chief Justice Roberts testing counsel's bright-line rule that states cannot enforce Section 3. How do you stress-test the rule's boundary immediately?
  - **Actual Choice (`b`):** Construct a worst-case 'admitted insurrectionist' hypothetical and force a binary authority answer. — Actual move: removing factual ambiguity forces counsel to defend the pure legal principle.
- **Why It Worked:** Roberts strips away every factual dispute by positing a candidate who openly admits taking the oath and participating in an insurrection. That isolates the pure legal rule and forces counsel to commit to a clear yes-or-no boundary.
- **Two-Track Lens:** Questioner Track: isolate the pure principle (Track A) by removing factual noise (Track B). Counsel must answer the narrow binary first before explaining the constitutional standard.

### Beat 2 (`mc-01-b02`) — Jonathan F. Mitchell · Direct Word-One Answer + Precedent Anchor

- **Turn:** `5` (243.87s–303.12s) | **Offsets:** `chars 3807..4102` (lines `11..11`) | **Mode:** `exact_literal`
- **Move Family:** `contrast_reframe` (Contrast & Reframe) | **Canonical Job:** `answer_or_response`

> "No, the secretary of state could not do that, consistent with Term Limits, because even if the candidate is an admitted insurrectionist, Section 3 still allows the candidate to run for office and even win election to office and then see whether Congress lifts that disability after the election."

- **Predict the Next Move:** Roberts just hit you with the hardest possible hypothetical ('admitted insurrectionist'). As counsel, what is your highest-leverage opening beat?
  - **Actual Choice (`a`):** Answer 'No' in word one, cite Term Limits immediately, and explain why the Constitution defers disqualification until holding office. — Actual move: biting the bullet in word one preserves credibility and keeps the bright-line rule intact.
- **Why It Worked:** Mitchell answers 'No' in the very first word, signaling total command of his rule's consequences. He immediately grounds the counterintuitive outcome in precedent (Term Limits) and the constitutional text's waiver mechanism.
- **Two-Track Lens:** Two-Track Defense: Track A = crisp 'No' answering the hypothetical directly; Track B = governing constitutional rule (Congressional waiver timeline under Section 3).

### Beat 3 (`mc-01-b03`) — John G. Roberts, Jr. · Probability Pressure Lock

- **Turn:** `6` (303.12s–317.00s) | **Offsets:** `chars 4957..5178` (lines `13..13`) | **Mode:** `exact_literal`
- **Move Family:** `question_hook` (Direct Listener Question) | **Canonical Job:** `question`

> "Well, even though it's pretty unlikely or at least would be difficult for an individual who says, you know, I --I am an insurrectionist and I had taken the oath, that would require two -thirds of votes in Congress, right?"

- **Predict the Next Move:** Counsel just stood firm on the Congressional waiver timeline. How does Roberts tighten the vise on the real-world plausibility of that waiver?
  - **Actual Choice (`b`):** Pin counsel to the steep two-thirds Congressional threshold with a closed confirmation tag ('right?'). — Actual move: forcing a small factual admission sets up the next credibility challenge.
- **Why It Worked:** Roberts narrows the exchange to an undeniable constitutional fact—a two-thirds vote in Congress—ending with a crisp confirmation tag ('right?'). This compels counsel to agree on the record before Roberts tests its practical absurdity.
- **Two-Track Lens:** Questioner Ladder: lock an undisputed micro-fact (Track A: two-thirds threshold) so the next turn can press the practical implication (Track B: unlikeliness).

### Beat 4 (`mc-01-b04`) — Jonathan F. Mitchell · One-Word Zero-Friction Concession

- **Turn:** `7` (317.00s–317.58s) | **Offsets:** `chars 5202..5210` (lines `15..15`) | **Mode:** `exact_literal`
- **Move Family:** `compression_headline` (Headline Compression) | **Canonical Job:** `answer_or_response`

> "Correct."

- **Predict the Next Move:** Roberts just asked an indisputable factual question ('that would require two-thirds of votes in Congress, right?'). How should counsel respond?
  - **Actual Choice (`c`):** Concede cleanly in a single word: 'Correct.' — Actual move: a one-word concession signals composure and builds trust for the pivot ahead.
- **Why It Worked:** A single-word 'Correct.' eliminates friction and demonstrates intellectual honesty. Never fight an indisputable premise; concede it instantaneously so your next boundary carries maximum weight.
- **Two-Track Lens:** Two-Track Discipline: when Track A is an indisputable fact, grant it in one word and hold your fire for the Track B legal standard.

### Beat 5 (`mc-01-b05`) — John G. Roberts, Jr. · Deadpan Skepticism Tag

- **Turn:** `8` (317.58s–320.91s) | **Offsets:** `chars 5234..5274` (lines `17..17`) | **Mode:** `exact_literal`
- **Move Family:** `compression_headline` (Headline Compression) | **Canonical Job:** `contrast_or_disagreement`

> "Well, that's a pretty unlikely scenario."

- **Predict the Next Move:** Counsel just conceded 'Correct.' How does Roberts crystallize the practical vulnerability of counsel's rule without asking a long question?
  - **Actual Choice (`a`):** Drop a six-word deadpan summary ('Well, that's a pretty unlikely scenario.') and let silence do the work. — Actual move: minimalist understatement forces counsel to bridge the gap between theory and common sense.
- **Why It Worked:** Six understated words apply far more pressure than an angry tirade. By simply naming the improbability and pausing, Roberts hands counsel the burden of proving why probability is legally irrelevant.
- **Two-Track Lens:** Adversarial Understatement: a short, calm observation pressures the responder to separate empirical likelihood (Track A) from legal authority (Track B).

### Beat 6 (`mc-01-b06`) — Jonathan F. Mitchell · Concede-Unlikeliness + Constitutional Analogy Pivot

- **Turn:** `9` (320.91s–351.68s) | **Offsets:** `chars 5298..5669` (lines `19..19`) | **Mode:** `exact_literal`
- **Move Family:** `concession_pivot` (Concession Before Pivot) | **Canonical Job:** `correction_or_reframe`

> "It may be unlikely, but no secretary of state is permitted to predict the likelihood of a waiver because, in doing so, they're adding a new qualification to the ability to run for Congress. And the proper analogy, Mr. Chief Justice, is to state residency laws because the Constitution says that a member of Congress must inhabit the state that he represents when elected."

- **Predict the Next Move:** Roberts just said, 'Well, that's a pretty unlikely scenario.' How do you neutralize the probability objection and seize the frame?
  - **Actual Choice (`b`):** Concede 'It may be unlikely,' reframe probability prediction as an unlawful extra qualification, and anchor to state residency laws. — Actual move: conceding the factual odds frees you to pivot to a familiar, settled constitutional analogy.
- **Why It Worked:** Mitchell uses a textbook Concession Before Pivot ('It may be unlikely, but...') to refuse the probability scoreboard entirely. Introducing the state-residency analogy maps an unfamiliar Section 3 dispute onto settled election law the Court already accepts.
- **Two-Track Lens:** Two-Track Separation: Track A concedes empirical unlikeliness ('It may be unlikely'); Track B reframes who has institutional authority to predict future compliance.

### Beat 7 (`mc-01-b07`) — Jonathan F. Mitchell · Precise Limiting Principle

- **Turn:** `13` (367.56s–414.16s) | **Offsets:** `chars 6259..6673` (lines `27..27`) | **Mode:** `exact_literal`
- **Move Family:** `uncertainty_boundary` (Honest Boundary & Qualification) | **Canonical Job:** `qualification_or_boundary`

> "Well, the question would be is that person going to inhabit the state when the election is held. So, if the candidate makes clear, perhaps through a sworn declaration or through his own statements, that he has no intention of relocating to that state before Election Day, then the secretary of state would be enforcing an extant constitutional qualification rather than enforcing a new state-imposed qualification."

- **Predict the Next Move:** Roberts just flipped your own residency analogy back on you (an Indiana resident running in Illinois). How do you preserve credibility without breaking your rule?
  - **Actual Choice (`c`):** Draw a clean limiting principle: enforcing an existing deadline when the candidate disclaims compliance vs. inventing an earlier deadline. — Actual move: drawing an exact boundary shows the rule is principled, not absolutist.
- **Why It Worked:** Rather than over-claiming, Mitchell articulates a crisp limiting principle: a state may enforce an extant constitutional qualification when impossibility is sworn, but may never move the constitutional deadline earlier.
- **Two-Track Lens:** Boundary Calibration: Track A grants the narrow edge case (sworn non-relocation); Track B reinforces the core contrast ('extant constitutional qualification' vs. 'new state-imposed qualification').

## 2. Gonzalez v. Google: Drawing the Line Under Socratic Fire

- **ID:** `mc-02-scotus-gonzalez-v-google` | **Portal:** `oyez-scotus` (Courtroom Cross-Exam) | **Status:** `provisional` (`0/18` promoted)
- **Exchange:** Justices Kagan & Alito vs. Eric Schnapper (SCOTUS Oral Argument, Feb 21, 2023)
- **Primary Source:** `raw-material/portals/oyez-scotus/clean/scotus-2022-21-1333.txt` (turns: `raw-material/portals/oyez-scotus/turns/scotus-2022-21-1333.json`)
- **Executive Takeaway:** When cross-examiners expose a slippery slope in a technical rule, separating factual admission from statutory scope only survives if you state an unmistakable line.
- **Non-Fit Boundary:** Do not use rapid-fire Socratic line-drawing in psychological-safety coaching or early brainstorming where forcing premature binary boundaries suppresses exploration.

### Beat 1 (`mc-02-b01`) — Elena Kagan · Steelman-Then-Generalize Stress Test

- **Turn:** `21` (592.96s–632.50s) | **Offsets:** `chars 8890..9222` (lines `43..43`) | **Mode:** `exact_literal`
- **Move Family:** `concession_pivot` (Concession Before Pivot) | **Canonical Job:** `contrast_or_disagreement`

> "You know, I take the point that there are a lot of algorithms that are not going to produce pro-ISIS content and that won't create a problem under this statute, but maybe they'll produce defamatory content or maybe they'll produce content that violates some other law. And your -- your argument can't be limited to this one statute."

- **Predict the Next Move:** As Justice Kagan, counsel just argued that most neutral algorithms won't trigger terrorism liability. How do you widen the frame to expose systemic risk?
  - **Actual Choice (`a`):** Concede counsel's narrow point on ISIS, then generalize the rule to defamation and every other speech law. — Actual move: steelmanning the narrow case makes the systemic blast-radius objection far harder to dodge.
- **Why It Worked:** Kagan begins by validating counsel's narrow point ('I take the point...') before expanding the blast radius to defamation and other speech statutes. Steelmanning first disarms defensiveness and forces counsel to defend the rule at full scale.
- **Two-Track Lens:** Questioner Concession-Pivot: Track A acknowledges counsel's narrow terrorism point; Track B widens the scoreboard to every speech-organizing algorithm.

### Beat 2 (`mc-02-b02`) — Eric Schnapper · Live Self-Correction + Scope Narrowing

- **Turn:** `22` (632.50s–699.41s) | **Offsets:** `chars 9773..10015` (lines `45..45`) | **Mode:** `exact_literal`
- **Move Family:** `uncertainty_boundary` (Honest Boundary & Qualification) | **Canonical Job:** `repair_or_self_correction`

> "The defendant's not responsible -- or excuse me -- the defense applies to the video itself that you saw. The question would be whether the thumbnail was actionable. And under -- in most circumstances, thumbnails aren't going to be actionable."

- **Predict the Next Move:** Kagan just expanded your rule to defamation across the whole web. Mid-sentence you start to say 'not responsible' instead of 'defense applies.' What is your best recovery?
  - **Actual Choice (`b`):** Self-correct crisply ('or excuse me -- the defense applies'), then narrow liability strictly to whether the thumbnail itself is actionable. — Actual move: instant precision repair preserves rigor while isolating the actionable unit.
- **Why It Worked:** Schnapper catches his own terminology slip in real time ('or excuse me -- the defense applies') and separates the underlying third-party video from the platform's thumbnail. Tightening the unit of analysis attempts to contain Kagan's blast radius.
- **Two-Track Lens:** Two-Track Separation: Track A = underlying third-party video (protected by statute); Track B = platform-generated thumbnail (tested separately for actionability).

### Beat 3 (`mc-02-b03`) — Samuel A. Alito, Jr. · Binary Baseline Reduction

- **Turn:** `23` (699.41s–718.27s) | **Offsets:** `chars 10336..10564` (lines `47..47`) | **Mode:** `exact_literal`
- **Move Family:** `question_hook` (Direct Listener Question) | **Canonical Job:** `question`

> "I suppose that Google could -- YouTube could display these thumbnails purely at random. But, if it does anything than displaying them purely at random, isn't it organizing and presenting information to people who access YouTube?"

- **Predict the Next Move:** As Justice Alito, counsel is trying to carve out thumbnails from traditional publishing. How do you collapse that distinction into a single binary question?
  - **Actual Choice (`b`):** Contrast 'purely at random' against 'anything other than random' and ask whether that is organizing and presenting information. — Actual move: a clean binary baseline forces counsel to admit that every non-random feed organizes speech.
- **Why It Worked:** Alito reduces a complex machine-learning problem to a stark binary: 'purely at random' versus 'anything than displaying them purely at random.' That makes the affirmative answer ('organizing and presenting information') virtually inescapable.
- **Two-Track Lens:** Cross-Exam Funnel: establish an inescapable factual baseline (Track A: non-random = organizing) before linking it to the statutory trigger (Track B: publishing).

### Beat 4 (`mc-02-b04`) — Eric Schnapper · Immediate 'Yes, But' Separation

- **Turn:** `24` (718.27s–720.16s) | **Offsets:** `chars 10582..10593` (lines `49..49`) | **Mode:** `exact_literal`
- **Move Family:** `concession_pivot` (Concession Before Pivot) | **Canonical Job:** `answer_or_response`

> "Yes, but --"

- **Predict the Next Move:** Alito just asked an inescapable factual question ('isn't it organizing and presenting information?'). How do you answer without surrendering the legal conclusion?
  - **Actual Choice (`c`):** Grant the factual 'Yes' immediately and signal the statutory pivot ('Yes, but --'). — Actual move: acknowledging the fact while immediately signaling a scope boundary prevents a silent trap.
- **Why It Worked:** Schnapper avoids denying the obvious by saying 'Yes' in word one, while immediately attaching 'but --' to prevent the factual concession from being treated as a legal surrender.
- **Two-Track Lens:** Two-Track Reflex: 'Yes' satisfies Track A (factual truth) while 'but' opens Track B (statutory boundary).

### Beat 5 (`mc-02-b05`) — Eric Schnapper · Statutory Scope Carve-Out

- **Turn:** `26` (720.88s–723.31s) | **Offsets:** `chars 10645..10700` (lines `53..53`) | **Mode:** `exact_literal`
- **Move Family:** `contrast_reframe` (Contrast & Reframe) | **Canonical Job:** `qualification_or_boundary`

> "-- that doesn't put it within the scope of the statute."

- **Predict the Next Move:** Alito yielded for a split second ('All right.'). You have one short clause to complete your 'Yes, but' boundary. What must it establish?
  - **Actual Choice (`a`):** Explicitly separate organizing information from statutory coverage: '-- that doesn't put it within the scope of the statute.' — Actual move: naming the statutory scope boundary cleanly separates fact from legal immunity.
- **Why It Worked:** In nine crisp words, Schnapper completes the separation between factual conduct (organizing information) and statutory immunity ('within the scope of the statute'). Keeping the Track B boundary short makes it survivable during fast judicial cross-fire.
- **Two-Track Lens:** Track B Completion: always make your post-'but' legal boundary a single punchy clause so it lands even under rapid-fire interruption.

### Beat 6 (`mc-02-b06`) — Samuel A. Alito, Jr. · Statutory Term Pin

- **Turn:** `27` (723.31s–727.43s) | **Offsets:** `chars 10724..10775` (lines `55..55`) | **Mode:** `exact_literal`
- **Move Family:** `question_hook` (Direct Listener Question) | **Canonical Job:** `question`

> "Well, does that -- does that constitute publishing?"

- **Predict the Next Move:** Counsel just claimed organizing information falls outside the statute's scope. As Alito, what five-word follow-up pins counsel straight back to the statutory text?
  - **Actual Choice (`b`):** Pin directly to the statutory verb: 'Well, does that -- does that constitute publishing?' — Actual move: returning straight to the statutory verb ('publishing') tests whether the carve-out is coherent.
- **Why It Worked:** Alito refuses to accept an abstract 'outside the scope' assertion and pulls the exchange directly back to the single operative statutory word: 'publishing.' Short, verb-anchored follow-ups expose whether a speaker's boundary is real.
- **Two-Track Lens:** Counter-Move to Weak Track B: when a responder asserts a boundary without proving it, pin them back to the exact operative definition ('does that constitute publishing?').

### Beat 7 (`mc-02-b07`) — Samuel A. Alito, Jr. · Line-Drawing Verdict Signpost

- **Turn:** `33` (750.63s–757.56s) | **Offsets:** `chars 11165..11286` (lines `67..67`) | **Mode:** `exact_literal`
- **Move Family:** `explicit_signpost` (Explicit Structural Signpost) | **Canonical Job:** `contrast_or_disagreement`

> "Well, that's a different question, though, isn't it? I -- I don't know where you're drawing the line. That's the problem."

- **Predict the Next Move:** Counsel admitted thumbnails are 'publishing' and then stumbled trying to separate 'encouraging' from 'organizing.' How does Alito name the exact failure mode?
  - **Actual Choice (`c`):** Diagnose the exact gap cleanly: 'Well, that's a different question, though, isn't it? I -- I don't know where you're drawing the line. That's the problem.' — Actual move: naming the missing limiting principle gives the courtroom—and the listener—a crystal-clear diagnosis.
- **Why It Worked:** Alito delivers a masterclass in diagnostic signposting: he separates the shifted topic ('that's a different question') and names the exact structural defect ('I don't know where you're drawing the line. That's the problem.').
- **Two-Track Lens:** Diagnostic Counter-Move: 'Thank you for Track B—now show me the exact line on Track A.' A Two-Track defense collapses if your Track B boundary lacks a crisp decision rule.

## 3. Senate Foreign Relations: Binary Record-Lock vs. Two-Track Defense

- **ID:** `mc-03-senate-blinken-fy25` | **Portal:** `govinfo-congress` (Congressional Hearing) | **Status:** `provisional` (`0/18` promoted)
- **Exchange:** Sen. Ted Cruz vs. Sec. Antony Blinken (U.S. Senate Hearing, May 21, 2024)
- **Primary Source:** `raw-material/portals/govinfo-congress/clean/chrg-118shrg57701.txt` (turns: `raw-material/portals/govinfo-congress/turns/chrg-118shrg57701.json`)
- **Executive Takeaway:** Under a hostile binary yes/no demand, deliver the direct answer in beat one before separating the loaded premise—and never mirror an interrogator's inflammatory adjectives.
- **Non-Fit Boundary:** Do not use sharp clock-reclaim cutoffs ('I am not interested in a speech') in peer negotiations or team retrospectives where relational trust must survive the meeting.

### Beat 1 (`mc-03-b01`) — Senator Cruz · Hard Floor-Reclaim Cutoff

- **Turn:** `192` | **Offsets:** `chars 139444..139476` (lines `385..385`) | **Mode:** `exact_literal`
- **Move Family:** `explicit_signpost` (Explicit Structural Signpost) | **Canonical Job:** `transition_or_structure`

> "I am not interested in a speech."

- **Predict the Next Move:** As Senator Cruz on a tight 5-minute Senate clock, the witness just started a broad policy explanation. How do you reclaim control of the floor immediately?
  - **Actual Choice (`b`):** Cut off the narrative cleanly in seven words: 'I am not interested in a speech.' — Actual move: a blunt, short floor-reclaim signals to the room that the clock belongs to the questioner.
- **Why It Worked:** Seven clipped words halt a narrative pivot cold. In time-boxed hearings, identifying the witness's response as 'a speech' frames any long answer as evasion and resets the floor to the questioner's terms.
- **Two-Track Lens:** Questioner Clock Control: cut off Track B narrative early so the witness is forced to confront Track A on the record.

### Beat 2 (`mc-03-b02`) — Mr. Blinken · Fairness Mirror Pushback

- **Turn:** `193` | **Offsets:** `chars 139491..139531` (lines `387..387`) | **Mode:** `exact_literal`
- **Move Family:** `contrast_reframe` (Contrast & Reframe) | **Canonical Job:** `correction_or_reframe`

> "If you do not want to hear my answer----"

- **Predict the Next Move:** The senator just cut you off with 'I am not interested in a speech.' How do you push back on the cutoff without losing composure?
  - **Actual Choice (`a`):** Hold a calm fairness mirror: 'If you do not want to hear my answer----' — Actual move: naming the cutoff calmly signals to third-party observers that you are willing to answer if permitted.
- **Why It Worked:** Blinken avoids shouting and calmly surfaces the procedural asymmetry ('If you do not want to hear my answer'). Even when interrupted, that single clause frames the witness as composed and willing to engage.
- **Two-Track Lens:** Witness Composure Check: briefly flag an unfair cutoff, then be ready to deliver Track A in a single word on the very next beat.

### Beat 3 (`mc-03-b03`) — Senator Cruz · Binary Record-Lock Demand

- **Turn:** `194` | **Offsets:** `chars 139547..139650` (lines `389..389`) | **Mode:** `exact_literal`
- **Move Family:** `question_hook` (Direct Listener Question) | **Canonical Job:** `question`

> "Did you offer the location of senior Hamas officials if they did not invade Rafah? That is a yes or no."

- **Predict the Next Move:** The witness pushed back on your cutoff. As Senator Cruz, how do you force a crisp, clip-ready commitment on the specific Washington Post allegation?
  - **Actual Choice (`c`):** Deliver one sharp factual question and lock the format: 'That is a yes or no.' — Actual move: a single-proposition question plus an explicit binary constraint maximizes accountability.
- **Why It Worked:** Cruz distills the allegation into one concrete, falsifiable proposition ('Did you offer the location of senior Hamas officials if they did not invade Rafah?') and immediately locks the format ('That is a yes or no.').
- **Two-Track Lens:** Binary Record Lock: forces Track A to the front of the witness's next sentence so any detour reads immediately as dodging.

### Beat 4 (`mc-03-b04`) — Mr. Blinken · Beat-One 'No' + Conditional Premise Separation

- **Turn:** `195` | **Offsets:** `chars 139665..139747` (lines `391..391`) | **Mode:** `exact_literal`
- **Move Family:** `concession_pivot` (Concession Before Pivot) | **Canonical Job:** `answer_or_response`

> "If we--no. If we had the locations, of course, we would provide them irrespective."

- **Predict the Next Move:** Cruz just demanded 'That is a yes or no' on whether you offered Hamas leaders' locations as leverage. What is the strongest Two-Track witness move?
  - **Actual Choice (`b`):** Deliver the crisp 'no' immediately, then separate the false premise ('If we had the locations, of course, we would provide them irrespective.'). — Actual move: answering Track A first earns the air to dismantle the underlying premise in Track B.
- **Why It Worked:** Blinken catches himself mid-start ('If we--') and pivots straight into a crisp 'no' before delivering the premise-breaking sentence in just twelve words. Answering Track A first neutralizes the evasion charge and lands Track B cleanly.
- **Two-Track Lens:** Textbook Two-Track Separation: Track A = crisp 'no'; Track B = exposes the hidden presupposition ('If we had the locations, of course, we would provide them irrespective.').

### Beat 5 (`mc-03-b05`) — Senator Cruz · Escalated Paraphrase Trap

- **Turn:** `196` | **Offsets:** `chars 139763..139923` (lines `393..393`) | **Mode:** `exact_literal`
- **Move Family:** `contrast_reframe` (Contrast & Reframe) | **Canonical Job:** `persuasion_or_advocacy`

> "So this statement--you are saying the Post got it totally wrong, it is utterly false, and anyone who said to the contrary was lying and perjuring themselves----"

- **Predict the Next Move:** Blinken just answered 'no' cleanly. As Senator Cruz, how do you try to turn a factual denial into a headline clash with the press and anonymous sources?
  - **Actual Choice (`b`):** Escalate the witness's neutral 'no' into extreme words ('utterly false', 'lying and perjuring themselves') to bait an overstatement. — Actual move: extreme paraphrase traps tempt witnesses either to accept loaded words or look defensive rejecting them.
- **Why It Worked:** Cruz stacks three escalating intensifiers ('totally wrong', 'utterly false', 'lying and perjuring themselves') onto Blinken's simple 'no.' If the witness agrees, he looks hyperbolic; if he hedges, he looks like he's walking back his denial.
- **Two-Track Lens:** Loaded Paraphrase Trap: bundles a factual denial (Track A) with inflammatory characterizations (Track B) to force the witness onto extreme language.

### Beat 6 (`mc-03-b06`) — Mr. Blinken · De-Escalated Word Replacement + Action Anchor

- **Turn:** `197` | **Offsets:** `chars 139938..140114` (lines `395..395`) | **Mode:** `exact_literal`
- **Move Family:** `uncertainty_boundary` (Honest Boundary & Qualification) | **Canonical Job:** `correction_or_reframe`

> "That statement is incorrect. We have done and we will continue to do everything we can to, if we can do it, develop the information and share the information. I wish we had it."

- **Predict the Next Move:** Cruz just tried to put 'lying and perjuring themselves' in your mouth. How do you hold your denial without accepting his inflammatory framing?
  - **Actual Choice (`b`):** Replace his loaded adjectives with calm precision ('That statement is incorrect.'), state what you are doing, and close with a human anchor ('I wish we had it.'). — Actual move: calm word replacement holds the factual line while refusing the emotional bait.
- **Why It Worked:** Blinken strips out every loaded adjective ('lying', 'perjuring') and replaces them with four measured words: 'That statement is incorrect.' Closing with 'I wish we had it' reframes the issue around shared intent rather than partisan combat.
- **Two-Track Lens:** Two-Track Vocabulary Control: Track A holds the firm factual denial ('incorrect'); Track B refuses the loaded motive accusation ('lying/perjuring').

### Beat 7 (`mc-03-b07`) — Mr. Blinken · Record-Scoped Calibration

- **Turn:** `201` | **Offsets:** `chars 140473..140570` (lines `403..403`) | **Mode:** `exact_literal`
- **Move Family:** `uncertainty_boundary` (Honest Boundary & Qualification) | **Canonical Job:** `qualification_or_boundary`

> "As you have read it to me, Senator, it is not--it is not accurate. It does not reflect the facts."

- **Predict the Next Move:** Cruz tries the exact same escalation trap a second time ('an utter and complete lie----'). How do you close the exchange with surgical discipline?
  - **Actual Choice (`a`):** Scope your answer strictly to what was read aloud ('As you have read it to me, Senator, it is not accurate. It does not reflect the facts.'). — Actual move: scoping to the text read in the room protects accuracy while standing completely firm.
- **Why It Worked:** Adding the six-word scope boundary 'As you have read it to me, Senator' protects Blinken against unread parts of the article while delivering an unmistakable, calm rebuttal ('It does not reflect the facts.').
- **Two-Track Lens:** Precision Boundary: Track A scopes strictly to the excerpt read aloud; Track B maintains calm, non-inflammatory factual firmness.

## 4. Senate Oversight: Exhibit-Anchored Cross-Exam & Honest Scope Boundaries

- **ID:** `mc-04-senate-risky-research` | **Portal:** `govinfo-congress` (Congressional Hearing) | **Status:** `provisional` (`0/18` promoted)
- **Exchange:** Sen. Rand Paul vs. Dr. Carrie Wolinetz (U.S. Senate Hearing, July 11, 2024)
- **Primary Source:** `raw-material/portals/govinfo-congress/clean/chrg-118shrg56403.txt` (turns: `raw-material/portals/govinfo-congress/turns/chrg-118shrg56403.json`)
- **Executive Takeaway:** When pinned by a specific documentary exhibit, honest uncertainty calibration plus a precise organizational boundary earns the questioner's own concession.
- **Non-Fit Boundary:** Do not hide behind organizational silos when you actually owned the decision; scope boundaries only build credibility when they are factually accurate and verifiable.

### Beat 1 (`mc-04-b01`) — Senator Paul · Exhibit-Anchored Precision Pin

- **Turn:** `128` | **Offsets:** `chars 92642..92803` (lines `257..257`) | **Mode:** `exact_literal`
- **Move Family:** `question_hook` (Direct Listener Question) | **Canonical Job:** `question`

> "This is a very specific meeting though, it's called in this email, weekly dual use research of concern, gain of function meeting. Did you attend those routinely?"

- **Predict the Next Move:** The witness just gave a broad answer ('I participated in many groups'). As Senator Paul holding a real email, how do you narrow the frame immediately?
  - **Actual Choice (`b`):** Anchor to the exact exhibit title ('weekly dual use research of concern, gain of function meeting') and ask a direct attendance question. — Actual move: quoting a specific document title forces the witness out of generalities into verifiable fact.
- **Why It Worked:** Paul counters a broad generality with a named documentary artifact ('it's called in this email, weekly dual use research of concern, gain of function meeting'). Specific exhibit language collapses vague testimony into a concrete yes/no test.
- **Two-Track Lens:** Exhibit Lock: quoting exact document language prevents Track B generalization and forces a verifiable Track A response.

### Beat 2 (`mc-04-b02`) — Dr. Wolinetz · Calibrated Honest Uncertainty

- **Turn:** `129` | **Offsets:** `chars 92819..92932` (lines `259..259`) | **Mode:** `exact_literal`
- **Move Family:** `uncertainty_boundary` (Honest Boundary & Qualification) | **Canonical Job:** `qualification_or_boundary`

> "I don't recall a meeting called that. Although it's quite possible I was involved. That name doesn't ring a bell."

- **Predict the Next Move:** Senator Paul just read a specific meeting title from an email you don't have in front of you. How do you avoid both a perjury trap and sounding evasive?
  - **Actual Choice (`b`):** Say 'I don't recall a meeting called that' while honestly acknowledging 'Although it's quite possible I was involved. That name doesn't ring a bell.' — Actual move: separating memory of a title from possible involvement is candid, accurate, and non-defensive.
- **Why It Worked:** Wolinetz models textbook uncertainty calibration: she states what she does not remember ('a meeting called that') without over-denying ('it's quite possible I was involved'). Candor under oath disarms gotcha framing.
- **Two-Track Lens:** Calibrated Two-Track: Track A states exact memory boundary ('don't recall that name'); Track B preserves good-faith openness ('quite possible I was involved').

### Beat 3 (`mc-04-b03`) — Senator Paul · Function-Over-Label Follow-Up

- **Turn:** `130` | **Offsets:** `chars 92948..93052` (lines `261..261`) | **Mode:** `exact_literal`
- **Move Family:** `question_hook` (Direct Listener Question) | **Canonical Job:** `question`

> "This would be a meeting to discuss things that might be gain-of-function. Did you attend those meetings?"

- **Predict the Next Move:** The witness said the specific meeting title doesn't ring a bell. As Senator Paul, how do you bypass the label objection and test the substance?
  - **Actual Choice (`a`):** Strip away the title and ask about the function: 'This would be a meeting to discuss things that might be gain-of-function. Did you attend those meetings?' — Actual move: shifting from title to function prevents semantic dodging.
- **Why It Worked:** Paul smoothly pivots from the meeting's title to its substantive purpose ('discuss things that might be gain-of-function'). That tests whether the witness's memory gap is merely lexical or genuinely institutional.
- **Two-Track Lens:** Questioner Counter-Move: when a witness qualifies on a label (Track A), re-ask using the underlying function (Track B).

### Beat 4 (`mc-04-b04`) — Dr. Wolinetz · Institutional Scope Boundary

- **Turn:** `131` | **Offsets:** `chars 93068..93200` (lines `263..263`) | **Mode:** `exact_literal`
- **Move Family:** `uncertainty_boundary` (Honest Boundary & Qualification) | **Canonical Job:** `qualification_or_boundary`

> "Not if they were meetings at the level of an individual NIH institute to review research. I was not at all involved in that process."

- **Predict the Next Move:** Paul just pivoted from the meeting name to its function ('discuss things that might be gain-of-function'). How do you give a crisp, verifiable answer?
  - **Actual Choice (`b`):** Give a conditional institutional boundary: 'Not if they were meetings at the level of an individual NIH institute to review research. I was not at all involved in that process.' — Actual move: a clear structural rule explains *why* you wouldn't be there and gives the senator a testable hypothesis.
- **Why It Worked:** Wolinetz replaces vague uncertainty with a crisp, verifiable institutional boundary (office-wide policy vs. individual NIH institute review). Notice how she answers in word one ('Not if...') and ends with an unambiguous fact ('I was not at all involved in that process.').
- **Two-Track Lens:** Two-Track Structural Boundary: Track A = clear conditional 'Not if...'; Track B = verifiable institutional scope ('individual NIH institute' vs. central office).

### Beat 5 (`mc-04-b05`) — Senator Paul · Roster Verification Test

- **Turn:** `132` | **Offsets:** `chars 93216..93404` (lines `265..265`) | **Mode:** `exact_literal`
- **Move Family:** `question_hook` (Direct Listener Question) | **Canonical Job:** `example_or_case`

> "This is an email. It's from Theresa, I do not know how you pronounce it, Hauguel. Let's see, an Irene Lewinski, Dennis Dixon, Linda Lambert, David Spiro. Are you familiar with those names?"

- **Predict the Next Move:** The witness just offered a testable institutional hypothesis (individual NIH institute level). As Senator Paul holding the email, how do you verify it on the spot?
  - **Actual Choice (`c`):** Read the exact attendee roster from the email and ask if she recognizes those names. — Actual move: testing the witness's scope boundary against real names on the exhibit immediately verifies who owned the meeting.
- **Why It Worked:** Paul uses the email's actual attendee list to test Wolinetz's institutional boundary in real time. Grounding cross-examination in verifiable names turns an adversarial clash into concrete fact-finding.
- **Two-Track Lens:** Exhibit Verification: test the witness's Track B scope claim directly against primary-source metadata (the email's sender and recipients).

### Beat 6 (`mc-04-b06`) — Dr. Wolinetz · Crisp Fact Identification

- **Turn:** `133` | **Offsets:** `chars 93420..93519` (lines `267..267`) | **Mode:** `exact_literal`
- **Move Family:** `compression_headline` (Headline Compression) | **Canonical Job:** `answer_or_response`

> "I believe those are all employees of National Institute of Allergy and Infectious Diseases (NIAID)."

- **Predict the Next Move:** Paul just read five specific names from the email. You recognize their exact agency home. How should you answer?
  - **Actual Choice (`a`):** Identify their exact institute in one clean sentence: 'I believe those are all employees of National Institute of Allergy and Infectious Diseases (NIAID).' — Actual move: a crisp, accurate identification confirms your institutional boundary without a single wasted word.
- **Why It Worked:** In thirteen words, Wolinetz confirms the exact institute (NIAID) that proves her prior scope boundary. Notice the subtle epistemic discipline ('I believe') paired with decisive factual utility.
- **Two-Track Lens:** Earned Credibility: when Track A facts directly confirm your Track B boundary, deliver them cleanly and stop talking.

### Beat 7 (`mc-04-b07`) — Senator Paul · Confirmed-Boundary Summary

- **Turn:** `134` | **Offsets:** `chars 93535..93635` (lines `269..269`) | **Mode:** `exact_literal`
- **Move Family:** `explicit_signpost` (Explicit Structural Signpost) | **Canonical Job:** `qualification_or_boundary`

> "OK. You think this meeting may have occurred within NIAID and you might not have participated in it?"

- **Predict the Next Move:** The witness just identified all five email names as NIAID employees, confirming her scope boundary. As Senator Paul, how do you close the loop cleanly on the record?
  - **Actual Choice (`b`):** Summarize the verified boundary clearly ('OK. You think this meeting may have occurred within NIAID and you might not have participated in it?') to lock the record and pivot. — Actual move: acknowledging a verified boundary builds the questioner's fairness while preserving the NIAID lead for the next line of inquiry.
- **Why It Worked:** Paul models disciplined cross-examination: once the exhibit confirms the witness's boundary, he summarizes it accurately on the record ('occurred within NIAID')—which both validates fairness and pins responsibility to the right agency.
- **Two-Track Lens:** Resolution Payoff: honest Track A uncertainty + verifiable Track B scope boundary actually converted an adversarial interrogator into summarizing your defense for the record.

## 5. 2012 Debate: Trap-Setting, Live Fact-Check & Two-Track Recovery

- **ID:** `mc-05-debate-2012-obama-romney` | **Portal:** `cpd-debates` (Formal Debate) | **Status:** `provisional` (`0/18` promoted)
- **Exchange:** Obama vs. Romney & Candy Crowley (Hempstead Town Hall, Oct 16, 2012)
- **Primary Source:** `raw-material/portals/cpd-debates/clean/cpd-2012-presidential-2.txt` (turns: `raw-material/portals/cpd-debates/turns/cpd-2012-presidential-2.json`)
- **Executive Takeaway:** Inviting an opponent to over-commit ('Please proceed governor') only works when you hold the literal receipt—and if fact-checked live, recover immediately by separating the conceded phrase from the broader timeline.
- **Non-Fit Boundary:** Never bait an opponent with 'Please proceed' unless you are 100% certain of the verbatim record; if the receipt contradicts you, the trap reverses catastrophically.

### Beat 1 (`mc-05-b01`) — Romney · Double-Barrelled Record Lock

- **Turn:** `192` | **Offsets:** `chars 76066..76212` (lines `385..385`) | **Mode:** `exact_literal`
- **Move Family:** `question_hook` (Direct Listener Question) | **Canonical Job:** `question`

> "You said in the Rose Garden the day after the attack, it was an act of terror. It was not a spontaneous demonstration, is that what you’re saying?"

- **Predict the Next Move:** As Romney, Obama just claimed he called Benghazi an act of terror the next day. How do you lock him into that claim before springing your 14-day rebuttal?
  - **Actual Choice (`b`):** Paraphrase his exact claim back to him—bundling 'act of terror' with 'not a spontaneous demonstration'—and ask 'is that what you're saying?' — Actual move: forcing your opponent to ratify a bundled claim sets up a dramatic contradiction—if the receipt is on your side.
- **Why It Worked:** Romney tries to build a prosecutorial lock by pairing two distinct propositions (Track A: 'act of terror' in the Rose Garden; Track B: 'not a spontaneous demonstration') into one confirmation question. The risk: if Track A is false, the whole trap can snap back.
- **Two-Track Lens:** Bundled-Premise Risk: Romney combines two separate tracks into one yes/no lock, giving Obama an opening to defeat him on Track A alone.

### Beat 2 (`mc-05-b02`) — Obama · Three-Word Rope-a-Dope Bait

- **Turn:** `193` | **Offsets:** `chars 76221..76245` (lines `387..387`) | **Mode:** `exact_literal`
- **Move Family:** `compression_headline` (Headline Compression) | **Canonical Job:** `transition_or_structure`

> "Please proceed governor."

- **Predict the Next Move:** Romney is walking straight into a factual overreach on your Rose Garden transcript. As Obama, how do you maximize the impact?
  - **Actual Choice (`b`):** Step aside with three calm, lethal words: 'Please proceed governor.' — Actual move: polite silence lets an overconfident opponent commit fully on the record.
- **Why It Worked:** Three courteous words ('Please proceed governor.') radiate total confidence and invite Romney to double down. In live debates, giving an opponent room to over-commit amplifies the payoff of a verified receipt.
- **Two-Track Lens:** Strategic Restraint: when you hold an ironclad Track A receipt, don't interrupt—let the opponent lock themselves into the misstatement first.

### Beat 3 (`mc-05-b03`) — Romney · Over-Committed Record Claim

- **Turn:** `194` | **Offsets:** `chars 76255..76397` (lines `389..389`) | **Mode:** `exact_literal`
- **Move Family:** `explicit_signpost` (Explicit Structural Signpost) | **Canonical Job:** `persuasion_or_advocacy`

> "I want to make sure we get that for the record because it took the president 14 days before he called the attack in Benghazi an act of terror."

- **Predict the Next Move:** Obama just smiled and said 'Please proceed governor.' As Romney, what happens if you over-commit to the literal phrase 'act of terror' instead of focusing on the 14-day video narrative?
  - **Actual Choice (`a`):** Lock yourself in 'for the record' by asserting it took 14 days before he called it an act of terror. — Actual move: over-committing to a checkable transcript phrase hands Obama the exact target he waited for.
- **Why It Worked:** This beat is a cautionary masterclass: Romney explicitly signals 'get that for the record' right before stating a factually checkable overreach ('14 days before he called the attack in Benghazi an act of terror'). Never stake your credibility on an opponent's exact words unless you have verified the transcript.
- **Two-Track Lens:** Failure Mode: conflating Track B (the 14-day video narrative) with Track A (whether the words 'act of terror' were spoken) leaves you exposed to a 3-word knockout.

### Beat 4 (`mc-05-b04`) — Obama · Three-Word Receipt Drop

- **Turn:** `195` | **Offsets:** `chars 76406..76425` (lines `391..391`) | **Mode:** `exact_literal`
- **Move Family:** `compression_headline` (Headline Compression) | **Canonical Job:** `correction_or_reframe`

> "Get the transcript."

- **Predict the Next Move:** Romney just locked himself into 'it took 14 days before he called it an act of terror.' As Obama, how do you spring the trap?
  - **Actual Choice (`b`):** Drop three words that appeal to an objective primary source: 'Get the transcript.' — Actual move: invoking the literal transcript turns a partisan argument into an objective verification moment.
- **Why It Worked:** Three words—'Get the transcript.'—outsource the rebuttal to an indisputable primary source. The economy of language mirrors 'Please proceed governor' and invites the moderator to verify the fact live.
- **Two-Track Lens:** Primary-Source Anchor: when you hold the literal Track A receipt, point directly to the record in three words and stop.

### Beat 5 (`mc-05-b05`) — Crowley · Live Moderator Record Check

- **Turn:** `196` | **Offsets:** `chars 76436..76515` (lines `393..393`) | **Mode:** `exact_literal`
- **Move Family:** `explicit_signpost` (Explicit Structural Signpost) | **Canonical Job:** `correction_or_reframe`

> "It — it — it — he did in fact, sir. So let me — let me call it an act of terror"

- **Predict the Next Move:** As moderator Candy Crowley holding the printed Rose Garden transcript, Obama just said 'Get the transcript.' What do you do?
  - **Actual Choice (`b`):** Confirm the literal phrase on the record immediately ('he did in fact, sir') while reading from the transcript. — Actual move: verifying the literal transcript phrase resolves Track A cleanly in real time.
- **Why It Worked:** Crowley steps in with the printed transcript and verifies Track A ('he did in fact, sir'). Even with live-broadcast stumbles, citing the verbatim phrase immediately resolves the factual contest on the floor.
- **Two-Track Lens:** Moderator Arbitration: confirms Track A (literal words spoken) directly from the primary source.

### Beat 6 (`mc-05-b06`) — Crowley · Balanced Two-Track Clarification

- **Turn:** `198` | **Offsets:** `chars 76576..76776` (lines `397..397`) | **Mode:** `exact_literal`
- **Move Family:** `concession_pivot` (Concession Before Pivot) | **Canonical Job:** `qualification_or_boundary`

> "He — he did call it an act of terror. It did as well take — it did as well take two weeks or so for the whole idea there being a riot out there about this tape to come out. You are correct about that."

- **Predict the Next Move:** Obama just asked you to repeat your confirmation louder ('Can you say that a little louder, Candy?'). As moderator, how do you preserve balance while staying accurate?
  - **Actual Choice (`c`):** Re-confirm Track A ('He did call it an act of terror') AND explicitly validate Track B ('It did as well take two weeks... You are correct about that.'). — Actual move: separating both tracks restores fairness without compromising factual accuracy.
- **Why It Worked:** Crowley executes a live Two-Track clarification: she stands by the verified quote (Track A) while immediately crediting Romney's broader two-week timeline point (Track B: 'You are correct about that.').
- **Two-Track Lens:** Moderator Two-Track Balance: Track A = literal Rose Garden phrase; Track B = two-week administration messaging on the video.

### Beat 7 (`mc-05-b07`) — Romney · Live Two-Track Recovery Pivot

- **Turn:** `199` | **Offsets:** `chars 76786..76905` (lines `399..399`) | **Mode:** `exact_literal`
- **Move Family:** `contrast_reframe` (Contrast & Reframe) | **Canonical Job:** `correction_or_reframe`

> "This — the administration — the administration indicated this was a reaction to a video and was a spontaneous reaction."

- **Predict the Next Move:** You just took a direct hit on Track A ('act of terror'), and the moderator just opened a narrow door on Track B. As Romney, how do you recover in one sentence?
  - **Actual Choice (`b`):** Seize the Track B lane immediately—re-anchoring to the administration's 'reaction to a video and was a spontaneous reaction' framing. — Actual move: letting go of the lost Track A phrase and hammering the validated Track B substance salvages the exchange.
- **Why It Worked:** Instead of fighting the lost transcript point, Romney immediately pivots onto the validated Track B lane ('reaction to a video and was a spontaneous reaction'), prompting Crowley's two-word confirmation ('It did.') on the very next turn.
- **Two-Track Lens:** Damage-Control Recovery: when you lose Track A live, stop fighting it instantly and drive your message straight through the verified Track B opening.

## 6. 2020 Debate: Headline Compression, Record Follow-Up & Boundary Pivot

- **ID:** `mc-06-debate-2020-trump-biden` | **Portal:** `cpd-debates` (Formal Debate) | **Status:** `provisional` (`0/18` promoted)
- **Exchange:** Kristen Welker, Joe Biden & Donald Trump (Nashville Debate, Oct 22, 2020)
- **Primary Source:** `raw-material/portals/cpd-debates/clean/cpd-2020-presidential-2.txt` (turns: `raw-material/portals/cpd-debates/turns/cpd-2020-presidential-2.json`)
- **Executive Takeaway:** Lead high-stakes openings with a three-word number headline; under moderator timeline pressure, concede an indefensible guarantee cleanly before pivoting to execution logistics.
- **Non-Fit Boundary:** Do not open with a stark accountability indictment in collaborative stakeholder alignments where shared problem-solving matters more than electoral contrast.

### Beat 1 (`mc-06-b01`) — Biden · Three-Word Number Hook + Attention Signpost

- **Turn:** `3` | **Offsets:** `chars 3884..4178` (lines `7..7`) | **Mode:** `exact_literal`
- **Move Family:** `compression_headline` (Headline Compression) | **Canonical Job:** `opening`

> "220,000 Americans dead. If you hear nothing else I say tonight, hear this. Anyone who’s responsible for not taking control — in fact, not saying, I take no responsibility, initially — anyone who is responsible for that many deaths should not remain as President of the United States of America."

- **Predict the Next Move:** As Biden opening your first 2-minute answer of the final debate on the pandemic, how do you seize the room in the first five seconds?
  - **Actual Choice (`a`):** Open with a three-word number headline ('220,000 Americans dead.'), add an attention signpost ('If you hear nothing else...'), and state one clear accountability thesis. — Actual move: a stark three-word fact + attention cue + thesis locks the frame before any policy details begin.
- **Why It Worked:** Biden eliminates every word of throat-clearing and opens with a three-word factual headline ('220,000 Americans dead.'), immediately followed by a predictive attention anchor ('If you hear nothing else I say tonight, hear this.').
- **Two-Track Lens:** Opening Frame Lock: set the single scoreboard metric first (Track A: 220,000 deaths) before laying out your forward plan (Track B).

### Beat 2 (`mc-06-b02`) — Welker · Claim-to-Commitment Binary Test

- **Turn:** `4` | **Offsets:** `chars 5511..5729` (lines `9..9`) | **Mode:** `exact_literal`
- **Move Family:** `question_hook` (Direct Listener Question) | **Canonical Job:** `question`

> "President Trump, I’d like to follow up with you and your comments. You talked about taking a therapeutic. I assume you’re referencing Regeneron. You also said a vaccine will be coming within weeks. Is that a guarantee?"

- **Predict the Next Move:** As moderator Kristen Welker, President Trump just claimed a vaccine is coming 'within weeks.' How do you test whether that is an aspiration or a binding commitment?
  - **Actual Choice (`b`):** Quote his exact claim ('within weeks') and test it with a four-word binary lock: 'Is that a guarantee?' — Actual move: testing a sweeping promise with a crisp binary commitment question forces immediate calibration.
- **Why It Worked:** Welker briefly anchors to Trump's own words ('within weeks') and closes with four surgical words: 'Is that a guarantee?' Short binary tests force a speaker to either over-promise or calibrate honestly.
- **Two-Track Lens:** Moderator Accountability Pin: forces separation between optimistic forecast (Track B) and hard guarantee (Track A).

### Beat 3 (`mc-06-b03`) — Trump · Concede-the-Guarantee + Optimistic Pivot

- **Turn:** `5` | **Offsets:** `chars 5738..5936` (lines `11..11`) | **Mode:** `exact_literal`
- **Move Family:** `concession_pivot` (Concession Before Pivot) | **Canonical Job:** `qualification_or_boundary`

> "No, it’s not a guarantee but it will be by the end of the year, but I think it has a good chance. There are two companies, I think, within a matter of weeks, and it will be distributed very quickly."

- **Predict the Next Move:** Welker just asked 'Is that a guarantee?' on your 'within weeks' vaccine timeline. How do you avoid an indefensible over-promise while keeping forward momentum?
  - **Actual Choice (`c`):** Concede cleanly in word one ('No, it's not a guarantee'), then pivot immediately to the year-end window and two companies in the pipeline. — Actual move: conceding the untenable 'guarantee' word protects credibility while preserving the optimistic message.
- **Why It Worked:** Trump answers 'No, it's not a guarantee' right at the start—avoiding an unforced factual trap—and immediately pivots to concrete momentum ('by the end of the year', 'two companies', 'distributed very quickly').
- **Two-Track Lens:** Two-Track Calibration: Track A concedes the hard 'guarantee' boundary in word one; Track B maintains forward confidence on pipeline speed.

### Beat 4 (`mc-06-b04`) — Trump · Triadic Concrete Proof Naming

- **Turn:** `7` | **Offsets:** `chars 5987..6218` (lines `15..15`) | **Mode:** `exact_literal`
- **Move Family:** `explicit_signpost` (Explicit Structural Signpost) | **Canonical Job:** `example_or_case`

> "Johnson and Johnson is doing very well. Moderna is doing very well. Pfizer is doing very well, and we have numerous others. And then we also have others that we’re working on very closely with other countries, in particular Europe."

- **Predict the Next Move:** Welker just pressed for specifics: 'Can you tell us which companies?' How do you convert a vague claim ('two companies') into tangible credibility?
  - **Actual Choice (`b`):** Name three specific, recognizable vaccine makers in rhythmic triad (Johnson & Johnson, Moderna, Pfizer) plus international partners. — Actual move: concrete proper nouns immediately ground an abstract timeline in verifiable reality.
- **Why It Worked:** Trump answers the specificity test directly with a rhythmic rule-of-three list (Johnson and Johnson, Moderna, Pfizer). Concrete proper nouns convert abstract reassurance into verifiable proof.
- **Two-Track Lens:** Specificity Discipline: when asked for a concrete receipt on Track A, supply named examples immediately before broadening to Track B.

### Beat 5 (`mc-06-b05`) — Welker · Internal-Contradiction Follow-Up

- **Turn:** `8` | **Offsets:** `chars 6228..6569` (lines `17..17`) | **Mode:** `exact_literal`
- **Move Family:** `contrast_reframe` (Contrast & Reframe) | **Canonical Job:** `question`

> "Let me follow up with you, and because this is new information — you have said a vaccine is coming soon, within weeks now. Your own officials say it could take well into 2021 at the earliest for enough Americans to get vaccinated, and even then they say the country will be wearing masks and distancing into 2022. Is your timeline realistic?"

- **Predict the Next Move:** Trump just named three pharma companies and stuck to a fast timeline. As Welker, how do you test his timeline using the highest-credibility counterweight possible?
  - **Actual Choice (`a`):** Cite his own administration's officials ('well into 2021', 'distancing into 2022') and ask: 'Is your timeline realistic?' — Actual move: contrasting a speaker against their own officials is far harder to dismiss as partisan bias.
- **Why It Worked:** Welker executes a classic high-leverage follow-up: she contrasts Trump's claim against 'Your own officials' (2021 vaccination, 2022 masks/distancing) and closes with a four-word credibility test: 'Is your timeline realistic?'
- **Two-Track Lens:** Self-Contradiction Pin: juxtaposing a speaker's Track B optimism against their own team's Track A forecast forces an explicit explanation of the gap.

### Beat 6 (`mc-06-b06`) — Trump · Mechanism-Differentiation Pivot

- **Turn:** `9` | **Offsets:** `chars 6578..6780` (lines `19..19`) | **Mode:** `exact_literal`
- **Move Family:** `contrast_reframe` (Contrast & Reframe) | **Canonical Job:** `correction_or_reframe`

> "No, I think my timeline is going to be more accurate. I don’t know that they’re counting on the military the way I do, but we have our generals lined up, one in particular, that’s the head of logistics."

- **Predict the Next Move:** Welker just confronted you with your own officials' slower 2021–2022 timeline. How do you defend your faster estimate without calling your own scientists incompetent?
  - **Actual Choice (`c`):** Explain the gap via a different execution mechanism: 'I don't know that they're counting on the military the way I do' and point to the logistics general. — Actual move: attributing a forecast gap to a concrete operational variable (military logistics) reconciles the clash constructively.
- **Why It Worked:** Rather than attacking his officials personally, Trump bridges the contradiction by introducing a concrete operational differentiator—military logistics leadership. Explaining *why* two forecasts differ is far stronger than bare denial.
- **Two-Track Lens:** Mechanism Reframe: Track A acknowledges the forecast divergence; Track B explains the delta via a concrete operational lever (military logistics).

### Beat 7 (`mc-06-b07`) — Welker · Data-Anchored Action Pivot

- **Turn:** `10` | **Offsets:** `chars 6975..7222` (lines `21..21`) | **Mode:** `exact_literal`
- **Move Family:** `question_hook` (Direct Listener Question) | **Canonical Job:** `question`

> "Vice President Biden, your reaction? Just 40% of Americans say they would definitely agree to take a coronavirus vaccine if it was approved by the government. What steps would you take to give Americans confidence in a vaccine if it were approved?"

- **Predict the Next Move:** As Welker turning back to Biden after the vaccine-timeline clash, how do you prevent a pure repeat of attacks and force a forward-looking leadership test?
  - **Actual Choice (`b`):** Anchor to a concrete public-trust metric ('Just 40% of Americans...') and ask an execution question: 'What steps would you take to give Americans confidence?' — Actual move: pairing a stark public-trust statistic with a 'what steps' prompt forces constructive policy clarity.
- **Why It Worked:** Welker pivots seamlessly from timeline speed to public adoption using one crisp statistic ('Just 40% of Americans'). That reframes the debate from *when* a vaccine arrives to *how* a leader earns trust.
- **Two-Track Lens:** Moderator Frame Shift: moves the room from Track A (delivery date) to Track B (public confidence and concrete governance steps).

## 7. JFK at Rice University: Scale Analogy, Preemptive Reframe & Antithesis

- **ID:** `mc-07-speech-jfk-rice-moon` | **Portal:** `millercenter-speeches` (Landmark Keynote) | **Status:** `provisional` (`0/18` promoted)
- **Exchange:** President John F. Kennedy (Rice Stadium, Houston, Sept 12, 1962)
- **Primary Source:** `raw-material/portals/millercenter-speeches/clean/jfk-1962-rice-moon.txt` (turns: `raw-material/portals/millercenter-speeches/turns/jfk-1962-rice-moon.json`)
- **Executive Takeaway:** Earn warmth with brief self-deprecating humor, compress vast scale into a human-sized analogy, preempt skeptics with local identity, and seal the mission in crisp antithesis.
- **Non-Fit Boundary:** Do not use sweeping historical-destiny elevation in routine operational status reviews or legal depositions where granular accuracy beats rhetorical lift.

### Beat 1 (`mc-07-b01`) — John F. Kennedy · Self-Deprecating Brevity Joke

- **Turn:** `1` | **Offsets:** `chars 222..360` (lines `3..3`) | **Mode:** `exact_literal`
- **Move Family:** `humor_callback` (Shared-Reality Humor & Callback) | **Canonical Job:** `humor_or_rapport`

> "I appreciate your president having made me an honorary visiting professor, and I will assure you that my first lecture will be very brief."

- **Predict the Next Move:** You are JFK stepping up to speak in blistering Houston heat at a university stadium. How do you win the crowd in your very first sentence?
  - **Actual Choice (`a`):** Open with a 25-word self-deprecating nod to the host ('honorary visiting professor... my first lecture will be very brief'). — Actual move: warm, brief self-deprecation lowers status distance and earns instant goodwill.
- **Why It Worked:** Kennedy uses a classic benign-violation opening: acknowledging his honorary academic title while promising brevity ('my first lecture will be very brief'). It signals respect for the audience's time and melts presidential formality in one sentence.
- **Two-Track Lens:** Rapport-First Opening: earn emotional permission (Track A: warmth & brevity) before asking for generational sacrifice (Track B: the Moon mission).

### Beat 2 (`mc-07-b02`) — John F. Kennedy · Triadic Place-Anchor + Paradox Hook

- **Turn:** `3` | **Offsets:** `chars 483..813` (lines `7..7`) | **Mode:** `exact_literal`
- **Move Family:** `opening_orientation` (Opening Orientation & Route) | **Canonical Job:** `opening`

> "We meet at a college noted for knowledge, in a city noted for progress, in a State noted for strength, and we stand in need of all three, for we meet in an hour of change and challenge, in a decade of hope and fear, in an age of both knowledge and ignorance. The greater our knowledge increases, the greater our ignorance unfolds."

- **Predict the Next Move:** After the opening laugh, how do you elevate the room from a college stadium to a historic turning point?
  - **Actual Choice (`b`):** Anchor to college, city, and state in rising triad, then drop a memorable paradox: 'The greater our knowledge increases, the greater our ignorance unfolds.' — Actual move: tying local pride to a timeless intellectual paradox lifts the audience into historic stakes.
- **Why It Worked:** Kennedy zooms out geometrically—college (knowledge), city (progress), state (strength)—and then pairs three balanced contrasts (change/challenge, hope/fear, knowledge/ignorance) culminating in an aphorism that sticks in memory.
- **Two-Track Lens:** Elevation Bridge: connect concrete local identity (Track A: Rice/Houston/Texas) to universal human stakes (Track B: expanding knowledge vs. unfolding ignorance).

### Beat 3 (`mc-07-b03`) — John F. Kennedy · Scale-Compression Analogy

- **Turn:** `5` | **Offsets:** `chars 1262..1590` (lines `11..11`) | **Mode:** `exact_literal`
- **Move Family:** `metaphor_analogy` (Metaphor & Analogy Anchor) | **Canonical Job:** `definition_or_explanation`

> "No man can fully grasp how far and how fast we have come, but condense, if you will, the 50,000 years of man's recorded history in a time span of but a half-century. Stated in these terms, we know very little about the first 40 years, except at the end of them advanced man had learned to use the skins of animals to cover them."

- **Predict the Next Move:** You need listeners to *feel* the exponential acceleration of modern science across 50,000 years. What mental model makes an incomprehensible timescale immediately intuitive?
  - **Actual Choice (`b`):** Compress 50,000 years of human history into a single 50-year human lifespan. — Actual move: mapping cosmic time onto a single human lifespan makes exponential speed viscerally obvious.
- **Why It Worked:** Human brains cannot intuitively feel 50,000 years, so Kennedy compresses it into a 50-year life—where the first 40 years are spent just learning to wear animal skins. Scale compression turns abstract acceleration into a vivid mental movie.
- **Two-Track Lens:** Cognitive Compression: translate incomprehensible scale (Track A: 50,000 years) into lived human intuition (Track B: a 50-year lifespan).

### Beat 4 (`mc-07-b04`) — John F. Kennedy · Accelerating Timeline Climax

- **Turn:** `6` | **Offsets:** `chars 1993..2327` (lines `13..13`) | **Mode:** `exact_literal`
- **Move Family:** `metaphor_analogy` (Metaphor & Analogy Anchor) | **Canonical Job:** `example_or_case`

> "Newton explored the meaning of gravity. Last month electric lights and telephones and automobiles and airplanes became available. Only last week did we develop penicillin and television and nuclear power, and now if America's new spacecraft succeeds in reaching Venus, we will have literally reached the stars before midnight tonight."

- **Predict the Next Move:** You've set up the 50-year compression analogy. How do you pay it off so the Moon mission feels like tonight's inevitable next step?
  - **Actual Choice (`a`):** Accelerate the cadence—'Last month' (electricity/airplanes), 'Only last week' (penicillin/nuclear power), 'before midnight tonight' (reaching Venus). — Actual move: shrinking the time units (month -> week -> midnight tonight) creates unmistakable forward urgency.
- **Why It Worked:** Kennedy shrinks each time unit—last month, last week, before midnight tonight—so the sentence rhythm itself mimics exponential acceleration. By the final clause, space exploration feels not radical, but overdue.
- **Two-Track Lens:** Cadence-Matches-Concept: shrinking time units (Track A: month/week/midnight) makes the strategic conclusion (Track B: space is now) feel self-evident.

### Beat 5 (`mc-07-b05`) — John F. Kennedy · Preemptive Skeptic Reframe

- **Turn:** `8` | **Offsets:** `chars 2595..2925` (lines `17..17`) | **Mode:** `exact_literal`
- **Move Family:** `concession_pivot` (Concession Before Pivot) | **Canonical Job:** `correction_or_reframe`

> "So it is not surprising that some would have us stay where we are a little longer to rest, to wait. But this city of Houston, this State of Texas, this country of the United States was not built by those who waited and rested and wished to look behind them. This country was conquered by those who moved forward—and so will space."

- **Predict the Next Move:** Skeptics are already thinking: 'This is moving too fast—why not wait and save the money?' How do you disarm that objection before it hardens?
  - **Actual Choice (`b`):** Validate the impulse ('it is not surprising that some would have us stay... to rest, to wait'), then contrast it with Houston, Texas, and American pioneer identity. — Actual move: steelmanning the urge to wait makes the pioneer-identity contrast land with zero defensiveness.
- **Why It Worked:** Kennedy preempts caution with calm empathy ('So it is not surprising...') before anchoring the rebuttal in his listeners' deepest identity: Houston, Texas, and the United States were built by those who moved forward, not those who waited.
- **Two-Track Lens:** Preemptive Two-Track: Track A validates the human instinct to pause; Track B reframes waiting as incompatible with the audience's own founding identity.

### Beat 6 (`mc-07-b06`) — John F. Kennedy · Iconic Antithesis Reframe

- **Turn:** `15` | **Offsets:** `chars 5972..6211` (lines `31..31`) | **Mode:** `exact_literal`
- **Move Family:** `contrast_reframe` (Contrast & Reframe) | **Canonical Job:** `persuasion_or_advocacy`

> "We choose to go to the moon. We choose to go to the moon in this decade and do the other things, not because they are easy, but because they are hard, because that goal will serve to organize and measure the best of our energies and skills"

- **Predict the Next Move:** You have just asked the skeptics' own questions ('Why climb the highest mountain? Why does Rice play Texas?'). How do you turn the Moon's *difficulty* from a liability into your strongest selling point?
  - **Actual Choice (`b`):** Invert the objection outright with crisp antithesis: 'not because they are easy, but because they are hard'—framing difficulty itself as the organizing engine. — Actual move: flipping the biggest objection (hardness) into the core reason transforms fear into pride.
- **Why It Worked:** One of the most famous reframes in rhetorical history: Kennedy takes the strongest argument against the mission (it is impossibly hard) and flips it into the mission's purpose via tight antithesis ('not because they are easy, but because they are hard').
- **Two-Track Lens:** Objection Inversion: Track A embraces the critic's premise (it is hard); Track B redefines difficulty as the exact test that organizes excellence.

### Beat 7 (`mc-07-b07`) — John F. Kennedy · Local-Stadium Precision Analogy

- **Turn:** `19` | **Offsets:** `chars 7637..7888` (lines `39..39`) | **Mode:** `exact_literal`
- **Move Family:** `story_scene_entry` (Concrete Story Scene) | **Canonical Job:** `example_or_case`

> "The Mariner spacecraft now on its way to Venus is the most intricate instrument in the history of space science. The accuracy of that shot is comparable to firing a missile from Cape Canaveral and dropping it in this stadium between the 40-yard lines."

- **Predict the Next Move:** After the soaring 'because they are hard' climax, how do you prove this isn't empty poetry—that American engineering is already achieving the impossible?
  - **Actual Choice (`a`):** Cite Mariner's real-time precision and map it right onto the grass beneath their feet: firing from Cape Canaveral and dropping it 'in this stadium between the 40-yard lines.' — Actual move: translating orbital guidance accuracy into the exact stadium where listeners sit makes technical proof unforgettable.
- **Why It Worked:** Kennedy grounds lofty vision in immediate engineering proof (the Mariner spacecraft) and translates orbital precision into the physical space the audience is staring at ('between the 40-yard lines'). Vision + concrete local proof seals persuasion.
- **Two-Track Lens:** Vision-to-Proof Anchor: pair high-altitude aspiration (Track B) with a concrete, physically visible proof point (Track A: between the 40-yard lines).

## 8. LBJ's 'We Shall Overcome': Inclusive Identity & Anaphora Cadence

- **ID:** `mc-08-speech-lbj-voting-rights` | **Portal:** `millercenter-speeches` (Landmark Keynote) | **Status:** `provisional` (`0/18` promoted)
- **Exchange:** President Lyndon B. Johnson (Joint Session of Congress, March 15, 1965)
- **Primary Source:** `raw-material/portals/millercenter-speeches/clean/lbj-1965-voting-rights.txt` (turns: `raw-material/portals/millercenter-speeches/turns/lbj-1965-voting-rights.json`)
- **Executive Takeaway:** Pair an urgent, specific call to action with an inclusive identity expansion ('Their cause must be our cause too'), earned personal vulnerability, and rhythmic anaphora.
- **Non-Fit Boundary:** Do not use high-cadence moral anaphora for minor internal policy tweaks; emotional elevation must match genuine moral stakes or it rings hollow.

### Beat 1 (`mc-08-b01`) — Lyndon B. Johnson · Urgency Closure Against Delay

- **Turn:** `42` | **Offsets:** `chars 9234..9541` (lines `85..85`) | **Mode:** `exact_literal`
- **Move Family:** `audience_call` (Audience Invitation & Next Step) | **Canonical Job:** `call_to_action_or_audience_role`

> "We cannot, we must not, refuse to protect the right of every American to vote in every election that he may desire to participate in. And we ought not and we cannot and we must not wait another 8 months before we get a bill. We have already waited a hundred years and more, and the time for waiting is gone."

- **Predict the Next Move:** You are LBJ addressing Congress eight days after Bloody Sunday in Selma. Opponents want to stall the bill in committee for months. How do you close the delay exit?
  - **Actual Choice (`b`):** Contrast an 8-month procedural delay against a hundred-year wait: 'We have already waited a hundred years and more, and the time for waiting is gone.' — Actual move: juxtaposing '8 months' against 'a hundred years' exposes procedural delay as morally indefensible.
- **Why It Worked:** Johnson stacks escalating modal verbs ('we ought not and we cannot and we must not') and collapses the argument for delay with a stark time contrast: eight more months on top of a hundred years already waited.
- **Two-Track Lens:** Urgency Frame: Track A names the concrete legislative deadline (no 8-month stall); Track B anchors it in a century-long moral debt.

### Beat 2 (`mc-08-b02`) — Lyndon B. Johnson · Concrete Ask + Expanding Witness Triad

- **Turn:** `43` | **Offsets:** `chars 9562..9924` (lines `87..87`) | **Mode:** `exact_literal`
- **Move Family:** `audience_call` (Audience Invitation & Next Step) | **Canonical Job:** `call_to_action_or_audience_role`

> "So I ask you to join me in working long hours—nights and weekends, if necessary—to pass this bill. And I don't make that request lightly. For from the window where I sit with the problems of our country I recognize that outside this chamber is the outraged conscience of a nation, the grave concern of many nations, and the harsh judgment of history on our acts."

- **Predict the Next Move:** You've closed the excuse for delay. How do you translate moral urgency into an immediate behavioral commitment from lawmakers in the chamber?
  - **Actual Choice (`a`):** Make a concrete shared-sacrifice ask ('join me in working long hours—nights and weekends'), then zoom out across three rings of witnesses: nation, world, and history. — Actual move: a tangible behavioral ask backed by escalating witnesses turns applause into action.
- **Why It Worked:** Johnson pairs a remarkably concrete physical ask ('nights and weekends') with a rising triad of accountability: 'the outraged conscience of a nation,' 'the grave concern of many nations,' and 'the harsh judgment of history.'
- **Two-Track Lens:** Action + Horizon: Track A specifies the immediate concrete behavior (nights and weekends); Track B widens the moral horizon to history's judgment.

### Beat 3 (`mc-08-b03`) — Lyndon B. Johnson · Inclusive Identity Expansion + Movement Anthem

- **Turn:** `45` | **Offsets:** `chars 10235..10417` (lines `91..91`) | **Mode:** `exact_literal`
- **Move Family:** `value_elevation` (Value-Frame Elevation) | **Canonical Job:** `reflection_or_value_frame`

> "Their cause must be our cause too. Because it is not just Negroes, but really it is all of us, who must overcome the crippling legacy of bigotry and injustice. And we shall overcome."

- **Predict the Next Move:** You just described the civil-rights movement in Selma. How do you prevent lawmakers from viewing it as 'someone else's cause' and bind the entire nation to it?
  - **Actual Choice (`b`):** Collapse 'their' into 'our' ('Their cause must be our cause too... really it is all of us') and adopt the movement's own anthem: 'And we shall overcome.' — Actual move: expanding the moral 'we' and speaking the movement's exact words unites the presidency with the marchers.
- **Why It Worked:** In three short sentences, Johnson dissolves the boundary between 'their cause' and 'our cause,' then drops the four-word quiet bomb—'And we shall overcome.'—adopting the civil-rights movement's own refrain from the presidential rostrum.
- **Two-Track Lens:** Identity Elevation: shifts listeners from Track A ('their' regional problem) to Track B ('our' shared American identity).

### Beat 4 (`mc-08-b04`) — Lyndon B. Johnson · Earned Insider Vulnerability

- **Turn:** `46` | **Offsets:** `chars 10438..10616` (lines `93..93`) | **Mode:** `exact_literal`
- **Move Family:** `story_scene_entry` (Concrete Story Scene) | **Canonical Job:** `story_or_personal_experience`

> "As a man whose roots go deeply into Southern soil, I know how agonizing racial feelings are. I know how difficult it is to reshape the attitudes and the structure of our society."

- **Predict the Next Move:** You just spoke 'And we shall overcome' to a chamber containing powerful Southern segregationists. How do you prevent them from dismissing you as a lecturing outsider?
  - **Actual Choice (`c`):** Anchor in your own lived roots ('As a man whose roots go deeply into Southern soil') and acknowledge openly how agonizing and difficult attitude change is. — Actual move: insider identity + honest acknowledgment of difficulty builds rare moral authority.
- **Why It Worked:** Johnson uses his own Texas roots as a credibility bridge ('roots go deeply into Southern soil') and validates the real emotional difficulty ('how agonizing racial feelings are'). Insider empathy makes his subsequent moral indictment unanswerable.
- **Two-Track Lens:** Credibility Bridge: Track A honors lived Southern difficulty; Track B refuses to let difficulty justify continued denial of rights.

### Beat 5 (`mc-08-b05`) — Lyndon B. Johnson · Anaphora Beat 1 + Quiet Drop

- **Turn:** `47` | **Offsets:** `chars 10637..10750` (lines `95..95`) | **Mode:** `exact_literal`
- **Move Family:** `contrast_reframe` (Contrast & Reframe) | **Canonical Job:** `callback_or_repetition`

> "But a century has passed, more than a hundred years, since the Negro was freed. And he is not fully free tonight."

- **Predict the Next Move:** Having acknowledged how difficult change is, how do you pivot back to an unmistakable moral verdict without shouting?
  - **Actual Choice (`a`):** Launch a stark rhythmic contrast ('But a century has passed, more than a hundred years, since the Negro was freed.') followed by a flat, devastating quiet drop ('And he is not fully free tonight.'). — Actual move: a rhythmic drumbeat paired with a quiet, plain-spoken verdict hits harder than volume.
- **Why It Worked:** Johnson initiates his famous 'A century has passed' anaphora and lands each beat with a stark, plain-spoken contrast ('And he is not fully free tonight.'). The word 'tonight' pulls a 100-year history into the immediate present.
- **Two-Track Lens:** Anaphora + Quiet Drop: pairs historical promise (Track A: freed a century ago) against present reality (Track B: not fully free tonight).

### Beat 6 (`mc-08-b06`) — Lyndon B. Johnson · Bipartisan Founder Anchor + Fact Contrast

- **Turn:** `48` | **Offsets:** `chars 10771..10954` (lines `97..97`) | **Mode:** `exact_literal`
- **Move Family:** `value_elevation` (Value-Frame Elevation) | **Canonical Job:** `credit_or_acknowledgment`

> "It was more than a hundred years ago that Abraham Lincoln, a great President of another party, signed the Emancipation Proclamation, but emancipation is a proclamation and not a fact."

- **Predict the Next Move:** You are a Democratic president asking a bipartisan Congress for historic legislation. How do you elevate the bill above party lines?
  - **Actual Choice (`b`):** Honor Abraham Lincoln explicitly as 'a great President of another party,' then sharpen the gap: 'emancipation is a proclamation and not a fact.' — Actual move: crediting the opposing party's greatest icon disarms partisanship while sharpening the unfinished-business contrast.
- **Why It Worked:** Praising Lincoln as 'a great President of another party' invites Republicans into co-ownership of the bill. Then the nine-word antithesis—'emancipation is a proclamation and not a fact'—crystallizes why a statute is required.
- **Two-Track Lens:** Bipartisan Bridge: Track A honors cross-party heritage (Lincoln); Track B exposes the gap between paper proclamation and lived fact.

### Beat 7 (`mc-08-b07`) — Lyndon B. Johnson · Inevitable Moral Horizon Close

- **Turn:** `51` | **Offsets:** `chars 11199..11438` (lines `103..103`) | **Mode:** `exact_literal`
- **Move Family:** `value_elevation` (Value-Frame Elevation) | **Canonical Job:** `closing`

> "The time of justice has now come. I tell you that I believe sincerely that no force can hold it back. It is right in the eyes of man and God that it should come. And when it does, I think that day will brighten the lives of every American."

- **Predict the Next Move:** After hammering 'A century has passed' three times, how do you lift the room out of indictment into shared hope and resolve?
  - **Actual Choice (`c`):** Declare inevitability ('The time of justice has now come... no force can hold it back') and close on universal benefit ('brighten the lives of every American'). — Actual move: pairing moral inevitability with universal benefit leaves every listener invited into the victory.
- **Why It Worked:** Johnson resolves the tension of the anaphora with calm moral certainty ('The time of justice has now come') and widens the payoff to 'every American.' Great closings convert moral indictment into shared liberation.
- **Two-Track Lens:** Universal Resolution: lifts the audience from zero-sum conflict (Track A) to positive-sum national renewal (Track B: 'every American').
