# Primary-Source Adversarial Turn & Frame-Control Analysis

> **Epistemic Status: `provisional`.** Grounded in real speaker-diarized primary-source transcripts from Supreme Court oral arguments (Oyez), U.S. Congressional hearings (GovInfo), Presidential & Vice Presidential formal debates (Commission on Presidential Debates), and landmark historical speeches (Miller Center), cross-linked to the 27 moves in [transcript-backed-concrete-speaking-approaches.md](transcript-backed-concrete-speaking-approaches.md).

## Primary-Source Quantitative Summary

- **Primary Transcripts Analyzed:** `105` (`22,792` speaker turns, `1,417,501` words)
- **Interruption / Cutoff Markers (`--`):** `3,447`
- **Rapid-Fire Back-and-Forth Bursts (`<=25w` turns):** `6,940`
- **Hypothetical Stress-Tests:** `316`
- **Binary / Record-Lock Questions:** `222`
- **Immediate Responder Classification:** `97` direct closed answers | `29` premise separations / pushbacks | `77` long pivots (`>110w`)
- **Frame-Adoption & Resistance (`3,769` cross-speaker Q→R pairs):** `797` adopted (`21.1%`) | `2,028` resisted (`53.8%`) | `944` partial negotiation | mean lexical overlap `15.1%`
- **Interruption-Recovery (`3,414` cross-speaker cutoff events):** `1,123` substantive completed recoveries (`32.9%`) | `14` explicit floor reclaims

## Arena-Level Discourse Summary

| Arena | Transcripts | Turns | Q→R Pairs | Frame Adoption % | Frame Resistance % | Mean Overlap | Interruption Events | Recovery % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `courtroom_cross_exam` | 25 | 11,273 | 1,849 | 25.3% | 48.8% | 17.3% | 2,978 | 31.6% |
| `congressional_hearing` | 30 | 5,082 | 1,274 | 15.9% | 61.1% | 12.2% | 345 | 44.6% |
| `formal_debate` | 20 | 5,237 | 646 | 19.8% | 53.7% | 14.5% | 91 | 31.9% |
| `motivational_keynote` | 30 | 1,200 | 0 | — | — | — | 0 | — |

## Per-Transcript Adversarial Profile

| Transcript | Arena | Turns | Words | Cutoffs | Hypotheticals | Binary Locks | Premise Sep. | Frame Adoption % | Frame Resistance % | Interruption Recovery % |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2020 First Presidential Debate (Trump-Biden) | `formal_debate` | 856 | 19,265 | 0 | 1 | 4 | 0 | 16.3% | 65.3% | — |
| 2020 Vice Presidential Debate (Harris-Pence) | `formal_debate` | 244 | 15,126 | 0 | 1 | 0 | 0 | 6.1% | 48.5% | — |
| 2020 Second Presidential Debate (Trump-Biden) | `formal_debate` | 352 | 18,196 | 55 | 2 | 1 | 0 | 12.7% | 62.0% | 41.8% |
| 2016 First Presidential Debate (Clinton-Trump) | `formal_debate` | 308 | 16,782 | 0 | 2 | 4 | 0 | 12.9% | 77.4% | — |
| 2016 Vice Presidential Debate (Kaine-Pence) | `formal_debate` | 500 | 17,837 | 1 | 1 | 2 | 0 | 12.8% | 59.0% | 0.0% |
| 2016 Second Presidential Debate (Clinton-Trump T | `formal_debate` | 294 | 16,203 | 0 | 3 | 2 | 0 | 11.4% | 68.6% | — |
| 2016 Third Presidential Debate (Clinton-Trump) | `formal_debate` | 334 | 16,587 | 0 | 0 | 0 | 0 | 21.2% | 48.5% | — |
| 2012 First Presidential Debate (Obama-Romney) | `formal_debate` | 206 | 16,835 | 0 | 2 | 1 | 0 | 34.5% | 48.3% | — |
| 2012 Vice Presidential Debate (Biden-Ryan) | `formal_debate` | 418 | 16,522 | 0 | 4 | 0 | 0 | 14.9% | 61.7% | — |
| 2012 Second Presidential Debate (Obama-Romney) | `formal_debate` | 265 | 18,061 | 32 | 1 | 6 | 0 | 32.1% | 60.7% | 18.8% |
| 2012 Third Presidential Debate (Obama-Romney) | `formal_debate` | 201 | 17,131 | 4 | 0 | 0 | 0 | 21.1% | 57.9% | 0.0% |
| 2008 First Presidential Debate (Obama-McCain) | `formal_debate` | 378 | 32,571 | 0 | 0 | 4 | 0 | 25.0% | 40.0% | — |
| 2008 Vice Presidential Debate (Biden-Palin) | `formal_debate` | 163 | 16,914 | 0 | 0 | 0 | 0 | 33.3% | 43.6% | — |
| 2008 Second Presidential Debate (Obama-McCain) | `formal_debate` | 145 | 15,916 | 0 | 0 | 0 | 0 | 16.3% | 48.8% | — |
| 2008 Third Presidential Debate (Obama-McCain) | `formal_debate` | 171 | 15,250 | 0 | 0 | 1 | 0 | 23.1% | 53.8% | — |
| 1980 Presidential Debate (Carter-Reagan) | `formal_debate` | 126 | 15,082 | 0 | 1 | 0 | 0 | 32.3% | 22.6% | — |
| 1980 Presidential Debate (Reagan-Anderson) | `formal_debate` | 74 | 10,083 | 0 | 1 | 0 | 0 | 15.4% | 69.2% | — |
| 1976 Second Presidential Debate (Ford-Carter) | `formal_debate` | 89 | 13,155 | 0 | 1 | 0 | 0 | 25.0% | 33.3% | — |
| 1960 First Presidential Debate (Kennedy-Nixon) | `formal_debate` | 64 | 10,835 | 0 | 0 | 0 | 0 | 12.5% | 43.8% | — |
| 1960 Fourth Presidential Debate (Kennedy-Nixon) | `formal_debate` | 49 | 10,766 | 0 | 1 | 0 | 0 | 46.2% | 38.5% | — |
| ADMINISTRATION OF UPCOMING ELECTIONS | `congressional_hearing` | 114 | 15,690 | 6 | 2 | 2 | 0 | 26.7% | 40.0% | 100.0% |
| COMMODITY PROGRAMS, CREDIT, AND CROP INSURANCE-- | `congressional_hearing` | 222 | 28,447 | 1 | 2 | 6 | 0 | 29.8% | 40.4% | 100.0% |
| COMMODITY PROGRAMS, CREDIT, AND CROP INSURANCE-- | `congressional_hearing` | 119 | 16,084 | 1 | 1 | 1 | 0 | 14.3% | 53.6% | 0.0% |
| THE CYBER SAFETY REVIEW BOARD: EXPECTATIONS, OUT | `congressional_hearing` | 99 | 10,480 | 4 | 2 | 1 | 0 | 11.5% | 65.4% | 50.0% |
| THE USE OF ARTIFICIAL INTELLIGENCE AT THE LIBRAR | `congressional_hearing` | 63 | 7,955 | 3 | 0 | 0 | 0 | 7.1% | 78.6% | 100.0% |
| REFORMING FEDERAL RECORDS MANAGEMENT TO IMPROVE  | `congressional_hearing` | 66 | 9,328 | 1 | 0 | 1 | 0 | 21.1% | 57.9% | 100.0% |
| STREAMLINING THE FEDERAL. CYBERSECURITY REGULATO | `congressional_hearing` | 61 | 10,361 | 0 | 0 | 0 | 0 | 19.1% | 57.1% | — |
| THE PRESIDENT'S FISCAL YEAR 2025 BUDGET PROPOSAL | `congressional_hearing` | 169 | 17,600 | 16 | 1 | 7 | 0 | 13.5% | 46.0% | 30.8% |
| THE GREAT TAX ESCAPE: CLOSING CORPORATE LOOPHOLE | `congressional_hearing` | 101 | 14,633 | 8 | 1 | 3 | 0 | 5.3% | 73.7% | 37.5% |
| ADDRESSING LONG COVID: ADVANCING RESEARCH AND IM | `congressional_hearing` | 192 | 26,216 | 20 | 1 | 1 | 0 | 6.7% | 75.6% | 50.0% |
| MEDICARE AND MEDICARE ADVANTAGE: CHALLENGES AND  | `congressional_hearing` | 133 | 14,281 | 8 | 0 | 3 | 1 | 29.7% | 46.0% | 57.1% |
| INVESTING IN THE FUTURE: SAFEGUARDING MUNICIPAL  | `congressional_hearing` | 128 | 12,740 | 10 | 6 | 3 | 0 | 6.2% | 75.0% | 20.0% |
| NO RIGHTS TO SPEAK OF: THE ECONOMIC HARMS OF RES | `congressional_hearing` | 163 | 17,047 | 14 | 2 | 1 | 0 | 25.0% | 57.1% | 35.7% |
| OVERSEEING THE DEPARTMENT OF HEALTH AND HUMAN SE | `congressional_hearing` | 209 | 15,228 | 26 | 1 | 15 | 0 | 14.5% | 52.7% | 37.5% |
| THE NEXT GENERATION: EMPOWERING AMERICAN NUCLEAR | `congressional_hearing` | 147 | 14,287 | 14 | 0 | 1 | 0 | 21.6% | 48.6% | 44.4% |
| OPEN HEARING: WORLDWIDE THREATS ASSESSMENT 2024 | `congressional_hearing` | 164 | 17,392 | 4 | 1 | 1 | 0 | 13.5% | 57.7% | 50.0% |
| RISKY RESEARCH: OVERSIGHT OF U.S. TAXPAYER FUNDE | `congressional_hearing` | 198 | 18,456 | 14 | 1 | 7 | 0 | 18.8% | 67.2% | 71.4% |
| DEFENDING AMERICA FROM THE CHINESE COMMUNIST PAR | `congressional_hearing` | 455 | 35,999 | 27 | 2 | 6 | 0 | 16.5% | 65.0% | 33.3% |
| READING THE ROOM: PREPARING WORKERS FOR AI | `congressional_hearing` | 91 | 14,389 | 5 | 1 | 1 | 0 | 4.3% | 78.3% | 100.0% |
| THE BIDEN ADMINISTRATION'S REGULATORY AND POLICY | `congressional_hearing` | 500 | 36,293 | 41 | 6 | 6 | 0 | 13.9% | 63.5% | 48.7% |
| [H.A.S.C. No. 118-61] TOO CRITICAL TO FAIL: GETT | `congressional_hearing` | 85 | 11,894 | 2 | 0 | 1 | 0 | 4.0% | 68.0% | 50.0% |
| COUNTERING CHINA ON THE WORLD STAGE: EMPOWERING  | `congressional_hearing` | 372 | 22,949 | 50 | 4 | 7 | 0 | 11.4% | 70.9% | 28.9% |
| THE CONSEQUENCES OF SOFT-ON-CRIME POLICIES | `congressional_hearing` | 131 | 12,643 | 7 | 0 | 4 | 0 | 20.0% | 57.5% | 42.9% |
| EXAMINING CBO'S UPDATED 2024-2034 BUDGET AND ECO | `congressional_hearing` | 198 | 12,788 | 9 | 7 | 2 | 0 | 22.4% | 63.3% | 33.3% |
| KEEPING OUR PROMISE TO OLDER ADULTS AND PEOPLE W | `congressional_hearing` | 114 | 15,618 | 17 | 6 | 3 | 0 | 8.3% | 70.8% | 69.2% |
| AMERICAN DIPLOMACY AND GLOBAL LEADERSHIP: REVIEW | `congressional_hearing` | 256 | 26,565 | 44 | 3 | 7 | 0 | 12.3% | 64.9% | 45.2% |
| PHA OVERSIGHT: HOW SCANDALS AND MISMANAGEMENT HA | `congressional_hearing` | 155 | 13,412 | 14 | 2 | 8 | 0 | 12.8% | 66.7% | 35.7% |
| PROTECTING THE HOMELAND_EXAMINING TSA'S RELATION | `congressional_hearing` | 174 | 10,709 | 6 | 1 | 3 | 0 | 26.3% | 55.3% | 50.0% |
| ELIMINATING U.S. AID TO TERRORISTS--NEW POLICIES | `congressional_hearing` | 33 | 9,587 | 0 | 1 | 1 | 0 | 9.1% | 63.6% | — |
| HEARING ON OVERSIGHT OF TOXIC SUBSTANCES CONTROL | `congressional_hearing` | 170 | 17,784 | 4 | 1 | 2 | 0 | 12.5% | 58.3% | 50.0% |
| September 19, 1796: Farewell Address | `motivational_keynote` | 49 | 6,063 | 0 | 0 | 0 | 0 | — | — | — |
| November 19, 1863: Gettysburg Address | `motivational_keynote` | 3 | 264 | 0 | 0 | 0 | 0 | — | — | — |
| March 4, 1865: Second Inaugural Address | `motivational_keynote` | 4 | 697 | 0 | 1 | 0 | 0 | — | — | — |
| March 4, 1933: First Inaugural Address | `motivational_keynote` | 26 | 1,893 | 0 | 0 | 0 | 0 | — | — | — |
| January 6, 1941: State of the Union (Four Freedo | `motivational_keynote` | 87 | 3,279 | 0 | 0 | 0 | 0 | — | — | — |
| December 8, 1941: Address to Congress Requesting | `motivational_keynote` | 16 | 514 | 0 | 0 | 0 | 0 | — | — | — |
| March 12, 1947: Truman Doctrine | `motivational_keynote` | 57 | 2,196 | 0 | 0 | 0 | 0 | — | — | — |
| January 17, 1961: Farewell Address | `motivational_keynote` | 33 | 1,820 | 0 | 0 | 0 | 0 | — | — | — |
| January 20, 1961: Inaugural Address | `motivational_keynote` | 27 | 1,336 | 0 | 0 | 0 | 0 | — | — | — |
| September 12, 1962: Address on the Space Effort | `motivational_keynote` | 31 | 2,197 | 0 | 0 | 0 | 0 | — | — | — |
| October 22, 1962: Address on the Buildup of Arms | `motivational_keynote` | 29 | 2,397 | 0 | 0 | 0 | 0 | — | — | — |
| June 26, 1963: "Ich bin ein Berliner" Speech | `motivational_keynote` | 8 | 673 | 0 | 0 | 0 | 0 | — | — | — |
| March 15, 1965: Speech Before Congress on Voting | `motivational_keynote` | 90 | 3,691 | 0 | 0 | 0 | 0 | — | — | — |
| January 28, 1986: Address on the Space Shuttle " | `motivational_keynote` | 7 | 649 | 0 | 0 | 0 | 0 | — | — | — |
| June 12, 1987: Address from the Brandenburg Gate | `motivational_keynote` | 26 | 2,676 | 0 | 0 | 0 | 0 | — | — | — |
| March 4, 1861: First Inaugural Address | `motivational_keynote` | 40 | 3,621 | 0 | 1 | 0 | 0 | — | — | — |
| April 2, 1917: Address to Congress Requesting a  | `motivational_keynote` | 31 | 3,666 | 0 | 0 | 0 | 0 | — | — | — |
| January 8, 1918: Wilson's "Fourteen Points" | `motivational_keynote` | 24 | 2,484 | 0 | 0 | 0 | 0 | — | — | — |
| March 12, 1933: Fireside Chat 1: On the Banking  | `motivational_keynote` | 21 | 1,793 | 0 | 0 | 0 | 0 | — | — | — |
| December 29, 1940: Fireside Chat 16: On the "Ars | `motivational_keynote` | 80 | 4,039 | 0 | 0 | 0 | 0 | — | — | — |
| September 23, 1952: "Checkers" Speech | `motivational_keynote` | 85 | 4,635 | 0 | 1 | 1 | 0 | — | — | — |
| June 10, 1963: American University Commencement | `motivational_keynote` | 43 | 3,387 | 0 | 0 | 0 | 0 | — | — | — |
| June 11, 1963: Address on Civil Rights | `motivational_keynote` | 35 | 1,973 | 0 | 0 | 0 | 0 | — | — | — |
| May 22, 1964: Remarks at the University of Michi | `motivational_keynote` | 42 | 1,807 | 0 | 0 | 0 | 0 | — | — | — |
| August 8, 1974: Address to the Nation Announcing | `motivational_keynote` | 35 | 1,790 | 0 | 0 | 0 | 0 | — | — | — |
| July 15, 1979: "Crisis of Confidence" Speech | `motivational_keynote` | 74 | 3,593 | 0 | 0 | 0 | 0 | — | — | — |
| March 8, 1983: "Evil Empire" Speech | `motivational_keynote` | 55 | 3,844 | 0 | 0 | 1 | 0 | — | — | — |
| June 6, 1984: 40th Anniversary of D-Day | `motivational_keynote` | 27 | 1,838 | 0 | 0 | 1 | 0 | — | — | — |
| September 20, 2001: Address on the U.S. Response | `motivational_keynote` | 56 | 2,955 | 0 | 0 | 0 | 0 | — | — | — |
| March 7, 2015: Remarks at the 50th Anniversary o | `motivational_keynote` | 59 | 3,648 | 0 | 0 | 0 | 0 | — | — | — |
| Trump v. Anderson (Oral Argument - February 08,  | `courtroom_cross_exam` | 689 | 23,285 | 186 | 15 | 6 | 1 | 22.4% | 49.5% | 26.3% |
| Students for Fair Admissions v. President and Fe | `courtroom_cross_exam` | 420 | 19,201 | 113 | 10 | 2 | 0 | 30.1% | 46.6% | 31.0% |
| Gonzalez v. Google LLC (Oral Argument - February | `courtroom_cross_exam` | 543 | 27,332 | 144 | 21 | 7 | 3 | 13.1% | 60.7% | 34.7% |
| Moody v. NetChoice, LLC (Oral Argument - Februar | `courtroom_cross_exam` | 499 | 25,766 | 132 | 14 | 11 | 2 | 30.0% | 44.0% | 37.9% |
| Loper Bright Enterprises v. Raimondo (Oral Argum | `courtroom_cross_exam` | 210 | 14,681 | 48 | 4 | 1 | 0 | 17.1% | 60.0% | 25.0% |
| 303 Creative LLC v. Elenis (Oral Argument - Dece | `courtroom_cross_exam` | 634 | 25,068 | 182 | 34 | 3 | 4 | 14.8% | 53.3% | 25.8% |
| United States v. Skrmetti (Oral Argument - Decem | `courtroom_cross_exam` | 455 | 25,043 | 94 | 7 | 4 | 0 | 29.9% | 55.8% | 36.2% |
| Bondi v. VanDerStok (Oral Argument - October 08, | `courtroom_cross_exam` | 318 | 14,384 | 90 | 5 | 0 | 1 | 34.5% | 53.4% | 30.0% |
| City and County of San Francisco v. Environmenta | `courtroom_cross_exam` | 469 | 15,814 | 144 | 2 | 6 | 0 | 30.2% | 38.1% | 30.6% |
| NVIDIA Corporation v. E. Ohman J:or Fonder AB (O | `courtroom_cross_exam` | 418 | 15,615 | 109 | 4 | 1 | 0 | 25.5% | 55.3% | 29.4% |
| Facebook v. Amalgamated Bank (Oral Argument - No | `courtroom_cross_exam` | 372 | 18,250 | 83 | 11 | 5 | 2 | 19.0% | 56.9% | 43.4% |
| Glossip v. Oklahoma (Oral Argument - October 09, | `courtroom_cross_exam` | 469 | 17,488 | 117 | 3 | 3 | 0 | 35.5% | 35.5% | 33.3% |
| Consumer Financial Protection Bureau v. Communit | `courtroom_cross_exam` | 408 | 17,064 | 142 | 11 | 1 | 0 | 20.8% | 50.9% | 23.2% |
| Securities and Exchange Commission v. Jarkesy (O | `courtroom_cross_exam` | 648 | 24,961 | 140 | 8 | 3 | 1 | 28.9% | 53.9% | 29.3% |
| United States v. Rahimi (Oral Argument - Novembe | `courtroom_cross_exam` | 301 | 16,942 | 50 | 11 | 4 | 0 | 30.7% | 42.7% | 56.0% |
| NetChoice, LLC v. Paxton (Oral Argument - Februa | `courtroom_cross_exam` | 259 | 15,176 | 57 | 8 | 2 | 1 | 20.0% | 57.5% | 39.3% |
| Lindke v. Freed (Oral Argument - October 31, 202 | `courtroom_cross_exam` | 287 | 14,295 | 89 | 2 | 1 | 0 | 30.0% | 42.5% | 24.7% |
| Alexander v. South Carolina State Conference of  | `courtroom_cross_exam` | 438 | 19,360 | 88 | 11 | 6 | 1 | 14.4% | 57.8% | 43.2% |
| Moore v. United States (Oral Argument - December | `courtroom_cross_exam` | 503 | 22,968 | 128 | 7 | 4 | 1 | 30.0% | 45.0% | 30.5% |
| Sackett v. Environmental Protection Agency (Oral | `courtroom_cross_exam` | 493 | 19,654 | 114 | 6 | 4 | 2 | 38.8% | 41.8% | 35.1% |
| Andy Warhol Foundation for the Visual Arts, Inc. | `courtroom_cross_exam` | 391 | 20,583 | 99 | 10 | 1 | 2 | 28.4% | 40.3% | 40.4% |
| Moore v. Harper (Oral Argument - December 07, 20 | `courtroom_cross_exam` | 780 | 30,587 | 235 | 9 | 10 | 3 | 19.4% | 44.9% | 26.8% |
| National Pork Producers Council v. Ross (Oral Ar | `courtroom_cross_exam` | 579 | 23,055 | 205 | 13 | 0 | 2 | 19.0% | 56.0% | 26.8% |
| Dobbs v. Jackson Women's Health Organization (Or | `courtroom_cross_exam` | 320 | 19,074 | 76 | 6 | 2 | 2 | 23.5% | 44.1% | 42.1% |
| New York State Rifle & Pistol Association Inc. v | `courtroom_cross_exam` | 370 | 20,465 | 114 | 5 | 3 | 0 | 32.8% | 36.2% | 28.1% |

## Featured Verbatim Multi-Turn Adversarial Exchanges — U.S. Supreme Court (Oyez)

### S1. Trump v. Anderson (Oral Argument - February 08, 2024) (`binary_record_lock` → `premise_separation_or_pushback` | frame: `frame_resisted`, overlap: `55.6%` | interruption recovery)
- **Neil Gorsuch @ `5943.11s`:** "But, before -- befo re we get to that, though, just the distinction between "office" and "officer," do you --do you agree that the Constitution does make that distinction, particularly with respect to the Speaker and President Pro Tem?"
- **Jason C. Murray @ `5954.43s`:** "The Constitution makes that distinction, but the -- at least in Section 3, an officer of the United States is a person who swears an oath and holds an office. Now the President Pro Tem and the Speaker of the House, they don't swear a constitutional oath in that capacity. They swear a constitutional oath if they are a s"
- **Neil Gorsuch @ `5979.49s`:** "You agree they are officers who don't hold an office?"

### S2. Gonzalez v. Google LLC (Oral Argument - February 21, 2023) (`hypothetical_stress_test` → `direct_closed_answer` | frame: `frame_resisted`, overlap: `7.1%`)
- **Elena Kagan @ `7560.76s`:** "Just suppose that this were a pro-ISIS algorithm. In other words, it was an algorithm that was designed to give people ISIS videos, even if they hadn't requested them or hadn't shown any interest in them. Still the same answer, that -- that -- that -- that a claim built on that would get 230 protection?"
- **Lisa S. Blatt @ `7584.08s`:** "Yes, except for the way Justice Sotomayor raised it, which is material support. So, if there's any -- I mean, there's a criminal exception. So, if you have material supporting collusion with ISIS, that's excepted from the statute. But, if I can just take the notion of algorithms, either they're raising --"
- **Elena Kagan @ `7598.23s`:** "But -- but -- but what I take you to be saying is that in general -- and this goes back to Justice Thomas's very first question --"

### S3. Moody v. NetChoice, LLC (Oral Argument - February 26, 2024) (`binary_record_lock` → `direct_closed_answer` | frame: `unclassified`, overlap: `—` | interruption recovery)
- **Brett M. Kavanaugh @ `2344.68s`:** "Well, in the Turner case, the intervention was, the Court emphasized, unrelated to the suppression of speech, the antitrust-type intervention there. So I'm not sure when it's related to ensuring relative voices are balanced out or there's fairness in the speech or balance in the speech, that that is covered by Turner. "
- **Henry C. Whitaker @ `2369.68s`:** "No, I don't agree with that, Your Honor. Our -- our our interest and our law --"
- **Brett M. Kavanaugh @ `2372.89s`:** "What did Turner mean by "unrelated to" the suppression of speech?"

### S4. Securities and Exchange Commission v. Jarkesy (Oral Argument - November 29, 2023) (`hypothetical_stress_test` → `premise_separation_or_pushback` | frame: `frame_resisted`, overlap: `25.0%` | interruption recovery)
- **Samuel A. Alito, Jr. @ `985.56s`:** "Well, what if the statute did require that? Would your argument be different?"
- **Brian H. Fletcher @ `989.03s`:** "So I don't -- parts of my argument, I think I wouldn't be able to rely on those distinctions. I think my fundamental argument would not change because we view the critical distinction as -- and the one relevant to separation of powers as being that enforcement by the executive."
- **Samuel A. Alito, Jr. @ `1000.91s`:** "Well, as to the elements of -- of reliance, it doesn't make sense to say that the Seventh Amendment provides stronger protection when it is easier for the -- the -- the prosecuting party to prove a claim than otherwise?"

### S5. Dobbs v. Jackson Women's Health Organization (Oral Argument - December 01, 2021) (`hypothetical_stress_test` → `premise_separation_or_pushback` | frame: `frame_partial_negotiation`, overlap: `21.4%` | interruption recovery)
- **Neil Gorsuch @ `3631.68s`:** "No, no, no, I'm asking -- I know -- I know -- we're fighting the hypothetical here, counsel, all right? Accept the hypothetical. Hypothetically, the Court were to extend the undue burden standard to regulations prior to viability, would that be workable or would that not be workable in your view?"
- **Julie Rikelman @ `3647.69s`:** "Without viability, it would not be workable, Your Honor, because it would ultimately, again, always come down to a claim that states can bar a certain category of people from exercising this right simply because of the number of people in the category, and that's not a workable standard and it's not a constitutional st"
- **Neil Gorsuch @ `3664.15s`:** "I appreciate that clarification. Thank you."

### S6. 303 Creative LLC v. Elenis (Oral Argument - December 05, 2022) (`hypothetical_stress_test` → `premise_separation_or_pushback` | frame: `frame_partial_negotiation`, overlap: `20.0%`)
- **Samuel A. Alito, Jr. @ `684.14s`:** "Suppose -- suppose we agreed that the website designer could not refuse to provide that service to a same-sex couple if the website is of the kind that Justice Kagan described. What does that say about the particular case that is before us on stipulated facts?"
- **Kristen Kellie Waggoner @ `711.22s`:** "Well, it would say that the Court isn't considering those facts because that's not this case that's presented to them, but, at the same time, even that website --"
- **Samuel A. Alito, Jr. @ `719.56s`:** "Well, so what are the differences between -- what differences do you see between her hypothetical and the actual case that is before us?"

## Featured Verbatim Multi-Turn Adversarial Exchanges — U.S. Congressional Hearings (GovInfo)

### C1. PHA OVERSIGHT: HOW SCANDALS AND MISMANAGEMENT HARM RESIDENTS AND TAXPAYERS (`binary_record_lock` → `direct_closed_answer` | frame: `frame_resisted`, overlap: `0.0%`)
- **Ms. Tlaib:** "Yes, $60 to 90 billion. Those are the amounts. Did you know that Mr. Doherty?"
- **Mr. Doherty:** "Yes. I would imagine that it is severely underfunded, which was also what made it more frustrating for me----"
- **Ms. Tlaib:** "Yes. Mr. Doherty [continuing]. because we had limited resources."

### C2. RISKY RESEARCH: OVERSIGHT OF U.S. TAXPAYER FUNDED HIGH RISK VIRUS RESEARCH (`binary_record_lock` → `direct_closed_answer` | frame: `frame_resisted`, overlap: `0.0%` | interruption recovery)
- **Senator Johnson:** "But when did you find out about the biodistribution of the lipid nanoparticle or when did people in the FBI-FDA, when should they known about the fact that they were bio distributing all over the body?"
- **Dr. Redfield:** "Yes, I do not know the answer to that. I was telling you the summer of 2021 is when I probably became more aware that this----"

### C3. OVERSEEING THE DEPARTMENT OF HEALTH AND HUMAN SERVICES' COMPLIANCE WITH CONGRESS (`binary_record_lock` → `balanced_explanation` | frame: `frame_resisted`, overlap: `0.0%` | interruption recovery)
- **Mrs. Lesko:** "How come you don't know anything? Aren't you in charge of this? I mean, when the Chairman asked you questions you don't know. You just say you will take it back. You don't have a whole staff behind you that can give you the answers?"
- **Dr. Egorin:** "Congresswoman, I am here in my role as the Assistant Secretary for Legislation to talk about the responsiveness, overall, of our----"
- **Mrs. Lesko:** "Right, so you would think you would be prepared. I would think you would be prepared. Obviously not. When did the Department first conduct custodial interviews?"

### C4. OVERSEEING THE DEPARTMENT OF HEALTH AND HUMAN SERVICES' COMPLIANCE WITH CONGRESS (`hypothetical_stress_test` → `balanced_explanation` | frame: `frame_resisted`, overlap: `0.0%`)
- **Dr. Wenstrup:** "OK. And how many have gone through review? I would imagine that would have to be something that you will get back to us on."
- **Dr. Egorin:** "Congressman, I am here to speak about our responsiveness across the Department, consistent with my role, and----"
- **Dr. Wenstrup:** "I am here to ask you about process and where you are in the process. If you can't answer it, that is fine. If you have to take it for the record, then please do so."

### C5. COUNTERING CHINA ON THE WORLD STAGE: EMPOWERING AMERICAN BUSINESSES AND DENYING CHINESE MILITARY OUR TECHNOLOGY (`hypothetical_stress_test` → `balanced_explanation` | frame: `frame_resisted`, overlap: `9.5%`)
- **Mr. Costa:** "And we have a supplemental--we have an alternative to the supplemental that we are trying to get heard on the House floor that would provide 4.9 billion dollars to provide deterrence and operations in the Pacific. I do not know if you've seen it. But if you're supporting the Senate bipartisan package, I would assume it"
- **Mr. Fernandez:** "Congressman, we requested 4 billion dollars in discretionary funding for----"
- **Mr. Costa:** "Right. Well, my---- Mr. Fernandez [continuing]. Indo-Pacific---- Mr. Costa [continuing]. Time is limited. But basically, you want additional support, right?"

### C6. THE CONSEQUENCES OF SOFT-ON-CRIME POLICIES (`binary_record_lock` → `direct_closed_answer` | frame: `frame_adopted`, overlap: `50.0%`)
- **Chair Jordan:** "Three whole days. Did you lose one of your businesses, one of your restaurants?"
- **Mr. Ingram:** "We did not lose our business by the grace of God. Our businesses were all affected. We had gunshot holes in our restaurants."
- **Chair Jordan:** "A lot of your friends and families, or people in your community did lose businesses, didn't they?"

## Featured Verbatim Multi-Turn Adversarial Exchanges — Presidential & VP Debates (CPD)

### D1. 2020 Second Presidential Debate (Trump-Biden) (`hypothetical_stress_test` → `direct_closed_answer` | frame: `frame_partial_negotiation`, overlap: `15.4%`)
- **Welker:** "President Trump, I’d like to follow up with you and your comments. You talked about taking a therapeutic. I assume you’re referencing Regeneron. You also said a vaccine will be coming within weeks. Is that a guarantee?"
- **Trump:** "No, it’s not a guarantee but it will be by the end of the year, but I think it has a good chance. There are two companies, I think, within a matter of weeks, and it will be distributed very quickly."
- **Welker:** "Can you tell us which companies?"

### D2. 2012 Second Presidential Debate (Obama-Romney) (`binary_record_lock` → `balanced_explanation` | frame: `frame_resisted`, overlap: `0.0%` | interruption recovery)
- **Romney:** "No, no. How much did you cut licenses and permits on federal land and federal waters?"
- **Obama:** "Governor Romney, here’s what we did. There were a whole bunch of oil companies. (CROSSTALK)"
- **Romney:** "No, no, I had a question and the question was how much did you cut them by?"

### D3. 2016 First Presidential Debate (Clinton-Trump) (`binary_record_lock` → `balanced_explanation` | frame: `frame_resisted`, overlap: `0.0%`)
- **Holt:** "Mr. Trump, this year Secretary Clinton became the first woman nominated for president by a major party. Earlier this month, you said she doesn’t have, quote, “a presidential look.” She’s standing here right now. What did you mean by that?"
- **Trump:** "She doesn’t have the look. She doesn’t have the stamina. I said she doesn’t have the stamina. And I don’t believe she does have the stamina. To be president of this country, you need tremendous stamina."
- **Holt:** "The quote was, “I just don’t think she has the presidential look.”"

### D4. 2020 First Presidential Debate (Trump-Biden) (`binary_record_lock` → `balanced_explanation` | frame: `frame_resisted`, overlap: `5.3%`)
- **Wallace:** "This month, your Administration, uh, directed federal agencies to end racial sensitivity training that addresses white privilege or critical race theory. Why did you decide to do that, to end racial sensitivity training? And do you believe that there is systemic racism in this country, sir?"
- **Trump:** "I ended it because it’s racist. I ended it because a lot of people were complaining that they were asked to do things that were absolutely insane. That it was a radical revolution that was taking place in our military, in our schools, all over the place. And you know it, and so does everybody else. And he would know it"
- **Wallace:** "What is radical about racial sensitivity training?"

### D5. 2020 First Presidential Debate (Trump-Biden) (`binary_record_lock` → `balanced_explanation` | frame: `unclassified`, overlap: `—`)
- **Trump:** "You either do, Chris, a solicited ballot, where you’re sending it in, they’re sending it back and you’re sending. They have mailmen with lots of it. Did you see what’s going on? Take a look at West Virginia, mailman selling the ballots. They’re being sold. They’re being dumped in rivers. This is a horrible thing for ou"
- **Biden:** "There is no–there is no evidence of that. . ."
- **Trump:** "This is not going to end well."

### D6. 2016 Second Presidential Debate (Clinton-Trump Town Hall) (`binary_record_lock` → `balanced_explanation` | frame: `unclassified`, overlap: `—`)
- **Raddatz:** "And why did it morph into that? No, did you—no, answer the question. Do you still believe…"
- **Trump:** "Why don’t you interrupt her? You interrupt me all the time."
