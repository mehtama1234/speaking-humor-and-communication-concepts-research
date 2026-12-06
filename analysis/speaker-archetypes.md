# Quantitative Arena & Role Behavioral Signatures + 8 Master Speaker Archetypes

> **Epistemic Status: `provisional` (0/18 communication jobs promoted).**  
> Provisional descriptive behavioral signatures across 585 transcripts (105 primary-source + 480 YouTube; 0/18 communication jobs promoted; no causal effectiveness claims until real human reviewer, learner pilot, and blinded listener gates close).

Grounded in the move-first practice catalog at [analysis/transcript-backed-concrete-speaking-approaches.md](transcript-backed-concrete-speaking-approaches.md) and aligned with `analysis/master-speaking-architecture.json`, `analysis/adversarial-turn-analysis.json`, and `analysis/deep-cross-corpus-synthesis.json`. Generated deterministically by `scripts/build_speaker_archetypes.py`.

## Corpus Coverage

- **Total transcripts analyzed:** **585** (**105** primary-source portal transcripts + **480** YouTube transcripts)
- **Total words analyzed:** **2,485,937**
- **Canonical arenas:** **6** | **Speaker roles:** **9** | **Master archetypes:** **8**
- **Timestamp integrity rule:** `median_wpm` and `pauses_ge_600ms_per_1k` are reported as `null` (rendered as `—`) whenever audio timestamps are absent (GovInfo Congressional hearings, CPD Presidential/VP debates, and Miller Center speeches).

## 1. Quantitative Arena Behavioral Signatures (6 Canonical Arenas)

| Arena | Sources | Transcripts | Words | Med Turn (w) | Med Sent (w) | Med WPM | Pauses >=600ms /1k | Comp Spikes /10k | Questions /1k | Anchors /1k | Frame Pivots /1k | Cutoffs /1k | We-Ratio |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Courtroom Cross-Exam** | primary | 25 | 506,111 | 18.0 | 14.0 | 179.1 | — | 27.86 | 8.46 | 11.89 | 2.53 | 5.89 | 0.32 |
| **Congressional Hearing** | primary | 30 | 506,855 | 39.0 | 14.0 | — | — | 34.92 | 5.04 | 15.24 | 1.31 | 0.74 | 0.53 |
| **Formal Debate** | primary | 20 | 329,117 | 13.0 | 11.0 | — | — | 37.77 | 5.16 | 11.70 | 0.79 | 0.28 | 0.52 |
| **Motivational Keynote** | primary, youtube | 88 | 218,570 | 56.0 | 14.0 | 147.7 | 9.88 | 31.57 | 4.73 | 6.05 | 1.41 | 0.00 | 0.39 |
| **Executive Q&A** | youtube | 148 | 531,389 | 2001.5 | 11.0 | 186.3 | 0.62 | 49.46 | 8.47 | 3.42 | 2.98 | 0.00 | 0.21 |
| **Stand-up & Storytelling** | youtube | 274 | 393,895 | 479.5 | 7.0 | 135.2 | 0.86 | 28.59 | 10.45 | 6.60 | 1.05 | 0.00 | 0.12 |

## 2. Quantitative Role Behavioral Signatures (9 Speaker Roles)

| Role | Arena | Turns | Words | Med Turn (w) | Questions /1k | Hypotheticals /1k | Binary Locks /1k | Premise Sep /1k | Hedges /1k | Anchors /1k |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **SCOTUS Justice (Questioner)** | Courtroom Cross-Exam | 6,155 | 204,198 | 14.0 | 19.64 | 1.80 | 0.47 | 1.03 | 4.29 | 10.41 |
| **SCOTUS Advocate (Responder)** | Courtroom Cross-Exam | 5,118 | 301,913 | 26.0 | 0.90 | 0.52 | 0.02 | 0.97 | 2.94 | 12.88 |
| **Congressional Questioner** | Congressional Hearing | 2,891 | 237,039 | 32.0 | 9.13 | 0.23 | 0.44 | 0.15 | 1.77 | 15.88 |
| **Congressional Witness** | Congressional Hearing | 2,191 | 269,816 | 53.0 | 1.46 | 0.16 | 0.06 | 0.14 | 1.47 | 14.68 |
| **Debate Moderator** | Formal Debate | 1,873 | 48,966 | 9.0 | 18.34 | 0.14 | 0.27 | 0.08 | 1.61 | 9.25 |
| **Debate Candidate** | Formal Debate | 3,364 | 280,151 | 17.0 | 2.86 | 0.12 | 0.06 | 0.08 | 2.30 | 12.13 |
| **Keynote & Landmark Orator** | Motivational Keynote | 1,258 | 218,570 | 56.0 | 4.73 | 0.43 | 0.22 | 0.18 | 4.55 | 6.05 |
| **Executive & Tactical Coach** | Executive Q&A | 148 | 531,389 | 2001.5 | 8.47 | 0.73 | 0.47 | 0.53 | 6.45 | 3.42 |
| **Storyteller & Stand-Up Comic** | Stand-up & Storytelling | 274 | 393,895 | 479.5 | 10.45 | 0.22 | 0.40 | 0.38 | 7.33 | 6.60 |

## 3. Eight Master Speaker Archetypes (Provisional)

### 1. The Socratic Stress-Tester (`socratic_stress_tester`)

- **Status:** `provisional` | **Arena Fit:** Courtroom Cross-Exam | **Role Fit:** `scotus_justice` | **Primary Engine:** `adversarial_interrogation` | **Sparring Persona:** `scotus_counsel`
- **Signature Metric:** Hypothetical Stress-Test Rate (per 1k words): **1.8** (across 25 arena transcripts; median 14w/turn; dominant move family: `uncertainty_boundary`)
- **Core Mechanism:** Tests a speaker's rule to its breaking point via rapid, compact hypothetical edge cases and boundary questions, closing abstract escape ramps before the responder can settle.
- **Observable Behavioral Markers:**
  - Compact questioning turns (median 14 words/turn across 6,155 Justice turns).
  - High question density (19.64/1k words) paired with elevated hypothetical stress-testing (1.8/1k words).
  - High courtroom interruption cadence (5.89 cutoffs/1k words) forcing immediate rule clarification.
- **Verbatim Transcript Excerpts (Mined Directly From Local Corpus):**
  - *Ketanji Brown Jackson* (`scotus-2023-22-915`, Courtroom Cross-Exam): "-- hypothetical -- what if -- what if we had a hypothetical in which we actually determined based on the historical record that domestic violence was not considered dangerousness back in the day? I mean, I -- I just don't know what we'd…"
  - *Amy Coney Barrett* (`scotus-2022-21-1333`, Courtroom Cross-Exam): "Okay. But what if -- what if -- I'm sorry, but I just want to make sure in Justice Kagan's example, what if the criteria, the sorting mechanism, was really defamatory or pro-ISIS? I guess I don't see analytically why your argument…"
- **Non-Fit Boundary:** Backfires in collaborative coaching, emotional crisis briefings, or early brainstorming where rapid boundary-testing triggers defensiveness instead of exploration.
- **Recommended Practice Moves:**
  - Lead with a single crisp edge-case hypothetical ('Suppose X...') instead of multi-part lectures.
  - Hold to one limiting principle per turn; ask where the opponent's rule stops.
  - Use short follow-ups (<30 words) to close ambiguity immediately after an evasive answer.

### 2. The Record-Lock Inquisitor (`record_lock_inquisitor`)

- **Status:** `provisional` | **Arena Fit:** Congressional Hearing | **Role Fit:** `congress_questioner` | **Primary Engine:** `adversarial_interrogation` | **Sparring Persona:** `congress_chair`
- **Signature Metric:** Binary Record-Lock Rate (per 1k words): **0.44** (across 30 arena transcripts; median 32w/turn; dominant move family: `concession_pivot`)
- **Core Mechanism:** Anchors every question to dated documents, statutes, or prior testimony under strict clock control, using closed yes/no commitments to prevent filibustering.
- **Observable Behavioral Markers:**
  - Elevated binary-lock questioning (0.44/1k words) backed by concrete record anchors (15.88/1k words).
  - Low hedge density (1.77/1k words) across 2,891 questioner turns.
  - Sequences exhibit/date citation -> closed commitment -> escalation follow-up within a 5-minute clock.
- **Verbatim Transcript Excerpts (Mined Directly From Local Corpus):**
  - *Dr. Joyce* (`chrg-118hhrg54769`, Congressional Hearing): "A simple yes or no. Do you feel that we have the answers to the requests for information that for the last 13 months we have been reaching out to you? Yes or no. Have those been provided?"
  - *Senator Cruz* (`chrg-118shrg57701`, Congressional Hearing): "Did you offer the location of senior Hamas officials if they did not invade Rafah? That is a yes or no."
- **Non-Fit Boundary:** Damages trust in peer executive alignment or customer discovery where binary traps feel prosecutorial and shut down candid risk surfacing.
- **Recommended Practice Moves:**
  - Cite the exact document, date, or metric before asking the closed commitment question.
  - Avoid open 'why' questions when you need a verifiable yes/no record admission.
  - Reclaim the floor calmly ('Reclaiming my time') if the responder pivots off-topic.

### 3. The Composed Premise-Separator (`composed_premise_separator`)

- **Status:** `provisional` | **Arena Fit:** Courtroom Cross-Exam | **Role Fit:** `scotus_advocate` | **Primary Engine:** `frame_reality_control` | **Sparring Persona:** `scotus_counsel`
- **Signature Metric:** Premise-Separation Rate (per 1k words): **0.97** (across 25 arena transcripts; median 26.0w/turn; dominant move family: `uncertainty_boundary`)
- **Core Mechanism:** Defuses loaded binary traps by splitting two conflated premises cleanly ('two distinct questions'), conceding the narrow factual point while resetting the governing legal or decision standard.
- **Observable Behavioral Markers:**
  - Highest premise-separation density among primary responders (0.97/1k words) with low hedging (2.94/1k words).
  - Sustained substantive turns (median 26.0 words/turn) anchored in statutory/record citations (12.88/1k words).
  - Answers the core question in sentence one before drawing the two-track distinction.
- **Verbatim Transcript Excerpts (Mined Directly From Local Corpus):**
  - *Damien M. Schiff* (`scotus-2022-21-454`, Courtroom Cross-Exam): "I don't believe, Justice Sotomayor, that EPA has ever made such a -- such a distinction. And, certainly, in the position of someone like the Sacketts, there practically is no distinction. Whether it's subsurface or really subsurface --"
  - *David H. Thompson* (`scotus-2022-21-1271`, Courtroom Cross-Exam): "Yeah, I think, respectfully, Your Honor, you are because, even though we actually think that's an accurate description of what happened here, that's not our position in this Court. Our court is assume that the North Carolina Supreme Court…"
- **Non-Fit Boundary:** Reads as legalistic evasion if overused on simple factual questions that deserve a direct 'yes' or 'no' without qualification.
- **Recommended Practice Moves:**
  - Answer the narrow factual core first, then separate the conflated premise ('Two distinct issues...').
  - Keep vocal composure and avoid mirroring the questioner's hostility or speed.
  - Anchor your distinction to an objective criterion, statute, or dated record.

### 4. The Contrast-Pivot Debater (`contrast_pivot_debater`)

- **Status:** `provisional` | **Arena Fit:** Formal Debate | **Role Fit:** `debate_candidate` | **Primary Engine:** `frame_reality_control` | **Sparring Persona:** `oxford_debate`
- **Signature Metric:** Arena Frame-Pivot Rate (per 1k words): **0.79** (across 20 arena transcripts; median 17.0w/turn; dominant move family: `explicit_signpost`)
- **Core Mechanism:** Wins contested multi-audience exchanges by naming the opponent's frame explicitly, drawing a sharp binary contrast ('instead of X, the real choice is Y'), and pivoting to concrete voter/stakeholder outcomes before the clock expires.
- **Observable Behavioral Markers:**
  - High frame-pivot density (0.79/1k words) and compression spikes (37.77/10k words) across 20 formal debates.
  - Substantive candidate responses (median 17.0 words/turn) paired with concrete numbers/dates (12.13/1k words).
  - High inclusive-identity framing (we-ratio 0.52) under moderator time pressure.
- **Verbatim Transcript Excerpts (Mined Directly From Local Corpus):**
  - *Biden* (`cpd-2012-vp`, Formal Debate): "That’s — that’s why we should send Americans in to do the job, instead of the — you’d rather Americans be going in doing the job instead of the trainees?"
  - *Kaine* (`cpd-2016-vp`, Formal Debate): "Or instead of you violating the Constitution by blocking people based on their national origin rather than whether they’re dangerous."
- **Non-Fit Boundary:** Alienates technical or judicial audiences when contrast slogans substitute for answering the specific evidence question on the table.
- **Recommended Practice Moves:**
  - Use crisp 'Not X, but Y' contrast frames to redefine the scoreboard in one sentence.
  - Grant a narrow point cleanly before pivoting to the higher-leverage criterion.
  - Land a short punchline sentence (<=8 words) right after a longer evidence setup.

### 5. The Moral-Elevation Orator (`moral_elevation_orator`)

- **Status:** `provisional` | **Arena Fit:** Motivational Keynote | **Role Fit:** `keynote_orator` | **Primary Engine:** `emotional_transport_elevation` | **Sparring Persona:** `oxford_debate`
- **Signature Metric:** Inclusive 'We' Pronoun Ratio: **0.3918** (across 88 arena transcripts; median 56.0w/turn; dominant move family: `uncertainty_boundary`)
- **Core Mechanism:** Elevates a room from tactical dispute to shared civic or collective identity through inclusive 'we' framing, rhythmic sentence-length compression spikes, and concrete moral stakes.
- **Observable Behavioral Markers:**
  - Strong inclusive identity framing (we-ratio 0.39) across 88 landmark speeches & keynotes.
  - High sentence-length compression spikes (31.57/10k words) pairing expansive build-ups with short declarative landings.
  - Measured delivery cadence (147.7 WPM median on timestamped keynotes; 9.88 pauses >=600ms/1k words).
- **Verbatim Transcript Excerpts (Mined Directly From Local Corpus):**
  - *George W. Bush* (`bush-2001-9-11-address`, Motivational Keynote): "Tonight, we are a country awakened to danger and called to defend freedom. Our grief has turned to anger, and anger to resolution. Whether we bring our enemies to justice, or bring justice to our enemies, justice will be done."
  - *Lyndon B. Johnson* (`lbj-1964-great-society`, Motivational Keynote): "The purpose of protecting the life of our Nation and preserving the liberty of our citizens is to pursue the happiness of our people. Our success in that pursuit is the test of our success as a Nation."
- **Non-Fit Boundary:** Sounds performative or hollow in operational status reviews, incident postmortems, or cross-examinations where listeners want immediate root-cause facts.
- **Recommended Practice Moves:**
  - Shift from 'I' to shared 'we' when naming the stakes and collective identity.
  - Follow a long contextual build-up (>=20 words) with a 4–8 word declarative landing.
  - Anchor high values to one concrete historical or lived human detail.

### 6. The Executive Bottom-Line Architect (`executive_bottom_line_architect`)

- **Status:** `provisional` | **Arena Fit:** Executive Q&A | **Role Fit:** `executive_coach` | **Primary Engine:** `attention_predictive_control` | **Sparring Persona:** `board_cfo`
- **Signature Metric:** Median Speaking Cadence (WPM): **186.3** (across 148 arena transcripts; median 2001.5w/turn; dominant move family: `explicit_signpost`)
- **Core Mechanism:** Protects scarce executive working memory by front-loading the decision headline (BLUF), numbering the 2–3 supporting pillars explicitly, and stating honest uncertainty boundaries before objections arise.
- **Observable Behavioral Markers:**
  - High explicit signposting & contrast-reframe density across 148 executive/communication coaching transcripts (531,389 words).
  - Crisp median sentence length (11.0 words/sentence) and deliberate pacing (186.3 WPM median).
  - Elevated question-hook & direct-framing rate (8.47 questions/1k words) to keep rooms oriented.
- **Verbatim Transcript Excerpts (Mined Directly From Local Corpus):**
  - *Alexander Lyon* (`alexander-lyon-wave-1/111-INmXTEJAVUQ`, Executive Q&A): "The bottom line is anybody can be classy. Number one, classy people use a moderate volume."
  - *Jefferson Fisher* (`jefferson-fisher-wave-1/108-l-yx1ewCwkU`, Executive Q&A): "Rule number one in my book, there are three rules. It's rule number one, say it with control."
- **Non-Fit Boundary:** Can feel cold or overly transactional in grief, conflict repair, or narrative keynotes where listeners need emotional resonance before a numbered framework.
- **Recommended Practice Moves:**
  - State the bottom-line recommendation in sentence one (15–55 crisp words).
  - Number your route explicitly ('Three constraints: first..., second..., third...').
  - Name the exact tradeoff or uncertainty boundary upfront to preempt skepticism.

### 7. The Scene-First Storyteller (`scene_first_storyteller`)

- **Status:** `provisional` | **Arena Fit:** Stand-up & Storytelling | **Role Fit:** `storyteller_comic` | **Primary Engine:** `emotional_transport_elevation` | **Sparring Persona:** `hostile_journalist`
- **Signature Metric:** Compression Spikes (per 10k words): **28.59** (across 274 arena transcripts; median 479.5w/turn; dominant move family: `uncertainty_boundary`)
- **Core Mechanism:** Drops listeners directly into a specific time, place, and sensory moment without throat-clearing, building prediction tension until a tight, high-contrast turn reveals the human stake.
- **Observable Behavioral Markers:**
  - Grounded in 274 storytelling & stand-up transcripts (393,895 words).
  - Strong first-person narrative perspective (we-ratio 0.12) with frequent compression spikes (28.59/10k words).
  - Conversational cadence (135.2 WPM median) with rhythmic pauses (0.86 pauses >=600ms/1k words).
- **Verbatim Transcript Excerpts (Mined Directly From Local Corpus):**
  - *Matthew Dicks* (`matthew-dicks-wave-1/042-DenjA_cxkQI`, Stand-up & Storytelling): "I am standing in a line at Trader Joe's, and I cannot believe I'm standing in a line at Trader Joe's because I hate."
  - *Ali Siddiq* (`ali-siddiq-wave-2/010-0jPUikpbyck`, Stand-up & Storytelling): "I last week This last week I took him to an abandoned building. Ain't no it this this building is about to be condemned."
- **Non-Fit Boundary:** Loses impatient boardrooms or hostile questioners if the scene runs past 20–30 seconds without connecting to the decision or question asked.
- **Recommended Practice Moves:**
  - Open at a concrete place and moment ('I was sitting in...') rather than summarizing the theme.
  - Withhold the lesson until the listener has felt the 5-second turning point.
  - Trim backstory ruthlessly so every detail serves the turn.

### 8. The Benign-Violation Room Calibrator (`benign_violation_calibrator`)

- **Status:** `provisional` | **Arena Fit:** Stand-up & Storytelling | **Role Fit:** `storyteller_comic` | **Primary Engine:** `humor_status_recovery` | **Sparring Persona:** `hostile_journalist`
- **Signature Metric:** Pauses >= 600ms (per 1k words): **0.86** (across 274 arena transcripts; median 479.5w/turn; dominant move family: `uncertainty_boundary`)
- **Core Mechanism:** Releases room tension and lowers threat defenses by naming an unspoken shared violation playfully, letting a deliberate pause carry the laugh or recognition, and calling back earlier details to make the audience co-authors.
- **Observable Behavioral Markers:**
  - Deliberate pause timing (0.86 pauses >=600ms/1k words) and short punchline landings (median 7.0 words/sentence).
  - High conversational energy (135.2 WPM median) paired with shared-reality markers and callbacks.
  - Punches at shared absurdities or self-status rather than punching down at listeners.
- **Verbatim Transcript Excerpts (Mined Directly From Local Corpus):**
  - *Andrew Tarvin* (`andrew-tarvin-wave-1/010-s48guxtM4x4`, Stand-up & Storytelling): "I learned there from a fantastic uh comedian she's incredible humorous named Janine uh Robertson or Jeannie Robertson and she always said the biggest takeaway is any presentation that you do try to make it five percent better than the"
  - *Andrew Tarvin* (`andrew-tarvin-wave-1/043-ySwRawWFygQ`, Stand-up & Storytelling): "I need to lead off with a story or a joke or something like to break the ice and that's not at all what I'm talking about I'm talking about using storytelling to actually deliver your leadership message and to affect the change that yo"
- **Non-Fit Boundary:** Fails sharply in solemn crisis communications, regulatory accountability hearings, or when used to deflect responsibility for harm.
- **Recommended Practice Moves:**
  - Name the unspoken tension in the room as a shared observation before pivoting to substance.
  - Hold a clean 0.6s–1.2s pause after the turn so the room registers the beat.
  - Callback an earlier concrete image in your close to reward attentive listeners.

## Verification & Provenance

- Machine-readable artifact: `analysis/speaker-archetypes.json`
- Generator script: `scripts/build_speaker_archetypes.py`
- Studio bundle integration: `scripts/build_speaking_studio_bundle.py` (schema `1.9`)
- Move-first practice foundation: [analysis/transcript-backed-concrete-speaking-approaches.md](transcript-backed-concrete-speaking-approaches.md)
