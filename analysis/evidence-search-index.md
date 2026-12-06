# Verbatim Evidence Search Index (18 Corpora, 585 Transcripts)

> **Epistemic Status:** `provisional` — **0/18** canonical communication jobs promoted.
> Provisional verbatim turning-point excerpts mined and 100% disk-verified across all 18 corpora (585 transcripts; 0/18 communication jobs promoted; descriptive evidence only until human reviewer, learner pilot, and blinded listener outcome gates close).
> Move-first synthesis anchor: [analysis/transcript-backed-concrete-speaking-approaches.md](transcript-backed-concrete-speaking-approaches.md).

## Summary Metrics

- **Total Disk-Verified Excerpts:** 335 (`335/335`, `100.0%` verified on disk)
- **Primary Portal Excerpts:** 130 (`exact_literal` byte-for-byte match)
- **YouTube Transcript Excerpts:** 205 (`exact_slice_ws_collapsed` match)
- **Corpora Covered:** 18 / 18
- **Canonical Arenas Covered:** 6 / 6
- **Canonical Roles Covered:** 9 / 9
- **Master Speaker Archetypes Covered:** 8 / 8
- **Structural Move Families Covered:** 12 / 12
- **Machine-Readable Artifact:** `analysis/evidence-search-index.json`
- **Generator Script:** `scripts/build_evidence_search_index.py`

## Coverage by Arena (6 / 6)

| Arena | Label | Excerpts |
|---|---|---:|
| `courtroom_cross_exam` | Courtroom Cross-Exam | 35 |
| `congressional_hearing` | Congressional Hearing | 35 |
| `formal_debate` | Formal Debate | 30 |
| `motivational_keynote` | Motivational Keynote | 65 |
| `executive_qa` | Executive Q&A | 108 |
| `standup_storytelling` | Stand-up & Storytelling | 62 |

## Coverage by Corpus (18 / 18)

| Corpus | Source Type | Arena | Excerpts |
|---|---|---|---:|
| `oyez-scotus` | `primary` | `courtroom_cross_exam` | 35 |
| `govinfo-congress` | `primary` | `congressional_hearing` | 35 |
| `cpd-debates` | `primary` | `formal_debate` | 30 |
| `millercenter-speeches` | `primary` | `motivational_keynote` | 30 |
| `ted-wave-2-starter` | `youtube` | `motivational_keynote` | 20 |
| `toastmasters-wave-1` | `youtube` | `motivational_keynote` | 15 |
| `alexander-lyon-wave-1` | `youtube` | `executive_qa` | 15 |
| `jefferson-fisher-wave-1` | `youtube` | `executive_qa` | 18 |
| `think-fast-talk-smart-wave-1` | `youtube` | `executive_qa` | 15 |
| `ultraspeaking-wave-1` | `youtube` | `executive_qa` | 15 |
| `vinh-giang-wave-1` | `youtube` | `executive_qa` | 15 |
| `chad-littlefield-wave-1` | `youtube` | `executive_qa` | 15 |
| `charisma-on-command-wave-1` | `youtube` | `executive_qa` | 15 |
| `ali-siddiq-wave-2` | `youtube` | `standup_storytelling` | 20 |
| `dry-bar-comedy-wave-2-starter` | `youtube` | `standup_storytelling` | 15 |
| `andrew-tarvin-wave-1` | `youtube` | `standup_storytelling` | 12 |
| `matthew-dicks-wave-1` | `youtube` | `standup_storytelling` | 12 |
| `stand-up-studios-wave-3-starter` | `youtube` | `standup_storytelling` | 3 |

## Coverage by Structural Move Family

| Move Family | Label | Excerpts |
|---|---|---:|
| `contrast_reframe` | Contrast & Reframe | 103 |
| `question_hook` | Direct Listener Question | 55 |
| `explicit_signpost` | Explicit Structural Signpost | 51 |
| `story_scene_entry` | Concrete Story Scene | 36 |
| `value_elevation` | Value-Frame Elevation | 28 |
| `humor_callback` | Shared-Reality Humor & Callback | 19 |
| `compression_headline` | Headline Compression | 14 |
| `uncertainty_boundary` | Honest Boundary & Qualification | 7 |
| `audience_call` | Audience Invitation & Next Step | 6 |
| `concession_pivot` | Concession Before Pivot | 6 |
| `metaphor_analogy` | Metaphor & Analogy Anchor | 5 |
| `opening_orientation` | Opening Orientation & Route | 5 |

## Featured Disk-Verified Excerpts by Arena

### Courtroom Cross-Exam (`courtroom_cross_exam`)

- **ev-001** (John G. Roberts, Jr. · `oyez-scotus` · `question_hook` · `hypothetical_stress_test` · `provisional`):
  > "What if it's -- what if it's one of these, you know, crime waves, whether it's, you know, a celebrated spate of murders carried out by a particular person -- I don't know who that is -- you know, the Son of Sam or somebody else?"
  - Verified file: `raw-material/portals/oyez-scotus/clean/scotus-2021-20-843.txt` (lines 355-355, chars 62735-62963, `exact_literal`)
- **ev-002** (Amy Coney Barrett · `oyez-scotus` · `question_hook` · `hypothetical_stress_test` · `provisional`):
  > "I mean, what if it wasn't a fulsome record? What if, you know, the hearsay rules are, you know, one-offs or what if this is just made by the secretary of state without much process at all?"
  - Verified file: `raw-material/portals/oyez-scotus/clean/scotus-2023-23-719.txt` (lines 877-877, chars 80162-80350, `exact_literal`)

### Congressional Hearing (`congressional_hearing`)

- **ev-036** (Senator Kennedy · `govinfo-congress` · `question_hook` · `hypothetical_stress_test` · `provisional`):
  > "What if we cut our spending 1 percent, 1 percent? What if we turned to every single department head in the Federal Government, and said next year you're going to cut your spending 1 percent."
  - Verified file: `raw-material/portals/govinfo-congress/clean/chrg-118shrg56441.txt` (lines 329-329, chars 65208-65398, `exact_literal`)
- **ev-037** (Dr. Joyce · `govinfo-congress` · `question_hook` · `binary_record_lock` · `provisional`):
  > "A simple yes or no. Do you feel that we have the answers to the requests for information that for the last 13 months we have been reaching out to you? Yes or no. Have those been provided?"
  - Verified file: `raw-material/portals/govinfo-congress/clean/chrg-118hhrg54769.txt` (lines 279-279, chars 56568-56755, `exact_literal`)

### Formal Debate (`formal_debate`)

- **ev-071** (Biden · `cpd-debates` · `contrast_reframe` · `contrast_reframe` · `provisional`):
  > "That’s — that’s why we should send Americans in to do the job, instead of the — you’d rather Americans be going in doing the job instead of the trainees?"
  - Verified file: `raw-material/portals/cpd-debates/clean/cpd-2012-vp.txt` (lines 685-685, chars 69943-70096, `exact_literal`)
- **ev-072** (Trump · `cpd-debates` · `explicit_signpost` · `contrast_reframe` · `provisional`):
  > "I haven’t given lots of thought to NATO. But two things. Number one, the 28 countries of NATO, many of them aren’t paying their fair share."
  - Verified file: `raw-material/portals/cpd-debates/clean/cpd-2016-presidential-1.txt` (lines 427-427, chars 73248-73387, `exact_literal`)

### Motivational Keynote (`motivational_keynote`)

- **ev-101** (John F. Kennedy · `millercenter-speeches` · `value_elevation` · `moral_elevation` · `provisional`):
  > "My fellow citizens of the world: ask not what America will do for you, but what together we can do for the freedom of man."
  - Verified file: `raw-material/portals/millercenter-speeches/clean/jfk-1961-inaugural.txt` (lines 51-51, chars 7448-7570, `exact_literal`)
- **ev-102** (Ronald Reagan · `millercenter-speeches` · `value_elevation` · `moral_elevation` · `provisional`):
  > "And our differences are not about weapons but about liberty. When President Kennedy spoke at the City Hall those 24 years ago, freedom was encircled, Berlin was under siege."
  - Verified file: `raw-material/portals/millercenter-speeches/clean/reagan-1987-brandenburg-gate.txt` (lines 29-29, chars 9813-9986, `exact_literal`)

### Executive Q&A (`executive_qa`)

- **ev-166** (Alexander Lyon Communication Coach · `alexander-lyon-wave-1` · `uncertainty_boundary` · `boundary_calibration` · `provisional`):
  > "So refer to them in a supportive and in a conversational way. If somebody asks you a question and you believe that Gary might be the right person to answer it, you would say respectfully, Is Gary here?"
  - Verified file: `raw-material/youtube/transcripts/alexander-lyon-wave-1/clean/067-qM-qKLa4lmo.txt` (lines 105-110, chars 3530-3731, `exact_slice_ws_collapsed`)
- **ev-167** (Alexander Lyon Communication Coach · `alexander-lyon-wave-1` · `uncertainty_boundary` · `contrast_reframe` · `provisional`):
  > "Now, I don't know if the politician he was playing actually said that or if the people who wrote the movie just crafted it."
  - Verified file: `raw-material/youtube/transcripts/alexander-lyon-wave-1/clean/353-VjkCp0MkpS4.txt` (lines 95-98, chars 3875-3998, `exact_slice_ws_collapsed`)

### Stand-up & Storytelling (`standup_storytelling`)

- **ev-274** (Ali Siddiq · `ali-siddiq-wave-2` · `story_scene_entry` · `story_scene_entry` · `provisional`):
  > "He's 14 years old. He's 14. He already 14. I last week This last week I took him to an abandoned building."
  - Verified file: `raw-material/youtube/transcripts/ali-siddiq-wave-2/clean/010-0jPUikpbyck.txt` (lines 164-169, chars 5145-5251, `exact_slice_ws_collapsed`)
- **ev-275** (Ali Siddiq · `ali-siddiq-wave-2` · `story_scene_entry` · `story_scene_entry` · `provisional`):
  > "It's time. I said, "What the hell? We went to two games last week, son. You ain't get no time." He said, "Come today." We go to the game today."
  - Verified file: `raw-material/youtube/transcripts/ali-siddiq-wave-2/clean/010-0jPUikpbyck.txt` (lines 747-751, chars 23070-23213, `exact_slice_ws_collapsed`)
