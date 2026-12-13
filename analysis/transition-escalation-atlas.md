# Cross-Arena Move-Transition & Escalation Atlas (585 Transcripts)

> **Canonical Move Anchor:** All 12 move families in this atlas ground back to the
> concrete speaking moves catalog in `analysis/transcript-backed-concrete-speaking-approaches.md`.

## Provisional Epistemic Boundary

- **Epistemic Status:** `provisional` (`0/18` communication jobs promoted).
- **Claim Boundary:** Provisional descriptive Move -> Next-Move Markov transition atlas mined across all 585 local transcripts (18 corpora, 6 arenas; 0/18 communication jobs promoted). Reflects empirical lexical co-sequence only — not causal proof of persuasion effectiveness.
- **Verification Gate:** `54/54` (`100.0%`) verbatim transition examples verified directly against source files on disk via `scripts/build_transition_escalation_atlas.py`.
- **JSON Artifact:** `analysis/transition-escalation-atlas.json`

## Corpus Coverage Summary

| Metric | Value |
|---|---:|
| Total Transcripts Scanned | 585 |
| Primary Portal Transcripts (4 portals) | 105 |
| YouTube Transcripts (14 corpora) | 480 |
| Corpora Covered | 18 |
| Canonical Arenas Covered | 6 |
| Canonical Move Families | 12 |
| Transcripts With >=1 Local Transition | 383 |
| Total Move Events Detected | 6843 |
| Total Local Transitions (`A -> B`, `A != B`) | 4002 |
| Same-Speaker Transitions | 3332 |
| Cross-Speaker Transitions | 670 |
| Disk-Verified Verbatim Transition Examples | 54 / 54 (100.0%) |

## Global Move Catalog & Recommended Next Moves

| Move Family | Label | Total Events | Outgoing Transitions | Top Empirical Next Moves (`prob`, `lift`) |
|---|---|---:|---:|---|
| `opening_orientation` | Opening Orientation & Route | 186 | 107 | `question_hook` (24.3%, n=26, lift=1.32x), `contrast_reframe` (22.4%, n=24, lift=1.31x), `humor_callback` (11.2%, n=12, lift=0.51x) |
| `contrast_reframe` | Contrast & Reframe | 1217 | 653 | `question_hook` (32.6%, n=213, lift=1.77x), `humor_callback` (21.6%, n=141, lift=0.98x), `explicit_signpost` (14.7%, n=96, lift=1.54x) |
| `concession_pivot` | Concession Before Pivot | 279 | 165 | `contrast_reframe` (26.1%, n=43, lift=1.52x), `question_hook` (19.4%, n=32, lift=1.05x), `humor_callback` (15.2%, n=25, lift=0.69x) |
| `story_scene_entry` | Concrete Story Scene | 647 | 387 | `humor_callback` (37.0%, n=143, lift=1.67x), `contrast_reframe` (16.8%, n=65, lift=0.98x), `question_hook` (15.2%, n=59, lift=0.83x) |
| `question_hook` | Direct Listener Question | 1299 | 755 | `humor_callback` (30.3%, n=229, lift=1.37x), `contrast_reframe` (24.9%, n=188, lift=1.45x), `uncertainty_boundary` (9.9%, n=75, lift=1.05x) |
| `metaphor_analogy` | Metaphor & Analogy Anchor | 199 | 129 | `contrast_reframe` (31.0%, n=40, lift=1.81x), `question_hook` (22.5%, n=29, lift=1.22x), `humor_callback` (15.5%, n=20, lift=0.7x) |
| `explicit_signpost` | Explicit Structural Signpost | 741 | 402 | `contrast_reframe` (23.4%, n=94, lift=1.37x), `question_hook` (19.4%, n=78, lift=1.05x), `humor_callback` (17.2%, n=69, lift=0.78x) |
| `uncertainty_boundary` | Honest Boundary & Qualification | 649 | 454 | `humor_callback` (48.5%, n=220, lift=2.19x), `question_hook` (17.8%, n=81, lift=0.97x), `contrast_reframe` (11.0%, n=50, lift=0.64x) |
| `value_elevation` | Value-Frame Elevation | 152 | 76 | `question_hook` (25.0%, n=19, lift=1.36x), `contrast_reframe` (23.7%, n=18, lift=1.38x), `explicit_signpost` (14.5%, n=11, lift=1.51x) |
| `audience_call` | Audience Invitation & Next Step | 243 | 147 | `question_hook` (23.1%, n=34, lift=1.25x), `contrast_reframe` (21.1%, n=31, lift=1.23x), `explicit_signpost` (14.3%, n=21, lift=1.49x) |
| `humor_callback` | Shared-Reality Humor & Callback | 1154 | 676 | `question_hook` (23.4%, n=158, lift=1.27x), `uncertainty_boundary` (23.2%, n=157, lift=2.47x), `contrast_reframe` (17.9%, n=121, lift=1.05x) |
| `compression_headline` | Headline Compression | 77 | 51 | `contrast_reframe` (21.6%, n=11, lift=1.26x), `explicit_signpost` (17.6%, n=9, lift=1.84x), `question_hook` (17.6%, n=9, lift=0.96x) |

## Per-Arena Top Move Transitions (All 6 Canonical Arenas)

### Courtroom Cross-Exam (`courtroom_cross_exam`)
- **Transcripts Scanned:** 25 | **Local Transitions:** 827 | **Epistemic Status:** `provisional`

| From Move | To Move | Count | P(To \| From) | Lift | Same-Speaker | Cross-Speaker |
|---|---|---:|---:|---:|---:|---:|
| `contrast_reframe` | `question_hook` | 84 | 43.3% | 1.65x | 41 | 43 |
| `question_hook` | `contrast_reframe` | 75 | 37.7% | 1.52x | 36 | 39 |
| `question_hook` | `uncertainty_boundary` | 34 | 17.1% | 1.7x | 19 | 15 |
| `uncertainty_boundary` | `question_hook` | 33 | 35.5% | 1.35x | 17 | 16 |
| `contrast_reframe` | `explicit_signpost` | 23 | 11.9% | 1.36x | 13 | 10 |
| `question_hook` | `concession_pivot` | 22 | 11.1% | 1.73x | 14 | 8 |
| `contrast_reframe` | `uncertainty_boundary` | 22 | 11.3% | 1.13x | 13 | 9 |
| `uncertainty_boundary` | `contrast_reframe` | 22 | 23.7% | 0.95x | 12 | 10 |

### Congressional Hearing (`congressional_hearing`)
- **Transcripts Scanned:** 30 | **Local Transitions:** 338 | **Epistemic Status:** `provisional`

| From Move | To Move | Count | P(To \| From) | Lift | Same-Speaker | Cross-Speaker |
|---|---|---:|---:|---:|---:|---:|
| `contrast_reframe` | `question_hook` | 19 | 29.2% | 1.67x | 11 | 8 |
| `story_scene_entry` | `contrast_reframe` | 17 | 32.7% | 1.65x | 4 | 13 |
| `explicit_signpost` | `contrast_reframe` | 15 | 39.5% | 1.99x | 11 | 4 |
| `contrast_reframe` | `explicit_signpost` | 14 | 21.5% | 1.73x | 6 | 8 |
| `question_hook` | `contrast_reframe` | 14 | 25.4% | 1.28x | 10 | 4 |
| `question_hook` | `story_scene_entry` | 12 | 21.8% | 1.51x | 7 | 5 |
| `contrast_reframe` | `story_scene_entry` | 12 | 18.5% | 1.27x | 7 | 5 |
| `audience_call` | `contrast_reframe` | 8 | 25.8% | 1.3x | 4 | 4 |

### Formal Debate (`formal_debate`)
- **Transcripts Scanned:** 20 | **Local Transitions:** 234 | **Epistemic Status:** `provisional`

| From Move | To Move | Count | P(To \| From) | Lift | Same-Speaker | Cross-Speaker |
|---|---|---:|---:|---:|---:|---:|
| `explicit_signpost` | `story_scene_entry` | 22 | 34.9% | 1.57x | 16 | 6 |
| `story_scene_entry` | `explicit_signpost` | 16 | 33.3% | 1.39x | 6 | 10 |
| `contrast_reframe` | `story_scene_entry` | 10 | 35.7% | 1.61x | 5 | 5 |
| `explicit_signpost` | `question_hook` | 10 | 15.9% | 1.33x | 5 | 5 |
| `story_scene_entry` | `question_hook` | 9 | 18.8% | 1.57x | 0 | 9 |
| `story_scene_entry` | `contrast_reframe` | 9 | 18.8% | 1.46x | 4 | 5 |
| `explicit_signpost` | `contrast_reframe` | 9 | 14.3% | 1.11x | 4 | 5 |
| `question_hook` | `explicit_signpost` | 8 | 34.8% | 1.45x | 2 | 6 |

### Motivational Keynote (`motivational_keynote`)
- **Transcripts Scanned:** 88 | **Local Transitions:** 277 | **Epistemic Status:** `provisional`

| From Move | To Move | Count | P(To \| From) | Lift | Same-Speaker | Cross-Speaker |
|---|---|---:|---:|---:|---:|---:|
| `question_hook` | `humor_callback` | 25 | 41.0% | 1.53x | 25 | 0 |
| `story_scene_entry` | `humor_callback` | 22 | 47.8% | 1.79x | 22 | 0 |
| `humor_callback` | `question_hook` | 15 | 26.8% | 1.24x | 15 | 0 |
| `contrast_reframe` | `question_hook` | 12 | 41.4% | 1.91x | 12 | 0 |
| `humor_callback` | `story_scene_entry` | 12 | 21.4% | 1.75x | 12 | 0 |
| `story_scene_entry` | `question_hook` | 12 | 26.1% | 1.2x | 12 | 0 |
| `humor_callback` | `contrast_reframe` | 9 | 16.1% | 1.44x | 9 | 0 |
| `uncertainty_boundary` | `question_hook` | 7 | 35.0% | 1.62x | 7 | 0 |

### Executive Q&A (`executive_qa`)
- **Transcripts Scanned:** 148 | **Local Transitions:** 1035 | **Epistemic Status:** `provisional`

| From Move | To Move | Count | P(To \| From) | Lift | Same-Speaker | Cross-Speaker |
|---|---|---:|---:|---:|---:|---:|
| `question_hook` | `contrast_reframe` | 87 | 38.8% | 1.59x | 87 | 0 |
| `contrast_reframe` | `question_hook` | 84 | 38.2% | 1.73x | 84 | 0 |
| `explicit_signpost` | `contrast_reframe` | 45 | 31.5% | 1.29x | 45 | 0 |
| `contrast_reframe` | `explicit_signpost` | 43 | 19.6% | 1.51x | 43 | 0 |
| `explicit_signpost` | `question_hook` | 35 | 24.5% | 1.11x | 35 | 0 |
| `contrast_reframe` | `humor_callback` | 29 | 13.2% | 1.29x | 29 | 0 |
| `humor_callback` | `question_hook` | 27 | 26.5% | 1.2x | 27 | 0 |
| `question_hook` | `humor_callback` | 27 | 12.0% | 1.18x | 27 | 0 |

### Stand-up & Storytelling (`standup_storytelling`)
- **Transcripts Scanned:** 274 | **Local Transitions:** 1291 | **Epistemic Status:** `provisional`

| From Move | To Move | Count | P(To \| From) | Lift | Same-Speaker | Cross-Speaker |
|---|---|---:|---:|---:|---:|---:|
| `uncertainty_boundary` | `humor_callback` | 192 | 75.9% | 1.55x | 192 | 0 |
| `question_hook` | `humor_callback` | 159 | 82.4% | 1.68x | 159 | 0 |
| `humor_callback` | `uncertainty_boundary` | 138 | 31.2% | 2.17x | 138 | 0 |
| `story_scene_entry` | `humor_callback` | 108 | 72.0% | 1.47x | 108 | 0 |
| `humor_callback` | `question_hook` | 95 | 21.5% | 1.91x | 95 | 0 |
| `contrast_reframe` | `humor_callback` | 89 | 76.1% | 1.55x | 89 | 0 |
| `humor_callback` | `contrast_reframe` | 73 | 16.5% | 2.15x | 73 | 0 |
| `humor_callback` | `story_scene_entry` | 71 | 16.1% | 1.9x | 71 | 0 |

## Cross-Speaker Adversarial Escalation (3 Multi-Speaker Portals)

- **Portals Included:** `oyez-scotus`, `govinfo-congress`, `cpd-debates`
- **Total Cross-Speaker Transitions:** 670
- **Epistemic Status:** `provisional`

| Speaker A Move | Speaker B Counter-Move | Count | P(B \| A) | Lift |
|---|---|---:|---:|---:|
| `contrast_reframe` | `question_hook` | 53 | 37.9% | 1.64x |
| `question_hook` | `contrast_reframe` | 44 | 33.1% | 1.61x |
| `contrast_reframe` | `explicit_signpost` | 23 | 16.4% | 1.1x |
| `story_scene_entry` | `contrast_reframe` | 22 | 30.1% | 1.46x |
| `question_hook` | `explicit_signpost` | 21 | 15.8% | 1.06x |
| `explicit_signpost` | `question_hook` | 20 | 29.4% | 1.27x |
| `question_hook` | `uncertainty_boundary` | 17 | 12.8% | 1.82x |
| `uncertainty_boundary` | `question_hook` | 16 | 32.0% | 1.38x |
| `story_scene_entry` | `explicit_signpost` | 15 | 20.5% | 1.38x |
| `concession_pivot` | `question_hook` | 14 | 31.8% | 1.38x |
| `story_scene_entry` | `question_hook` | 14 | 19.2% | 0.83x |
| `contrast_reframe` | `story_scene_entry` | 13 | 9.3% | 1.22x |

## Representative Disk-Verified Transition Examples (2 per Arena)

### tr-001 — Courtroom Cross-Exam: `contrast_reframe` -> `question_hook`
- **Source:** `raw-material/portals/oyez-scotus/clean/scotus-2022-21-454.txt` (lines 753 -> 755, `exact_literal`, Cross-speaker (`Brian H. Fletcher` -> `Neil Gorsuch`))
- **From (`Contrast & Reframe`):** "Respectfully, Justice Gorsuch, in law, I think there's a qualitative standard with guideposts that isn't determinative."
- **To (`Direct Listener Question`):** "You can call out your local friendly agent and he'll tell you, yes or no?"

### tr-002 — Courtroom Cross-Exam: `explicit_signpost` -> `concession_pivot`
- **Source:** `raw-material/portals/oyez-scotus/clean/scotus-2023-22-807.txt` (lines 83 -> 85, `exact_literal`, Cross-speaker (`Elena Kagan` -> `John M. Gore`))
- **From (`Explicit Structural Signpost`):** "That's subject to the clear error standard, going back to Justice Thomas's question."
- **To (`Concession Before Pivot`):** "To the extent we've also made a clear error argument, I agree, but we've pointed out that the district court failed to properly apply the standards the district court required in Cooper."

### tr-010 — Congressional Hearing: `audience_call` -> `uncertainty_boundary`
- **Source:** `raw-material/portals/govinfo-congress/clean/chrg-118shrg55848.txt` (lines 123 -> 125, `exact_literal`, Cross-speaker (`Senator Cassidy` -> `Ms. Heim`))
- **From (`Audience Invitation & Next Step`):** "We are going to try this drug versus placebo to see if this drug is beneficial."
- **To (`Honest Boundary & Qualification`):** "I don't know if it is trials necessarily. But again, they have learned that there is COVID in the stool, right."

### tr-011 — Congressional Hearing: `story_scene_entry` -> `uncertainty_boundary`
- **Source:** `raw-material/portals/govinfo-congress/clean/chrg-118hhrg54569.txt` (lines 37 -> 39, `exact_literal`, Cross-speaker (`Mr. Grothman` -> `Mr. Homan`))
- **From (`Concrete Story Scene`):** "Is that accurate, 30 times more people coming into the interior of this country than 2 years ago?"
- **To (`Honest Boundary & Qualification`):** "It depends on what month you look at, but overall, as I explained earlier, total encounters are 5 times as many under this Administration than Trump, and the gentleman to my left talks about percentages of people being removed under Trump, removed under Biden."

### tr-019 — Formal Debate: `value_elevation` -> `explicit_signpost`
- **Source:** `raw-material/portals/cpd-debates/clean/cpd-2008-presidential-2.txt` (lines 277 -> 281, `exact_literal`, Cross-speaker (`McCain` -> `Obama`))
- **From (`Value-Frame Elevation`):** "But, at the end of the day, my friend, I have to tell you again, and you know what it’s like to serve, and you know what it’s like to sacrifice, but we can never allow a second Holocaust to take place."
- **To (`Explicit Structural Signpost`):** "Well, Terry, first of all, we honor your service, and we’re grateful for it."

### tr-020 — Formal Debate: `question_hook` -> `story_scene_entry`
- **Source:** `raw-material/portals/cpd-debates/clean/cpd-2016-vp.txt` (lines 421 -> 423, `exact_literal`, Cross-speaker (`Kaine` -> `Quijano`))
- **From (`Direct Listener Question`):** "When Donald Trump says Mexicans are rapists and criminals, Mexican immigrants, when Donald Trump says about your judge, a Hoosier judge, he said that Judge Curiel was unqualified to hear a case because his parents were Mexican, I can’t imagine how you could defend that."
- **To (`Concrete Story Scene`):** "Do you think the world today is a safer or more dangerous place than it was eight years ago?"

### tr-028 — Motivational Keynote: `value_elevation` -> `contrast_reframe`
- **Source:** `raw-material/portals/millercenter-speeches/clean/carter-1979-crisis-confidence.txt` (lines 49 -> 49, `exact_literal`, Same speaker)
- **From (`Value-Frame Elevation`):** "And this one from a labor leader got to the heart of it: ""
- **To (`Contrast & Reframe`):** "The real issue is freedom. We must deal with the energy problem on a war footing.""

### tr-029 — Motivational Keynote: `story_scene_entry` -> `humor_callback`
- **Source:** `raw-material/youtube/transcripts/ted-wave-2-starter/clean/006-owRN5fVLoEk.txt` (lines 136 -> 139, `exact_slice_ws_collapsed`, Same speaker)
- **From (`Concrete Story Scene`):** "And it started with Christy. She came to me one day, "What's my thing?" ("
- **To (`Shared-Reality Humor & Callback`):** "Laughter) And I kind of think we all have a thing, right?"

### tr-037 — Executive Q&A: `question_hook` -> `contrast_reframe`
- **Source:** `raw-material/youtube/transcripts/think-fast-talk-smart-wave-1/clean/019-63Sv85jlYWg.txt` (lines 124 -> 128, `exact_slice_ws_collapsed`, Same speaker)
- **From (`Direct Listener Question`):** "And so I simply said to the director of the facility, what if we had that nurse stay with her and have the nurse travel"
- **To (`Contrast & Reframe`):** "rather than her get someone new? And they said that'd be fine and she said that'd be fine and so we solved the problem."

### tr-038 — Executive Q&A: `contrast_reframe` -> `question_hook`
- **Source:** `raw-material/youtube/transcripts/think-fast-talk-smart-wave-1/clean/001-8w9HaJcHYD8.txt` (lines 73 -> 76, `exact_slice_ws_collapsed`, Same speaker)
- **From (`Contrast & Reframe`):** "Rather than just thinking about projecting your voice forward, actually pick a place where you want to put your voice."
- **To (`Direct Listener Question`):** "So, imagine you're in a conference room sitting around a large table, you're at one end, and there are people far away from you."

### tr-046 — Stand-up & Storytelling: `humor_callback` -> `concession_pivot`
- **Source:** `raw-material/youtube/transcripts/dry-bar-comedy-wave-2-starter/clean/040-QOX9nT-laHk.txt` (lines 187 -> 191, `exact_slice_ws_collapsed`, Same speaker)
- **From (`Shared-Reality Humor & Callback`):** "I did that joke in Cincinnati, Ohio, where I'm from, and a woman in the audience yelled out, "He's a sexy boy." And I was like, ""
- **To (`Concession Before Pivot`):** "You're right, he is a sexy boy. I'm just jealous." And she's like, "No, I said he's a Cincy boy."

### tr-047 — Stand-up & Storytelling: `question_hook` -> `uncertainty_boundary`
- **Source:** `raw-material/youtube/transcripts/dry-bar-comedy-wave-2-starter/clean/010-GXHijJg7usE.txt` (lines 5 -> 9, `exact_slice_ws_collapsed`, Same speaker)
- **From (`Direct Listener Question`):** "He says, "Hey , dude, did you know that Mark Davis' mom died ?" I reply : ""
- **To (`Honest Boundary & Qualification`):** "I don't know any Mark Davis, man." He's like, "Sticks, man." "Stinky's mom died." I say: " Why didn't you say that right away?" This is my first time in Utah."
