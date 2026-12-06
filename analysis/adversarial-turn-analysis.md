# Primary-Source Adversarial Turn & Frame-Control Analysis

> **Epistemic Status: `provisional`.** Grounded in real speaker-diarized primary-source transcripts from Supreme Court oral arguments (Oyez), U.S. Senate hearings (GovInfo), and landmark historical speeches (Miller Center), cross-linked to the 27 moves in [transcript-backed-concrete-speaking-approaches.md](transcript-backed-concrete-speaking-approaches.md).

## Primary-Source Quantitative Summary

- **Primary Transcripts Analyzed:** `55` (`13,752` speaker turns, `766,833` words)
- **Interruption / Cutoff Markers (`--`):** `3,111`
- **Rapid-Fire Back-and-Forth Bursts (`<=25w` turns):** `4,237`
- **Hypothetical Stress-Tests:** `257`
- **Binary / Record-Lock Questions:** `135`
- **Immediate Responder Classification:** `69` direct closed answers | `29` premise separations / pushbacks | `63` long pivots (`>110w`)
- **Frame-Adoption & Resistance (`2,334` cross-speaker Q→R pairs):** `553` adopted (`23.7%`) | `1,173` resisted (`50.3%`) | `608` partial negotiation | mean lexical overlap `16.5%`
- **Interruption-Recovery (`3,095` cross-speaker cutoff events):** `992` substantive completed recoveries (`32.0%`) | `8` explicit floor reclaims

## Arena-Level Discourse Summary

| Arena | Transcripts | Turns | Q→R Pairs | Frame Adoption % | Frame Resistance % | Mean Overlap | Interruption Events | Recovery % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `courtroom_cross_exam` | 25 | 11,273 | 1,849 | 25.3% | 48.8% | 17.3% | 2,978 | 31.6% |
| `congressional_hearing` | 15 | 1,986 | 485 | 17.7% | 55.7% | 13.4% | 117 | 44.4% |
| `motivational_keynote` | 15 | 493 | 0 | — | — | — | 0 | — |

## Per-Transcript Adversarial Profile

| Transcript | Arena | Turns | Words | Cutoffs | Hypotheticals | Binary Locks | Premise Sep. | Frame Adoption % | Frame Resistance % | Interruption Recovery % |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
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

## Featured Verbatim Multi-Turn Adversarial Exchanges — U.S. Senate Hearings (GovInfo)

### C1. OVERSEEING THE DEPARTMENT OF HEALTH AND HUMAN SERVICES' COMPLIANCE WITH CONGRESS (`binary_record_lock` → `balanced_explanation` | frame: `frame_resisted`, overlap: `0.0%` | interruption recovery)
- **Mrs. Lesko:** "How come you don't know anything? Aren't you in charge of this? I mean, when the Chairman asked you questions you don't know. You just say you will take it back. You don't have a whole staff behind you that can give you the answers?"
- **Dr. Egorin:** "Congresswoman, I am here in my role as the Assistant Secretary for Legislation to talk about the responsiveness, overall, of our----"
- **Mrs. Lesko:** "Right, so you would think you would be prepared. I would think you would be prepared. Obviously not. When did the Department first conduct custodial interviews?"

### C2. OVERSEEING THE DEPARTMENT OF HEALTH AND HUMAN SERVICES' COMPLIANCE WITH CONGRESS (`hypothetical_stress_test` → `balanced_explanation` | frame: `frame_resisted`, overlap: `0.0%`)
- **Dr. Wenstrup:** "OK. And how many have gone through review? I would imagine that would have to be something that you will get back to us on."
- **Dr. Egorin:** "Congressman, I am here to speak about our responsiveness across the Department, consistent with my role, and----"
- **Dr. Wenstrup:** "I am here to ask you about process and where you are in the process. If you can't answer it, that is fine. If you have to take it for the record, then please do so."

### C3. THE GREAT TAX ESCAPE: CLOSING CORPORATE LOOPHOLES THAT REWARD OFFSHORING JOBS AND PROFITS (`binary_record_lock` → `balanced_explanation` | frame: `frame_resisted`, overlap: `5.6%`)
- **Senator Braun:** "It's 25 percent where we're currently at. What do you think of it? And that's occurred through COVID, through the present administration. When you look at spending at its current levels, it's closer to 25 percent of GDP. I didn't cite that earlier, but that's probably out there. You could never raise revenues to reach "
- **Dr. Clausing:** "I have a proposal that suggests we should aim to reduce primary deficits by about half to half the size that they are now. I do think we have a huge gap between spending and taxation, and that's a problem, and it's one that Congress should----"
- **Senator Braun:** "And you'd have to do that on the back of spending, just from the logic that we've been throwing around here."

### C4. THE CYBER SAFETY REVIEW BOARD: EXPECTATIONS, OUTCOMES, AND ENDURING QUESTIONS (`hypothetical_stress_test` → `balanced_explanation` | frame: `frame_resisted`, overlap: `0.0%`)
- **Senator Hawley:** "Do you want AI encouraging a teenager--what if this had been a teenager who the AI chatbot was encouraging to kill himself? Let me ask you this. Let me make it more practical. Shouldn't a parent who has a kid that has an encounter with a chatbot like this, shouldn't that parent be able to sue the AI company and hold th"
- **Mr. Miller:** "I mean, under the current law that is probably not allowable."
- **Senator Hawley:** "Exactly. Why should that be the case? Why should the biggest, most powerful technology companies in the history of the world, why should they be insulated from accountability when their technology is encouraging people to ruin their relationships, break up the"

### C5. REFORMING FEDERAL RECORDS MANAGEMENT TO IMPROVE TRANSPARENCY AND ACCOUNTABILITY (`binary_record_lock` → `direct_closed_answer` | frame: `frame_adopted`, overlap: `37.5%`)
- **Senator Johnson:** "Do you agree with my basic assessment here that the reason the administrations are getting away with this is they just learned over the decades as Congress has allowed its oversight ability to completely atrophy, that there's no penalty? There's none."
- **Mr. Ruskin:** "Yes. I totally agree with your basic assessment that, in general, over the last, say, 55 years or so, Congress's oversight of the Federal Government has declined, and that is really tragic. In addition, the citizens' ability to do oversight of the Federal Government through the FOIA has been dramatically circumscribed "

### C6. ADMINISTRATION OF UPCOMING ELECTIONS (`binary_record_lock` → `balanced_explanation` | frame: `frame_resisted`, overlap: `0.0%` | interruption recovery)
- **Senator Ossoff:** "Secretary Allen, does it strike you as proper for the President of the United States to call a State Secretary of State and ask them to find precisely the number of votes they need to win, yes or no?"
- **Mr. Allen:** "I can tell you that as Secretary in Alabama, I am going to follow the law that Alabama Legislatures laid out for me to follow when administering the elections."
