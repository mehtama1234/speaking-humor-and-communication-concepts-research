# Company & Executive Communication Atlas (Campaign 10)

> **Epistemic Status:** `provisional` (`0/18` canonical communication jobs promoted). Observable lexical and structural text metrics only — zero fake confidence, charisma, persuasion, authority, or warmth scores.
> **Canonical Move Anchor:** All mapped moves (1–27) trace directly to `analysis/transcript-backed-concrete-speaking-approaches.md` and the 5 Master Engines in `analysis/master-speaking-architecture.json`.

## Corpus & Verification Summary

- **Companies Analyzed:** 12 major public companies
- **Primary SEC EDGAR Filings:** 24 documents (`10-K` and `DEF 14A` per company) from `raw-material/portals/company-comms/portal-manifest.json`
- **Total Cleaned Narrative Words:** 111,832
- **Recurring Themes / Subthemes:** 7 major themes, 21 subthemes
- **Disk-Verified Verbatim Excerpts:** 36/36 (`disk_verified_ratio = 1.0`)

## Cross-Company Trends & Key Takeaways

- Plain-language compression varies by more than 8 words per sentence across major firms: Berkshire Hathaway Inc. (BRK-B) averages 22.12 words/sentence versus Meta Platforms, Inc. (META) at 30.44 words/sentence.
- Hedging density splits direct operators from cautious legal framers: Microsoft Corporation (MSFT) uses 6.7 hedges/1k words versus Meta Platforms, Inc. (META) at 15.83 hedges/1k words.
- Explicit risk-boundary language peaks where physical or regulatory stakes are highest: The Boeing Company (BA) leads at 11.7 risk terms/1k words, while 12/12 companies actively address safety, privacy, or institutional trust.
- Concrete numeric proof anchoring is led by Amazon.com, Inc. (AMZN) at 6.02 quantified anchors/1k words, while Tesla, Inc. (TSLA) leads contrast and scoreboard framing at 2.78 contrast markers/1k words.
- AI and cloud platform framing now spans 9/12 companies (297 total mentions), making spin-defense checks on concrete cash payback essential for investors and executive listeners.

### 5-Engine Cross-Company Averages (0–100 Observable Scale)

| Master Engine | Cross-Company Average |
|---|---|
| `attention_predictive_control` | 43.0 |
| `frame_reality_control` | 38.8 |
| `adversarial_interrogation` | 52.3 |
| `emotional_transport_elevation` | 58.4 |
| `humor_status_recovery` | 56.2 |

### Company Observable Fingerprint Benchmarks

| Ticker | Company | Sector | Compression | Risk Framing | Contrast | Proof Anchors | Elevation | Hedging (Lower=Clearer) | Avg Words/Sent |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| `AAPL` | Apple Inc. | Consumer Technology & Hardware | 44.3 | 94.4 | 24.2 | 23.0 | 52.3 | 46.9 | 27.39 |
| `MSFT` | Microsoft Corporation | Enterprise Software & Cloud | 69.8 | 77.1 | 42.1 | 21.5 | 69.0 | 15.0 | 24.74 |
| `NVDA` | NVIDIA Corporation | Semiconductors & AI Infrastructure | 47.9 | 16.1 | 51.2 | 47.3 | 51.8 | 51.1 | 27.02 |
| `GOOGL` | Alphabet Inc. | Search, Ads & Cloud | 28.3 | 57.4 | 24.2 | 18.3 | 65.9 | 41.1 | 29.06 |
| `AMZN` | Amazon.com, Inc. | E-Commerce & Cloud | 24.2 | 56.3 | 18.8 | 95.0 | 53.9 | 56.3 | 29.48 |
| `META` | Meta Platforms, Inc. | Social Platforms & Digital Ads | 15.0 | 36.3 | 42.1 | 24.7 | 95.0 | 95.0 | 30.44 |
| `TSLA` | Tesla, Inc. | Automotive & Clean Energy | 43.4 | 35.5 | 95.0 | 26.9 | 55.0 | 35.8 | 27.49 |
| `JPM` | JPMorgan Chase & Co. | Banking & Financial Services | 61.2 | 55.4 | 15.0 | 43.7 | 53.9 | 54.9 | 25.64 |
| `BRK-B` | Berkshire Hathaway Inc. | Diversified Conglomerate & Insurance | 95.0 | 65.0 | 37.1 | 43.7 | 15.0 | 24.8 | 22.12 |
| `BA` | The Boeing Company | Aerospace & Defense | 39.2 | 95.0 | 27.1 | 32.0 | 55.9 | 56.0 | 27.92 |
| `CRM` | Salesforce, Inc. | Enterprise SaaS & CRM | 54.3 | 24.1 | 51.2 | 68.2 | 94.5 | 23.6 | 26.35 |
| `AMD` | Advanced Micro Devices, Inc. | Semiconductors & Computing | 50.8 | 15.0 | 37.1 | 15.0 | 38.4 | 25.6 | 26.72 |

## Cross-Company Themes & Subthemes

### AI & Cloud Platform Shift (`ai_compute_platform_shift`)

- **Mapped Engine:** `frame_reality_control` | **Moves:** [2, 5, 11]
- **Prevalence:** 9/12 companies (AAPL, MSFT, NVDA, GOOGL, AMZN, META, TSLA, CRM, AMD) | 297 mentions
- **Sector Trend:** Heaviest in Semiconductors & AI Infrastructure, Semiconductors & Computing; led by NVDA (93 mentions), AMD (59 mentions), AMZN (40 mentions).
- **Deep Why:** Investors and customers price companies on what the next five years look like, not just last quarter's receipts. Framing products around an industry-wide AI and cloud shift resets the listener's mental scoreboard from short-term cost to long-term platform territory.
- **Spin Defense Lens:** Watch for broad AI ambition paired with zero concrete revenue, customer adoption counts, or capital-cost payback timelines. Ask: which specific product line earned measurable cash from this shift?
- **Subthemes:**
  - **Generative & Agentic AI Rollout** (9/12 companies: AAPL, MSFT, NVDA, GOOGL, AMZN, META, TSLA, CRM, AMD): Executives position software and devices as active assistants that automate multi-step tasks rather than passive tools.
  - **Cloud & Data-Center Infrastructure Buildout** (9/12 companies: AAPL, MSFT, NVDA, GOOGL, AMZN, META, TSLA, CRM, AMD): Leaders justify heavy physical spending on servers, power, and facilities by tying it directly to enterprise cloud demand.
  - **Custom Silicon & Accelerated Computing** (7/12 companies: AAPL, MSFT, NVDA, GOOGL, AMZN, TSLA, AMD): Hardware and platform leaders highlight proprietary chip design to prove performance advantages that rivals cannot copy quickly.

### Regulatory, Supply-Chain & Geopolitical Risk Boundaries (`risk_regulatory_geopolitics`)

- **Mapped Engine:** `adversarial_interrogation` | **Moves:** [8, 12, 19]
- **Prevalence:** 12/12 companies (AAPL, MSFT, NVDA, GOOGL, AMZN, META, TSLA, JPM, BRK-B, BA, CRM, AMD) | 187 mentions
- **Sector Trend:** Heaviest in Consumer Technology & Hardware, Aerospace & Defense; led by AAPL (37 mentions), BA (31 mentions), AMZN (21 mentions).
- **Deep Why:** Human trust collapses faster from a surprise loss than from a warned-about risk. Naming external boundaries upfront lowers legal exposure and separates management execution from macro shocks.
- **Spin Defense Lens:** Long lists of generic external threats can blur the line between bad luck and avoidable operating mistakes. Check whether the company states what it controls versus what it blames on outside forces.
- **Subthemes:**
  - **Trade Restrictions, Tariffs & Supply-Chain Exposure** (10/12 companies: AAPL, MSFT, NVDA, GOOGL, AMZN, TSLA, BRK-B, BA, CRM, AMD): Companies map single-country manufacturing, tariff hikes, and export limits to prepare investors for sudden cost or delivery swings.
  - **Antitrust, Litigation & Regulatory Oversight** (12/12 companies: AAPL, MSFT, NVDA, GOOGL, AMZN, META, TSLA, JPM, BRK-B, BA, CRM, AMD): Large firms address government investigations and court challenges in narrow, factual terms to avoid admitting liability on the record.
  - **Macroeconomic, Inflation & Currency Volatility** (4/12 companies: AAPL, GOOGL, AMZN, BA): Management frames rate moves, inflation, and currency swings as external weather so core business performance stays legible.

### Board Oversight, Pay Alignment & Shareholder Accountability (`governance_shareholder_accountability`)

- **Mapped Engine:** `adversarial_interrogation` | **Moves:** [7, 13, 21]
- **Prevalence:** 12/12 companies (AAPL, MSFT, NVDA, GOOGL, AMZN, META, TSLA, JPM, BRK-B, BA, CRM, AMD) | 411 mentions
- **Sector Trend:** Heaviest in Social Platforms & Digital Ads, Diversified Conglomerate & Insurance; led by META (96 mentions), BRK-B (56 mentions), CRM (44 mentions).
- **Deep Why:** Proxy voters act like skeptical judges who assume insiders will overpay themselves unless checked. Showing independent oversight and clear pay rules pre-answers that suspicion before votes are cast.
- **Spin Defense Lens:** Saying pay is 'aligned with performance' means little if bonus targets reset downward after a bad year. Look for exact metric formulas, clawback triggers, and whether targets moved.
- **Subthemes:**
  - **Pay-for-Performance & Executive Compensation Defense** (9/12 companies: AAPL, MSFT, NVDA, GOOGL, AMZN, META, BA, CRM, AMD): Compensation committees justify CEO and executive awards by tying payouts to multi-year stock or operating benchmarks.
  - **Board Independence, Oversight & Refreshment** (12/12 companies: AAPL, MSFT, NVDA, GOOGL, AMZN, META, TSLA, JPM, BRK-B, BA, CRM, AMD): Boards emphasize outside director experience, committee structure, and periodic seat turnover to prove management is genuinely supervised.
  - **Shareholder Engagement & Proxy Voting Framing** (12/12 companies: AAPL, MSFT, NVDA, GOOGL, AMZN, META, TSLA, JPM, BRK-B, BA, CRM, AMD): Companies highlight outreach calls with institutional owners to show they listened before asking for favorable proxy votes.

### Safety, Privacy, Cybersecurity & Institutional Trust (`safety_trust_security`)

- **Mapped Engine:** `emotional_transport_elevation` | **Moves:** [14, 17, 23]
- **Prevalence:** 12/12 companies (AAPL, MSFT, NVDA, GOOGL, AMZN, META, TSLA, JPM, BRK-B, BA, CRM, AMD) | 397 mentions
- **Sector Trend:** Heaviest in Aerospace & Defense, Enterprise Software & Cloud; led by BA (93 mentions), MSFT (74 mentions), AAPL (51 mentions).
- **Deep Why:** Safety and security failures trigger an immediate threat response in customers, regulators, and employees. Putting protection and reliability ahead of growth calms the room and restores permission to operate.
- **Spin Defense Lens:** Warm pledges about 'putting safety first' are cheap without named audits, incident counts, or stopped-production authority. Check for concrete operational checks rather than broad values slogans.
- **Subthemes:**
  - **Product Quality, Operational Safety & Reliability** (12/12 companies: AAPL, MSFT, NVDA, GOOGL, AMZN, META, TSLA, JPM, BRK-B, BA, CRM, AMD): Executives address physical safety, defect prevention, and system reliability directly when operational failures threaten public confidence.
  - **Cybersecurity, Data Privacy & Threat Defense** (11/12 companies: AAPL, MSFT, NVDA, GOOGL, AMZN, META, JPM, BRK-B, BA, CRM, AMD): Firms detail digital defense controls and privacy safeguards to reassure enterprise buyers and regulators about data handling.
  - **Trust Rebuilding, Compliance & Responsible Use** (12/12 companies: AAPL, MSFT, NVDA, GOOGL, AMZN, META, TSLA, JPM, BRK-B, BA, CRM, AMD): Leadership links everyday rule-following to long-term brand trust, especially after public controversy or rapid technology shifts.

### Customer Lock-In, Ecosystem Depth & Platform Moat (`customer_ecosystem_moat`)

- **Mapped Engine:** `frame_reality_control` | **Moves:** [3, 9, 15]
- **Prevalence:** 11/12 companies (AAPL, MSFT, NVDA, GOOGL, AMZN, META, TSLA, BRK-B, BA, CRM, AMD) | 428 mentions
- **Sector Trend:** Heaviest in Semiconductors & AI Infrastructure, Enterprise SaaS & CRM; led by NVDA (91 mentions), CRM (77 mentions), MSFT (67 mentions).
- **Deep Why:** Audiences struggle to judge isolated features, so executives zoom out to an interconnected ecosystem. That reframes the company from a replaceable vendor into daily infrastructure that is hard to leave.
- **Spin Defense Lens:** Calling any bundle of products an 'ecosystem' can disguise slow standalone demand. Ask for renewal rates, net retention, or independent developer adoption numbers.
- **Subthemes:**
  - **Enterprise & Developer Ecosystem Depth** (9/12 companies: AAPL, MSFT, NVDA, GOOGL, AMZN, META, TSLA, CRM, AMD): Platform leaders show how third-party builders and corporate IT teams multiply the usefulness of their core products.
  - **Installed Base, Recurring Revenue & Retention** (9/12 companies: AAPL, MSFT, AMZN, TSLA, JPM, BRK-B, BA, CRM, AMD): Companies emphasize repeat usage and subscription habits to prove revenue is predictable rather than won from scratch each quarter.
  - **Partner Networks & Global Distribution Reach** (11/12 companies: AAPL, MSFT, NVDA, GOOGL, AMZN, META, TSLA, BRK-B, BA, CRM, AMD): Executives point to global sales, retail, and partner networks as structural scale advantages that smaller entrants cannot match.

### Capital Allocation, Margin Discipline & Operating Scale (`capital_discipline_execution`)

- **Mapped Engine:** `attention_predictive_control` | **Moves:** [1, 4, 10]
- **Prevalence:** 10/12 companies (AAPL, MSFT, NVDA, GOOGL, META, TSLA, JPM, BRK-B, CRM, AMD) | 57 mentions
- **Sector Trend:** Heaviest in Banking & Financial Services, Semiconductors & AI Infrastructure; led by JPM (12 mentions), NVDA (11 mentions), CRM (10 mentions).
- **Deep Why:** Concrete money numbers cut through vague optimism because listeners can verify them immediately. Anchoring a story in cash flow, margins, and capital discipline signals adult operational control.
- **Spin Defense Lens:** Watch for adjusted or non-GAAP headline numbers that quietly exclude recurring stock pay or restructuring costs. Always compare the headline claim against plain cash flow and GAAP earnings.
- **Subthemes:**
  - **Cash Flow, Share Repurchases & Capital Returns** (4/12 companies: JPM, BRK-B, CRM, AMD): Management highlights cash generation, buybacks, and balance-sheet strength to prove financial resilience through market cycles.
  - **R&D and Capital Expenditure Reinvestment** (6/12 companies: AAPL, MSFT, NVDA, GOOGL, META, TSLA): Leaders defend heavy upfront spending by framing R&D and facilities as disciplined bets on future capacity rather than runaway costs.
  - **Operating Margin & Cost Discipline** (9/12 companies: MSFT, NVDA, GOOGL, AMZN, TSLA, JPM, BA, CRM, AMD): Executives pair growth claims with cost-control language to show they can expand without letting expenses outrun revenue.

### Talent, Execution Culture & Energy/Climate Commitments (`workforce_culture_sustainability`)

- **Mapped Engine:** `emotional_transport_elevation` | **Moves:** [16, 18, 24]
- **Prevalence:** 12/12 companies (AAPL, MSFT, NVDA, GOOGL, AMZN, META, TSLA, JPM, BRK-B, BA, CRM, AMD) | 390 mentions
- **Sector Trend:** Heaviest in E-Commerce & Cloud, Aerospace & Defense; led by AMZN (86 mentions), BA (68 mentions), TSLA (43 mentions).
- **Deep Why:** Numbers tell listeners what a company earned, but people and stewardship stories tell them what the company stands for. Linking workforce culture and energy commitments to execution builds identity loyalty with employees, customers, and long-term owners.
- **Spin Defense Lens:** Multi-decade climate or culture pledges set for 2040 or 2050 carry zero near-term accountability unless backed by dated interim milestones and current-year turnover or emissions data.
- **Subthemes:**
  - **Engineering Talent, Culture & Workforce Execution** (12/12 companies: AAPL, MSFT, NVDA, GOOGL, AMZN, META, TSLA, JPM, BRK-B, BA, CRM, AMD): Companies treat recruiting, training, and retaining technical staff as a decisive execution constraint in competitive markets.
  - **Clean Energy, Electrification & Emissions Targets** (11/12 companies: AAPL, MSFT, NVDA, GOOGL, AMZN, TSLA, JPM, BRK-B, BA, CRM, AMD): Executives address power sourcing, vehicle electrification, and carbon goals to satisfy regulators, customers, and energy-grid realities.
  - **Long-Term Mission & Multi-Decade Stewardship** (12/12 companies: AAPL, MSFT, NVDA, GOOGL, AMZN, META, TSLA, JPM, BRK-B, BA, CRM, AMD): Leaders elevate routine corporate updates into multi-decade stewardship narratives to anchor patient institutional shareholders.

## Per-Company Dossiers (12 Companies, 36 Disk-Verified Excerpts)

### Apple Inc. (`AAPL`) — Consumer Technology & Hardware

- **Documents:** 2 filings (9,249 words) | **Epistemic Status:** `provisional` (`0/18` promoted)
- **Dominant Engine:** `adversarial_interrogation` | **Archetype:** The Executive Bottom-Line Architect (`executive_bottom_line_architect`)
- **Studio Routing:** Sparring Persona `board_cfo` | Flight Arena `executive_qa` | Playbook `bluf-zoom-sandwich`
- **Signature Summary:** Apple Inc. leans most strongly on Adversarial Pressure & Interrogation Dynamics, marked by explicit risk-boundary framing (11.63/1k words). Its filings center on Safety, Privacy, Cybersecurity & Institutional Trust, Regulatory, Supply-Chain & Geopolitical Risk Boundaries.
- **Spin / Non-Fit Lens:** Apple Inc. writes with dense risk-boundary framing (11.63/1k words). Separate genuinely external macro or regulatory shocks from avoidable internal execution misses.
- **Raw Observables:** 27.39 words/sent | 1.18 numeric/1k | 10.34 hedges/1k | 1.08 contrast/1k | 11.63 risk/1k | 6.89 commit/1k
- **Verified Verbatim Excerpts:**
  - **`aapl-ex-1` (10-K, 2026-11-03, `raw-material/portals/company-comms/clean/aapl-10k-2026-11-03.txt` lines 51–51):** "The Company operates in a highly competitive market for skilled and experienced employees, and recognizes that recruiting and retaining top talent is critical to sustaining its culture of innovation and achieving its strategic initiatives." — In its 10-K, AAPL states its operating direction on talent, execution culture & energy/climate commitments in direct, record-ready executive prose.
  - **`aapl-ex-2` (DEF 14A, 2026-01-08, `raw-material/portals/company-comms/clean/aapl-def14a-2026-01-08.txt` lines 131–131):** "Apple also has a management Online Safety Steering Committee chaired by Apple's General Counsel, with members including senior leaders from Software Engineering, Child Safety Engineering, Trust & Safety, and Product Marketing." — In its DEF 14A, AAPL states its operating direction on safety, privacy, cybersecurity & institutional trust in direct, record-ready executive prose.
  - **`aapl-ex-3` (DEF 14A, 2026-01-08, `raw-material/portals/company-comms/clean/aapl-def14a-2026-01-08.txt` lines 127–127):** "The Privacy Steering Committee sets privacy standards for teams across Apple and acts as an escalation point for addressing privacy compliance issues for decision or further escalation." — In its DEF 14A, AAPL sets clear downside boundaries around safety, privacy, cybersecurity & institutional trust to pre-empt surprise objections.

### Microsoft Corporation (`MSFT`) — Enterprise Software & Cloud

- **Documents:** 2 filings (9,229 words) | **Epistemic Status:** `provisional` (`0/18` promoted)
- **Dominant Engine:** `humor_status_recovery` | **Archetype:** The Executive Bottom-Line Architect (`executive_bottom_line_architect`)
- **Studio Routing:** Sparring Persona `nontechnical_ceo_review` | Flight Arena `tech_to_exec_translation` | Playbook `metaphor-compression-anchor`
- **Signature Summary:** Microsoft Corporation leans most strongly on Humor, Status Calibration & Room Recovery, marked by short, crisp sentences (24.74 words/sentence) and explicit risk-boundary framing (9.51/1k words). Its filings center on Safety, Privacy, Cybersecurity & Institutional Trust, Customer Lock-In, Ecosystem Depth & Platform Moat.
- **Spin / Non-Fit Lens:** Microsoft Corporation writes with dense risk-boundary framing (9.51/1k words). Separate genuinely external macro or regulatory shocks from avoidable internal execution misses.
- **Raw Observables:** 24.74 words/sent | 1.08 numeric/1k | 6.7 hedges/1k | 1.51 contrast/1k | 9.51 risk/1k | 8.86 commit/1k
- **Verified Verbatim Excerpts:**
  - **`msft-ex-1` (10-K, 2026-07-29, `raw-material/portals/company-comms/clean/msft-10k-2026-07-29.txt` lines 89–89):** "Our Azure Security offerings include our cloud security solution and our security information and event management solution, which compete with providers in the cybersecurity and cloud security space." — In its 10-K, MSFT sets clear downside boundaries around safety, privacy, cybersecurity & institutional trust to pre-empt surprise objections.
  - **`msft-ex-2` (DEF 14A, 2026-10-21, `raw-material/portals/company-comms/clean/msft-def14a-2026-10-21.txt` lines 121–121):** "To ensure robust independent leadership on the Board, if the individual appointed as Chairman is not an independent director, or when the independent directors determine that it is in the best interests of the Company, the independent directors will also annually appoint a Lead Independent Director." — In its DEF 14A, MSFT states its operating direction on board oversight, pay alignment & shareholder accountability in direct, record-ready executive prose.
  - **`msft-ex-3` (10-K, 2026-07-29, `raw-material/portals/company-comms/clean/msft-10k-2026-07-29.txt` lines 21–21):** "We prioritize security above all else and we offer our customers integrated AI-driven products addressing security, compliance, identity, management, and privacy across customers' multi-cloud, application, and device assets." — In its 10-K, MSFT sets clear downside boundaries around safety, privacy, cybersecurity & institutional trust to pre-empt surprise objections.

### NVIDIA Corporation (`NVDA`) — Semiconductors & AI Infrastructure

- **Documents:** 2 filings (9,207 words) | **Epistemic Status:** `provisional` (`0/18` promoted)
- **Dominant Engine:** `emotional_transport_elevation` | **Archetype:** The Contrast-Pivot Debater (`contrast_pivot_debater`)
- **Studio Routing:** Sparring Persona `skeptical_vc_bar_raiser` | Flight Arena `interview_fundraising_qa` | Playbook `three-step-frame-lock`
- **Signature Summary:** NVIDIA Corporation leans most strongly on Emotional Transport, Identity & Moral Elevation, marked by balanced sentence pacing (27.02 words/sentence) and measured risk disclosures (2.06/1k words). Its filings center on AI & Cloud Platform Shift, Customer Lock-In, Ecosystem Depth & Platform Moat.
- **Spin / Non-Fit Lens:** NVIDIA Corporation keeps hedging relatively restrained (10.82/1k words), but listeners should still verify that headline strategic themes map to dated GAAP cash and margin figures.
- **Raw Observables:** 27.02 words/sent | 2.81 numeric/1k | 10.82 hedges/1k | 1.73 contrast/1k | 2.06 risk/1k | 6.82 commit/1k
- **Verified Verbatim Excerpts:**
  - **`nvda-ex-1` (10-K, 2026-02-25, `raw-material/portals/company-comms/clean/nvda-10k-2026-02-25.txt` lines 17–17):** "The large and growing number of developers and installed base across our platforms strengthens our ecosystem and increases the value of our platform for our customers." — In its 10-K, NVDA states its operating direction on customer lock-in, ecosystem depth & platform moat in direct, record-ready executive prose.
  - **`nvda-ex-2` (DEF 14A, 2026-05-12, `raw-material/portals/company-comms/clean/nvda-def14a-2026-05-12.txt` lines 15–15):** "Growth was led by Compute & Networking, where Data Center compute revenue grew 59% driven by demand for our Blackwell platform, and Data Center networking revenue increased 142% driven by the ramp of NVLink compute fabric for Blackwell systems, as well as continued growth in Ethernet and InfiniBand." — In its DEF 14A, NVDA states its operating direction on ai & cloud platform shift in direct, record-ready executive prose.
  - **`nvda-ex-3` (10-K, 2026-02-25, `raw-material/portals/company-comms/clean/nvda-10k-2026-02-25.txt` lines 47–47):** "These Data Center systems are extreme co-designed with the GPU, CPU, NVLink switch, DPU, NIC, and scale-out networking along with software stacks and algorithms to deliver data center-scale computing solutions." — In its 10-K, NVDA states its operating direction on ai & cloud platform shift in direct, record-ready executive prose.

### Alphabet Inc. (`GOOGL`) — Search, Ads & Cloud

- **Documents:** 2 filings (9,271 words) | **Epistemic Status:** `provisional` (`0/18` promoted)
- **Dominant Engine:** `emotional_transport_elevation` | **Archetype:** The Composed Premise-Separator (`composed_premise_separator`)
- **Studio Routing:** Sparring Persona `congress_chair` | Flight Arena `congressional_hearing` | Playbook `congressional-witness-two-track`
- **Signature Summary:** Alphabet Inc. leans most strongly on Emotional Transport, Identity & Moral Elevation, marked by high forward-commitment language (8.5/1k words). Its filings center on Customer Lock-In, Ecosystem Depth & Platform Moat, Safety, Privacy, Cybersecurity & Institutional Trust.
- **Spin / Non-Fit Lens:** Alphabet Inc. keeps hedging relatively restrained (9.68/1k words), but listeners should still verify that headline strategic themes map to dated GAAP cash and margin figures.
- **Raw Observables:** 29.06 words/sent | 0.86 numeric/1k | 9.68 hedges/1k | 1.08 contrast/1k | 7.1 risk/1k | 8.5 commit/1k
- **Verified Verbatim Excerpts:**
  - **`googl-ex-1` (10-K, 2026-02-05, `raw-material/portals/company-comms/clean/googl-10k-2026-02-05.txt` lines 51–51):** "Through our Google Cloud Platform and Google Workspace offerings, Google Cloud generates revenues primarily from consumption-based fees and subscriptions for infrastructure, platform, applications, and other cloud services." — In its 10-K, GOOGL states its operating direction on customer lock-in, ecosystem depth & platform moat in direct, record-ready executive prose.
  - **`googl-ex-2` (DEF 14A, 2026-04-24, `raw-material/portals/company-comms/clean/googl-def14a-2026-04-24.txt` lines 65–65):** "These include business strategy and performance, corporate governance, executive compensation, risk oversight, shareholder proposals, among other matters." — In its DEF 14A, GOOGL sets clear downside boundaries around board oversight, pay alignment & shareholder accountability to pre-empt surprise objections.
  - **`googl-ex-3` (10-K, 2026-02-05, `raw-material/portals/company-comms/clean/googl-10k-2026-02-05.txt` lines 31–31):** "We make it a priority to protect the privacy and security of our products, users, and customers, even if there are near-term financial consequences." — In its 10-K, GOOGL states its operating direction on safety, privacy, cybersecurity & institutional trust in direct, record-ready executive prose.

### Amazon.com, Inc. (`AMZN`) — E-Commerce & Cloud

- **Documents:** 2 filings (9,398 words) | **Epistemic Status:** `provisional` (`0/18` promoted)
- **Dominant Engine:** `attention_predictive_control` | **Archetype:** The Executive Bottom-Line Architect (`executive_bottom_line_architect`)
- **Studio Routing:** Sparring Persona `deal_negotiator` | Flight Arena `negotiation_deal_closing` | Playbook `bluf-zoom-sandwich`
- **Signature Summary:** Amazon.com, Inc. leans most strongly on Attention & Predictive Control, marked by heavy numeric proof (6.02/1k words). Its filings center on Talent, Execution Culture & Energy/Climate Commitments, AI & Cloud Platform Shift.
- **Spin / Non-Fit Lens:** Amazon.com, Inc. keeps hedging relatively restrained (11.41/1k words), but listeners should still verify that headline strategic themes map to dated GAAP cash and margin figures.
- **Raw Observables:** 29.48 words/sent | 6.02 numeric/1k | 11.41 hedges/1k | 0.95 contrast/1k | 6.97 risk/1k | 7.08 commit/1k
- **Verified Verbatim Excerpts:**
  - **`amzn-ex-1` (10-K, 2026-02-06, `raw-material/portals/company-comms/clean/amzn-10k-2026-02-06.txt` lines 27–27):** "In addition, safety is integral to everything we do at Amazon and we continue to invest in safety improvements such as capital improvements, new safety technology, vehicle safety controls, and engineering ergonomic solutions." — In its 10-K, AMZN states its operating direction on safety, privacy, cybersecurity & institutional trust in direct, record-ready executive prose.
  - **`amzn-ex-2` (DEF 14A, 2026-04-09, `raw-material/portals/company-comms/clean/amzn-def14a-2026-04-09.txt` lines 51–51):** "In addition, we enhanced our generative AI Seller Assistant with agentic AI capabilities that enable AI to not just respond, but to reason, plan, and help take action with a seller's permission, transforming how they run their businesses." — In its DEF 14A, AMZN states its operating direction on ai & cloud platform shift in direct, record-ready executive prose.
  - **`amzn-ex-3` (DEF 14A, 2026-04-09, `raw-material/portals/company-comms/clean/amzn-def14a-2026-04-09.txt` lines 123–123):** "We engage and collaborate with local communities to address their unique needs, from infrastructure to talent attraction and workforce development programs." — In its DEF 14A, AMZN states its operating direction on talent, execution culture & energy/climate commitments in direct, record-ready executive prose.

### Meta Platforms, Inc. (`META`) — Social Platforms & Digital Ads

- **Documents:** 2 filings (9,292 words) | **Epistemic Status:** `provisional` (`0/18` promoted)
- **Dominant Engine:** `emotional_transport_elevation` | **Archetype:** The Composed Premise-Separator (`composed_premise_separator`)
- **Studio Routing:** Sparring Persona `hostile_journalist` | Flight Arena `congressional_hearing` | Playbook `presupposition-audit-flip`
- **Signature Summary:** Meta Platforms, Inc. leans most strongly on Emotional Transport, Identity & Moral Elevation, marked by high forward-commitment language (11.95/1k words). Its filings center on Board Oversight, Pay Alignment & Shareholder Accountability, Safety, Privacy, Cybersecurity & Institutional Trust.
- **Spin / Non-Fit Lens:** Meta Platforms, Inc. carries elevated hedging density (15.83/1k words) and longer sentences (30.44 words/sentence). Listen for broad future commitments that soften accountability with 'may' or 'believe' qualifiers.
- **Raw Observables:** 30.44 words/sent | 1.29 numeric/1k | 15.83 hedges/1k | 1.51 contrast/1k | 4.52 risk/1k | 11.95 commit/1k
- **Verified Verbatim Excerpts:**
  - **`meta-ex-1` (10-K, 2026-01-29, `raw-material/portals/company-comms/clean/meta-10k-2026-01-29.txt` lines 61–61):** "We are also investing in protecting the security, privacy, and integrity of our platform by investing in both people and technology to strengthen our systems against abuse." — In its 10-K, META states its operating direction on safety, privacy, cybersecurity & institutional trust in direct, record-ready executive prose.
  - **`meta-ex-2` (DEF 14A, 2026-04-16, `raw-material/portals/company-comms/clean/meta-def14a-2026-04-16.txt` lines 175–175):** "Ambassador Kimmitt has significant responsibilities as our Lead Independent Director, including working with the Chairman to set agendas for meetings of our board of directors and having authority to call special meetings of our board of directors, and is appointed annually by our independent directors." — In its DEF 14A, META states its operating direction on board oversight, pay alignment & shareholder accountability in direct, record-ready executive prose.
  - **`meta-ex-3` (DEF 14A, 2026-04-16, `raw-material/portals/company-comms/clean/meta-def14a-2026-04-16.txt` lines 11–11):** "Our audit & privacy committee provides oversight of key areas including accounting and financial reporting, the privacy program, and product and regulatory compliance, among others." — In its DEF 14A, META sets clear downside boundaries around safety, privacy, cybersecurity & institutional trust to pre-empt surprise objections.

### Tesla, Inc. (`TSLA`) — Automotive & Clean Energy

- **Documents:** 2 filings (9,664 words) | **Epistemic Status:** `provisional` (`0/18` promoted)
- **Dominant Engine:** `frame_reality_control` | **Archetype:** The Contrast-Pivot Debater (`contrast_pivot_debater`)
- **Studio Routing:** Sparring Persona `skeptical_vc_bar_raiser` | Flight Arena `formal_debate` | Playbook `oxford-steelman-trap`
- **Signature Summary:** Tesla, Inc. leans most strongly on Frame & Reality Control, marked by sharp contrast pivots (2.78/1k words). Its filings center on Talent, Execution Culture & Energy/Climate Commitments, Customer Lock-In, Ecosystem Depth & Platform Moat.
- **Spin / Non-Fit Lens:** Tesla, Inc. keeps hedging relatively restrained (9.07/1k words), but listeners should still verify that headline strategic themes map to dated GAAP cash and margin figures.
- **Raw Observables:** 27.49 words/sent | 1.44 numeric/1k | 9.07 hedges/1k | 2.78 contrast/1k | 4.43 risk/1k | 7.21 commit/1k
- **Verified Verbatim Excerpts:**
  - **`tsla-ex-1` (10-K, 2026-01-29, `raw-material/portals/company-comms/clean/tsla-10k-2026-01-29.txt` lines 93–93):** "While the regulatory regime for energy storage projects is still under development, there are various policies, incentives and financial mechanisms at the federal, state and local levels that support the adoption of energy storage." — In its 10-K, TSLA uses explicit contrast framing to sharpen its strategic position on talent, execution culture & energy/climate commitments.
  - **`tsla-ex-2` (DEF 14A, 2026-10-19, `raw-material/portals/company-comms/clean/tsla-def14a-2026-10-19.txt` lines 41–41):** "Our corporate governance structure has facilitated several key decisions which have set Tesla up to achieve long-term success and our mission in building a world of amazing abundance." — In its DEF 14A, TSLA states its operating direction on board oversight, pay alignment & shareholder accountability in direct, record-ready executive prose.
  - **`tsla-ex-3` (10-K, 2026-01-29, `raw-material/portals/company-comms/clean/tsla-10k-2026-01-29.txt` lines 3–3):** "We emphasize performance, attractive styling and the safety of our users and workforce in the design and manufacture of our products and are continuing to develop full self-driving technology for improved safety." — In its 10-K, TSLA states its operating direction on safety, privacy, cybersecurity & institutional trust in direct, record-ready executive prose.

### JPMorgan Chase & Co. (`JPM`) — Banking & Financial Services

- **Documents:** 2 filings (9,232 words) | **Epistemic Status:** `provisional` (`0/18` promoted)
- **Dominant Engine:** `adversarial_interrogation` | **Archetype:** The Record-Lock Inquisitor (`record_lock_inquisitor`)
- **Studio Routing:** Sparring Persona `board_cfo` | Flight Arena `executive_qa` | Playbook `four-beat-cross-exam-ladder`
- **Signature Summary:** JPMorgan Chase & Co. leans most strongly on Adversarial Pressure & Interrogation Dynamics, marked by balanced sentence pacing (25.64 words/sentence) and measured risk disclosures (6.86/1k words). Its filings center on Board Oversight, Pay Alignment & Shareholder Accountability, Talent, Execution Culture & Energy/Climate Commitments.
- **Spin / Non-Fit Lens:** JPMorgan Chase & Co. keeps hedging relatively restrained (11.25/1k words), but listeners should still verify that headline strategic themes map to dated GAAP cash and margin figures.
- **Raw Observables:** 25.64 words/sent | 2.57 numeric/1k | 11.25 hedges/1k | 0.86 contrast/1k | 6.86 risk/1k | 7.07 commit/1k
- **Verified Verbatim Excerpts:**
  - **`jpm-ex-1` (10-K, 2026-02-13, `raw-material/portals/company-comms/clean/jpm-10k-2026-02-13.txt` lines 89–89):** "The Firm and its subsidiaries are subject to laws, rules and regulations globally concerning data, including data protection, consumer protection, privacy, cybersecurity, artificial intelligence and related matters." — In its 10-K, JPM sets clear downside boundaries around safety, privacy, cybersecurity & institutional trust to pre-empt surprise objections.
  - **`jpm-ex-2` (DEF 14A, 2026-04-06, `raw-material/portals/company-comms/clean/jpm-def14a-2026-04-06.txt` lines 11–11):** "Jamie's vision, integrity, and commitment to our clients, communities, and employees have been instrumental in the Firm's long-term success." — In its DEF 14A, JPM states its operating direction on talent, execution culture & energy/climate commitments in direct, record-ready executive prose.
  - **`jpm-ex-3` (DEF 14A, 2026-04-06, `raw-material/portals/company-comms/clean/jpm-def14a-2026-04-06.txt` lines 143–143):** "As required by the Firm's Governance Principles, when the role of the Chair is combined with that of the CEO, the independent directors appoint a Lead Independent Director." — In its DEF 14A, JPM states its operating direction on board oversight, pay alignment & shareholder accountability in direct, record-ready executive prose.

### Berkshire Hathaway Inc. (`BRK-B`) — Diversified Conglomerate & Insurance

- **Documents:** 2 filings (9,256 words) | **Epistemic Status:** `provisional` (`0/18` promoted)
- **Dominant Engine:** `humor_status_recovery` | **Archetype:** The Socratic Stress-Tester (`socratic_stress_tester`)
- **Studio Routing:** Sparring Persona `deal_negotiator` | Flight Arena `executive_qa` | Playbook `bluf-zoom-sandwich`
- **Signature Summary:** Berkshire Hathaway Inc. leans most strongly on Humor, Status Calibration & Room Recovery, marked by short, crisp sentences (22.12 words/sentence) and explicit risk-boundary framing (8.03/1k words). Its filings center on Board Oversight, Pay Alignment & Shareholder Accountability, Customer Lock-In, Ecosystem Depth & Platform Moat.
- **Spin / Non-Fit Lens:** Berkshire Hathaway Inc. keeps hedging relatively restrained (7.82/1k words), but listeners should still verify that headline strategic themes map to dated GAAP cash and margin figures.
- **Raw Observables:** 22.12 words/sent | 2.57 numeric/1k | 7.82 hedges/1k | 1.39 contrast/1k | 8.03 risk/1k | 2.46 commit/1k
- **Verified Verbatim Excerpts:**
  - **`brk-b-ex-1` (10-K, 2026-03-02, `raw-material/portals/company-comms/clean/brk-b-10k-2026-03-02.txt` lines 5–5):** "The Berkshire Code of Business Conduct and Ethics emphasizes, among other things, the commitment to ethics and compliance with government laws and regulations and provides basic standards for ethical and legal behavior of its employees." — In its 10-K, BRK-B pairs explicit risk boundaries with active execution commitments inside safety, privacy, cybersecurity & institutional trust.
  - **`brk-b-ex-2` (DEF 14A, 2026-03-13, `raw-material/portals/company-comms/clean/brk-b-def14a-2026-03-13.txt` lines 67–67):** "Thomas Murphy brings to the Board his substantial financial experience as a partner of Crestview Partners and as a partner of Goldman Sachs & Co." — In its DEF 14A, BRK-B states its operating direction on customer lock-in, ecosystem depth & platform moat in direct, record-ready executive prose.
  - **`brk-b-ex-3` (DEF 14A, 2026-03-13, `raw-material/portals/company-comms/clean/brk-b-def14a-2026-03-13.txt` lines 97–97):** "The Board of Directors has established an Audit Committee in accordance with Section 3(a)(58)A of the Securities Exchange Act of 1934." — In its DEF 14A, BRK-B states its operating direction on board oversight, pay alignment & shareholder accountability in direct, record-ready executive prose.

### The Boeing Company (`BA`) — Aerospace & Defense

- **Documents:** 2 filings (9,496 words) | **Epistemic Status:** `provisional` (`0/18` promoted)
- **Dominant Engine:** `adversarial_interrogation` | **Archetype:** The Moral-Elevation Orator (`moral_elevation_orator`)
- **Studio Routing:** Sparring Persona `angry_stakeholder` | Flight Arena `crisis_conflict_1on1` | Playbook `vulnerability-to-standard-reset`
- **Signature Summary:** The Boeing Company leans most strongly on Adversarial Pressure & Interrogation Dynamics, marked by explicit risk-boundary framing (11.7/1k words). Its filings center on Safety, Privacy, Cybersecurity & Institutional Trust, Talent, Execution Culture & Energy/Climate Commitments.
- **Spin / Non-Fit Lens:** The Boeing Company writes with dense risk-boundary framing (11.7/1k words). Separate genuinely external macro or regulatory shocks from avoidable internal execution misses.
- **Raw Observables:** 27.92 words/sent | 1.78 numeric/1k | 11.38 hedges/1k | 1.15 contrast/1k | 11.7 risk/1k | 7.31 commit/1k
- **Verified Verbatim Excerpts:**
  - **`ba-ex-1` (10-K, 2026-01-30, `raw-material/portals/company-comms/clean/ba-10k-2026-01-30.txt` lines 25–25):** "Additionally, we continue to focus on creating a culture where all employees feel empowered to speak up and provide multiple channels for all employees to ask for guidance and report concerns, including those related to ethics, safety or quality." — In its 10-K, BA states its operating direction on talent, execution culture & energy/climate commitments in direct, record-ready executive prose.
  - **`ba-ex-2` (DEF 14A, 2026-03-06, `raw-material/portals/company-comms/clean/ba-def14a-2026-03-06.txt` lines 69–69):** "Admiral Richardson brings to the Board deep expertise in safety, regulation, cybersecurity and oversight of complex, high-risk systems, as well as extensive crisis management and national security experience." — In its DEF 14A, BA sets clear downside boundaries around safety, privacy, cybersecurity & institutional trust to pre-empt surprise objections.
  - **`ba-ex-3` (DEF 14A, 2026-03-06, `raw-material/portals/company-comms/clean/ba-def14a-2026-03-06.txt` lines 3–3):** "While culture change of this magnitude takes time, I am encouraged by the progress the company has made to date and seeing employees at all levels embracing the new Values and Behaviors." — In its DEF 14A, BA uses explicit contrast framing to sharpen its strategic position on talent, execution culture & energy/climate commitments.

### Salesforce, Inc. (`CRM`) — Enterprise SaaS & CRM

- **Documents:** 2 filings (9,223 words) | **Epistemic Status:** `provisional` (`0/18` promoted)
- **Dominant Engine:** `emotional_transport_elevation` | **Archetype:** The Scene-First Storyteller (`scene_first_storyteller`)
- **Studio Routing:** Sparring Persona `skeptical_enterprise_buyer` | Flight Arena `sales_discovery_objections` | Playbook `story-mirror-call-arc`
- **Signature Summary:** Salesforce, Inc. leans most strongly on Emotional Transport, Identity & Moral Elevation, marked by heavy numeric proof (4.22/1k words) and high forward-commitment language (11.89/1k words). Its filings center on Customer Lock-In, Ecosystem Depth & Platform Moat, Board Oversight, Pay Alignment & Shareholder Accountability.
- **Spin / Non-Fit Lens:** Salesforce, Inc. pairs high forward-commitment language (11.89/1k words) with comparatively light risk-boundary density (3.03/1k words). Press for explicit downside thresholds and concrete payback dates.
- **Raw Observables:** 26.35 words/sent | 4.22 numeric/1k | 7.68 hedges/1k | 1.73 contrast/1k | 3.03 risk/1k | 11.89 commit/1k
- **Verified Verbatim Excerpts:**
  - **`crm-ex-1` (10-K, 2026-03-02, `raw-material/portals/company-comms/clean/crm-10k-2026-03-02.txt` lines 11–11):** "Foremost among these is trust, which is paramount and the foundation for everything we do, and is also firmly rooted in compliance with applicable laws governing security, privacy, data protection and operational integrity." — In its 10-K, CRM pairs explicit risk boundaries with active execution commitments inside safety, privacy, cybersecurity & institutional trust.
  - **`crm-ex-2` (DEF 14A, 2026-04-16, `raw-material/portals/company-comms/clean/crm-def14a-2026-04-16.txt` lines 133–133):** "Per our Corporate Governance Guidelines, the Lead Independent Director shall serve for a two-year term and shall be the Chair of the Nominating and Corporate Governance Committee, unless otherwise elected by the independent directors." — In its DEF 14A, CRM states its operating direction on board oversight, pay alignment & shareholder accountability in direct, record-ready executive prose.
  - **`crm-ex-3` (10-K, 2026-03-02, `raw-material/portals/company-comms/clean/crm-10k-2026-03-02.txt` lines 11–11):** "Our customers expect to trust and rely on our technology to meet the high enterprise-grade standards of security, privacy, performance, legal compliance and availability at scale." — In its 10-K, CRM pairs explicit risk boundaries with active execution commitments inside safety, privacy, cybersecurity & institutional trust.

### Advanced Micro Devices, Inc. (`AMD`) — Semiconductors & Computing

- **Documents:** 2 filings (9,315 words) | **Epistemic Status:** `provisional` (`0/18` promoted)
- **Dominant Engine:** `humor_status_recovery` | **Archetype:** The Contrast-Pivot Debater (`contrast_pivot_debater`)
- **Studio Routing:** Sparring Persona `nontechnical_ceo_review` | Flight Arena `tech_to_exec_translation` | Playbook `three-step-frame-lock`
- **Signature Summary:** Advanced Micro Devices, Inc. leans most strongly on Humor, Status Calibration & Room Recovery, marked by low hedging density (7.91/1k words). Its filings center on AI & Cloud Platform Shift, Customer Lock-In, Ecosystem Depth & Platform Moat.
- **Spin / Non-Fit Lens:** Advanced Micro Devices, Inc. keeps hedging relatively restrained (7.91/1k words), but listeners should still verify that headline strategic themes map to dated GAAP cash and margin figures.
- **Raw Observables:** 26.72 words/sent | 0.64 numeric/1k | 7.91 hedges/1k | 1.39 contrast/1k | 1.92 risk/1k | 5.24 commit/1k
- **Verified Verbatim Excerpts:**
  - **`amd-ex-1` (10-K, 2026-02-04, `raw-material/portals/company-comms/clean/amd-10k-2026-02-04.txt` lines 7–7):** "We also offer data center rack-scale platform designs that incorporate AMD data center products to meet the growing performance demands of AI supercomputers and machine learning workloads." — In its 10-K, AMD states its operating direction on ai & cloud platform shift in direct, record-ready executive prose.
  - **`amd-ex-2` (DEF 14A, 2026-03-27, `raw-material/portals/company-comms/clean/amd-def14a-2026-03-27.txt` lines 73–73):** "However, the Board and the Compensation Committee will review the voting results and take them into consideration when making future decisions about our executive compensation program." — In its DEF 14A, AMD uses explicit contrast framing to sharpen its strategic position on board oversight, pay alignment & shareholder accountability.
  - **`amd-ex-3` (10-K, 2026-02-04, `raw-material/portals/company-comms/clean/amd-10k-2026-02-04.txt` lines 39–39):** "Building on our AI PC momentum, we expanded our portfolio by introducing Ryzen AI-powered platforms across notebooks and mini desktops and introduced a new reference platform for AI developers in January 2026, the Ryzen AI Halo, that features up to 128GB of memory for large AI model support." — In its 10-K, AMD states its operating direction on customer lock-in, ecosystem depth & platform moat in direct, record-ready executive prose.
