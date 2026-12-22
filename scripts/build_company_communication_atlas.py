#!/usr/bin/env python3
"""Cross-Company & Per-Company Executive Communication Atlas Builder (Campaign 10, Track 2).

Reads primary SEC EDGAR filings ingested under raw-material/portals/company-comms/
(portal-manifest.json + 24 clean/*.txt files across 12 major public companies) and
deterministically generates:
  - analysis/company-communication-atlas.json
  - analysis/company-communication-atlas.md

Fail-closed gates enforced BEFORE writing output files:
  - Exactly 12 companies and 24 documents loaded with matching SHA-256 checksums.
  - 36/36 (3 per company) verbatim excerpts verified fail-closed against disk:
      quote in raw_text AND raw_text[char_start:char_end] == quote
      and exact 1-indexed line_start / line_end match.
  - totals.disk_verified_ratio == 1.0, totals.companies == 12, totals.verified_excerpts == 36.
  - Strict provisional epistemic boundary:
      epistemic_status == "provisional", promoted_jobs == 0 (non-bool int), total_jobs == 18 (non-bool int).
  - Every mapped engine, playbook, archetype, sparring persona, and flight arena ID
    verified against canonical Repo 1 sources (master-speaking-architecture.json,
    speaker-archetypes.json, site/studio.js).
  - Every mapped move is an integer in 1..27.
  - Zero forbidden pseudo-acoustic keys anywhere in the JSON tree.
  - Zero forbidden corporate buzzwords in all authored prose (skipping verbatim quote,
    source_url, source_file, and company fields).
  - Rendered markdown references analysis/transcript-backed-concrete-speaking-approaches.md,
    states provisional 0/18 status, and only backticks existing repo-relative paths.
"""

from __future__ import annotations

import hashlib
import json
import re
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
PORTAL_DIR = ROOT / "raw-material" / "portals" / "company-comms"
MANIFEST_PATH = PORTAL_DIR / "portal-manifest.json"
MASTER_ARCH_PATH = ROOT / "analysis" / "master-speaking-architecture.json"
ARCHETYPES_PATH = ROOT / "analysis" / "speaker-archetypes.json"
STUDIO_JS_PATH = ROOT / "site" / "studio.js"
OUT_JSON = ROOT / "analysis" / "company-communication-atlas.json"
OUT_MD = ROOT / "analysis" / "company-communication-atlas.md"

FORBIDDEN_PROSODY_KEYS: frozenset[str] = frozenset(
    {
        "confidence_score",
        "charisma_score",
        "persuasion_score",
        "authority_score",
        "warmth_score",
    }
)

FORBIDDEN_BUZZWORD_RE = re.compile(
    r"\b(?:synergy|leverage|leveraging|leveraged|optimize|optimizing|optimized|"
    r"impactful|value-add|circle back|unlock|unlocking|empower|empowering|"
    r"game-changer|game changer)\b",
    re.IGNORECASE,
)

CLAIM_BOUNDARY = (
    "Provisional cross-company and per-company executive communication atlas "
    "(12 major public companies, 24 primary SEC EDGAR 10-K and DEF 14A filings, "
    "7 themes, 21 subthemes, 36 disk-verified verbatim excerpts; 0/18 canonical "
    "communication jobs promoted). Measures observable lexical and structural "
    "text patterns only — never validated effectiveness proof or fake confidence, "
    "charisma, persuasion, authority, or warmth scores."
)

# Observable lexical patterns (transparent, reproducible, zero pseudo-acoustics)
HEDGE_RE = re.compile(
    r"\b(?:may|might|could|would|should|approximately|generally|typically|"
    r"potentially|subject to|uncertain|uncertainty|believe|believes|expect|"
    r"expects|anticipate|anticipates|estimate|estimates|intend|intends|seek|"
    r"seeks|endeavor|strive)\b",
    re.IGNORECASE,
)

CONTRAST_RE = re.compile(
    r"\b(?:however|while|whereas|although|rather than|instead of|not only|"
    r"but also|compared to|compared with|versus|despite|unlike|in contrast|"
    r"on the other hand|yet|nevertheless|nonetheless)\b",
    re.IGNORECASE,
)

RISK_RE = re.compile(
    r"\b(?:risk|risks|adverse|adversely|materially|litigation|regulatory|"
    r"regulation|compliance|disruption|volatile|volatility|tariff|tariffs|"
    r"geopolitical|cybersecurity|breach|liability|exposure|threat|threats|"
    r"failure|defect|penalty|investigation)\b",
    re.IGNORECASE,
)

COMMIT_RE = re.compile(
    r"\b(?:commit|committed|commitment|will continue|mission|purpose|vision|"
    r"long-term|build|building|deliver|delivering|protect|protecting|serve|"
    r"serving|trust|future|transform|pioneer|lead|leading|invest|investing)\b",
    re.IGNORECASE,
)

NUMERIC_RE = re.compile(
    r"(?:\$\d[\d,\.]*|\b\d+(?:\.\d+)?%|\b\d{1,3}(?:,\d{3})+\b|"
    r"\b\d+(?:\.\d+)?\s*(?:billion|million|thousand|trillion|gw|mw|nm)\b)",
    re.IGNORECASE,
)

# Boilerplate filter for selecting substantive executive narrative excerpts
BOILERPLATE_EXCERPT_RE = re.compile(
    r"(?:Private Securities Litigation Reform Act|forward-looking statements|"
    r"incorporated herein by reference|Annual Meeting of (?:Shareholders|Stockholders)|"
    r"stockholder of record|close of business on|virtual meeting format|"
    r"Form 10-K|Rule 14a|proxy statement|shares of .*? stock outstanding|"
    r"CHI Health Center|Pacific Time|Eastern Time|Central Time|"
    r"SEC(?:'s)? website|investor relations website|Table of Contents|"
    r"Item \d+[A-Z]?\.|Note \d+ to Consolidated|www\.[a-z0-9.-]+\.[a-z]{2,}|"
    r"For more (?:detailed )?information|please refer to|beginning on page \d+)",
    re.IGNORECASE,
)

DIMENSIONS: list[dict[str, str]] = [
    {
        "id": "compression_clarity",
        "label": "Compression & Plain-Language Clarity",
        "mapped_engine": "attention_predictive_control",
        "direction": "higher_is_stronger",
        "formula_note": (
            "Normalized 0-100 score rewarding shorter average sentence length "
            "(lower avg_sentence_words = faster working-memory processing)."
        ),
    },
    {
        "id": "risk_boundary_framing",
        "label": "Uncertainty & Risk-Boundary Framing",
        "mapped_engine": "adversarial_interrogation",
        "direction": "higher_is_stronger",
        "formula_note": (
            "Normalized 0-100 score tracking explicit downside, regulatory, "
            "litigation, supply-chain, and failure-boundary language per 1,000 words."
        ),
    },
    {
        "id": "contrast_scoreboard",
        "label": "Contrast & Scoreboard Framing",
        "mapped_engine": "frame_reality_control",
        "direction": "higher_is_stronger",
        "formula_note": (
            "Normalized 0-100 score measuring explicit contrast, comparison, "
            "and pivot markers (however, rather than, while, despite) per 1,000 words."
        ),
    },
    {
        "id": "concrete_proof_anchoring",
        "label": "Concrete Proof & Metric Anchoring",
        "mapped_engine": "attention_predictive_control",
        "direction": "higher_is_stronger",
        "formula_note": (
            "Normalized 0-100 score measuring dollar figures, percentages, "
            "scale counts, and quantified milestones per 1,000 words."
        ),
    },
    {
        "id": "narrative_elevation",
        "label": "Forward-Commitment & Narrative Elevation",
        "mapped_engine": "emotional_transport_elevation",
        "direction": "higher_is_stronger",
        "formula_note": (
            "Normalized 0-100 score tracking mission, long-term commitment, "
            "stewardship, and directional action verbs per 1,000 words."
        ),
    },
    {
        "id": "hedging_spin_density",
        "label": "Spin & Hedging Density (Lower = Clearer)",
        "mapped_engine": "humor_status_recovery",
        "direction": "lower_is_clearer",
        "formula_note": (
            "Normalized 0-100 score measuring modal qualifiers and softening "
            "hedges (may, might, could, potentially, believe, expect) per 1,000 words; "
            "lower scores indicate more direct, less hedged prose."
        ),
    },
]

# 7 major themes x 3 subthemes = 21 subthemes (all grounded in observed SEC filings)
THEME_SPECS: list[dict[str, Any]] = [
    {
        "id": "ai_compute_platform_shift",
        "name": "AI & Cloud Platform Shift",
        "mapped_engine": "frame_reality_control",
        "mapped_moves": [2, 5, 11],
        "pattern": (
            r"\b(?:artificial intelligence|generative ai|agentic|machine learning|"
            r"accelerated computing|data center|data centers|ai infrastructure|"
            r"cloud computing|copilot|foundation model|large language model|"
            r"neural network|gpu|gpus|ai platform|ai capabilities)\b"
        ),
        "min_company_hits": 3,
        "deep_why": (
            "Investors and customers price companies on what the next five years "
            "look like, not just last quarter's receipts. Framing products around "
            "an industry-wide AI and cloud shift resets the listener's mental "
            "scoreboard from short-term cost to long-term platform territory."
        ),
        "spin_defense_note": (
            "Watch for broad AI ambition paired with zero concrete revenue, "
            "customer adoption counts, or capital-cost payback timelines. Ask: "
            "which specific product line earned measurable cash from this shift?"
        ),
        "subthemes": [
            {
                "id": "generative_agentic_ai",
                "name": "Generative & Agentic AI Rollout",
                "pattern": r"\b(?:generative ai|agentic|copilot|ai assistant|large language model|foundation model|ai agents?|artificial intelligence)\b",
                "min_company_hits": 2,
                "plain_explanation": (
                    "Executives position software and devices as active assistants "
                    "that automate multi-step tasks rather than passive tools."
                ),
            },
            {
                "id": "cloud_datacenter_scale",
                "name": "Cloud & Data-Center Infrastructure Buildout",
                "pattern": r"\b(?:data center|data centers|cloud infrastructure|cloud services|hyperscale|compute capacity|server|servers|aws|azure)\b",
                "min_company_hits": 2,
                "plain_explanation": (
                    "Leaders justify heavy physical spending on servers, power, and "
                    "facilities by tying it directly to enterprise cloud demand."
                ),
            },
            {
                "id": "silicon_accelerated_compute",
                "name": "Custom Silicon & Accelerated Computing",
                "pattern": r"\b(?:accelerated computing|semiconductor|semiconductors|silicon|gpu|gpus|processor|processors|chip|chips|wafer)\b",
                "min_company_hits": 2,
                "plain_explanation": (
                    "Hardware and platform leaders highlight proprietary chip design "
                    "to prove performance advantages that rivals cannot copy quickly."
                ),
            },
        ],
    },
    {
        "id": "risk_regulatory_geopolitics",
        "name": "Regulatory, Supply-Chain & Geopolitical Risk Boundaries",
        "mapped_engine": "adversarial_interrogation",
        "mapped_moves": [8, 12, 19],
        "pattern": (
            r"\b(?:supply chain|tariff|tariffs|geopolitical|export control|"
            r"export controls|trade restriction|antitrust|regulatory|litigation|"
            r"sanction|sanctions|macroeconomic|inflation|foreign currency)\b"
        ),
        "min_company_hits": 3,
        "deep_why": (
            "Human trust collapses faster from a surprise loss than from a "
            "warned-about risk. Naming external boundaries upfront lowers legal "
            "exposure and separates management execution from macro shocks."
        ),
        "spin_defense_note": (
            "Long lists of generic external threats can blur the line between "
            "bad luck and avoidable operating mistakes. Check whether the company "
            "states what it controls versus what it blames on outside forces."
        ),
        "subthemes": [
            {
                "id": "trade_tariff_supply_chain",
                "name": "Trade Restrictions, Tariffs & Supply-Chain Exposure",
                "pattern": r"\b(?:supply chain|tariff|tariffs|export control|export controls|trade restriction|component shortage|supplier|suppliers|manufacturing)\b",
                "min_company_hits": 2,
                "plain_explanation": (
                    "Companies map single-country manufacturing, tariff hikes, and "
                    "export limits to prepare investors for sudden cost or delivery swings."
                ),
            },
            {
                "id": "antitrust_regulatory_scrutiny",
                "name": "Antitrust, Litigation & Regulatory Oversight",
                "pattern": r"\b(?:antitrust|regulatory|regulation|regulations|litigation|lawsuit|investigation|enforcement|government oversight)\b",
                "min_company_hits": 2,
                "plain_explanation": (
                    "Large firms address government investigations and court challenges "
                    "in narrow, factual terms to avoid admitting liability on the record."
                ),
            },
            {
                "id": "macro_currency_volatility",
                "name": "Macroeconomic, Inflation & Currency Volatility",
                "pattern": r"\b(?:macroeconomic|inflation|interest rate|interest rates|foreign currency|exchange rate|recession|economic conditions)\b",
                "min_company_hits": 2,
                "plain_explanation": (
                    "Management frames rate moves, inflation, and currency swings as "
                    "external weather so core business performance stays legible."
                ),
            },
        ],
    },
    {
        "id": "governance_shareholder_accountability",
        "name": "Board Oversight, Pay Alignment & Shareholder Accountability",
        "mapped_engine": "adversarial_interrogation",
        "mapped_moves": [7, 13, 21],
        "pattern": (
            r"\b(?:board of directors|corporate governance|executive compensation|"
            r"pay-for-performance|say-on-pay|fiduciary|independent director|"
            r"independent directors|audit committee|stockholder engagement|"
            r"shareholder engagement|clawback)\b"
        ),
        "min_company_hits": 4,
        "deep_why": (
            "Proxy voters act like skeptical judges who assume insiders will "
            "overpay themselves unless checked. Showing independent oversight "
            "and clear pay rules pre-answers that suspicion before votes are cast."
        ),
        "spin_defense_note": (
            "Saying pay is 'aligned with performance' means little if bonus targets "
            "reset downward after a bad year. Look for exact metric formulas, "
            "clawback triggers, and whether targets moved."
        ),
        "subthemes": [
            {
                "id": "pay_for_performance_alignment",
                "name": "Pay-for-Performance & Executive Compensation Defense",
                "pattern": r"\b(?:executive compensation|pay-for-performance|say-on-pay|incentive plan|performance-based|equity award|equity awards|clawback)\b",
                "min_company_hits": 2,
                "plain_explanation": (
                    "Compensation committees justify CEO and executive awards by tying "
                    "payouts to multi-year stock or operating benchmarks."
                ),
            },
            {
                "id": "board_independence_refresh",
                "name": "Board Independence, Oversight & Refreshment",
                "pattern": r"\b(?:independent director|independent directors|board oversight|board refreshment|audit committee|nominating|lead independent)\b",
                "min_company_hits": 2,
                "plain_explanation": (
                    "Boards emphasize outside director experience, committee structure, "
                    "and periodic seat turnover to prove management is genuinely supervised."
                ),
            },
            {
                "id": "shareholder_engagement_voting",
                "name": "Shareholder Engagement & Proxy Voting Framing",
                "pattern": r"\b(?:shareholder engagement|stockholder engagement|shareholder feedback|stockholder feedback|proxy statement|annual meeting|voting)\b",
                "min_company_hits": 2,
                "plain_explanation": (
                    "Companies highlight outreach calls with institutional owners to "
                    "show they listened before asking for favorable proxy votes."
                ),
            },
        ],
    },
    {
        "id": "safety_trust_security",
        "name": "Safety, Privacy, Cybersecurity & Institutional Trust",
        "mapped_engine": "emotional_transport_elevation",
        "mapped_moves": [14, 17, 23],
        "pattern": (
            r"\b(?:safety|cybersecurity|data privacy|privacy|security|"
            r"quality management|regaining the trust|trust|integrity|"
            r"compliance|responsible ai|reliability)\b"
        ),
        "min_company_hits": 4,
        "deep_why": (
            "Safety and security failures trigger an immediate threat response "
            "in customers, regulators, and employees. Putting protection and "
            "reliability ahead of growth calms the room and restores permission to operate."
        ),
        "spin_defense_note": (
            "Warm pledges about 'putting safety first' are cheap without named "
            "audits, incident counts, or stopped-production authority. Check for "
            "concrete operational checks rather than broad values slogans."
        ),
        "subthemes": [
            {
                "id": "product_operational_safety",
                "name": "Product Quality, Operational Safety & Reliability",
                "pattern": r"\b(?:safety|quality|reliability|defect|defects|inspection|aircraft|certification|uptime)\b",
                "min_company_hits": 2,
                "plain_explanation": (
                    "Executives address physical safety, defect prevention, and system "
                    "reliability directly when operational failures threaten public confidence."
                ),
            },
            {
                "id": "cybersecurity_data_privacy",
                "name": "Cybersecurity, Data Privacy & Threat Defense",
                "pattern": r"\b(?:cybersecurity|privacy|data protection|security|breach|threat|threats|encryption|unauthorized access)\b",
                "min_company_hits": 2,
                "plain_explanation": (
                    "Firms detail digital defense controls and privacy safeguards to "
                    "reassure enterprise buyers and regulators about data handling."
                ),
            },
            {
                "id": "trust_rebuilding_ethics",
                "name": "Trust Rebuilding, Compliance & Responsible Use",
                "pattern": r"\b(?:trust|integrity|ethics|ethical|responsible|accountability|transparency|compliance)\b",
                "min_company_hits": 2,
                "plain_explanation": (
                    "Leadership links everyday rule-following to long-term brand trust, "
                    "especially after public controversy or rapid technology shifts."
                ),
            },
        ],
    },
    {
        "id": "customer_ecosystem_moat",
        "name": "Customer Lock-In, Ecosystem Depth & Platform Moat",
        "mapped_engine": "frame_reality_control",
        "mapped_moves": [3, 9, 15],
        "pattern": (
            r"\b(?:ecosystem|platform|platforms|installed base|developer|"
            r"developers|enterprise customers|subscription|subscriptions|"
            r"customer satisfaction|customer trust|partner|partners|marketplace)\b"
        ),
        "min_company_hits": 4,
        "deep_why": (
            "Audiences struggle to judge isolated features, so executives zoom "
            "out to an interconnected ecosystem. That reframes the company from "
            "a replaceable vendor into daily infrastructure that is hard to leave."
        ),
        "spin_defense_note": (
            "Calling any bundle of products an 'ecosystem' can disguise slow "
            "standalone demand. Ask for renewal rates, net retention, or independent "
            "developer adoption numbers."
        ),
        "subthemes": [
            {
                "id": "enterprise_developer_ecosystem",
                "name": "Enterprise & Developer Ecosystem Depth",
                "pattern": r"\b(?:ecosystem|developer|developers|enterprise|software platform|api|marketplace|partner ecosystem)\b",
                "min_company_hits": 2,
                "plain_explanation": (
                    "Platform leaders show how third-party builders and corporate IT "
                    "teams multiply the usefulness of their core products."
                ),
            },
            {
                "id": "installed_base_switching",
                "name": "Installed Base, Recurring Revenue & Retention",
                "pattern": r"\b(?:installed base|subscription|subscriptions|recurring|retention|loyalty|active users|subscribers)\b",
                "min_company_hits": 2,
                "plain_explanation": (
                    "Companies emphasize repeat usage and subscription habits to prove "
                    "revenue is predictable rather than won from scratch each quarter."
                ),
            },
            {
                "id": "partner_channel_distribution",
                "name": "Partner Networks & Global Distribution Reach",
                "pattern": r"\b(?:partner|partners|channel|distribution|global reach|merchants|advertisers|retailers|carriers)\b",
                "min_company_hits": 2,
                "plain_explanation": (
                    "Executives point to global sales, retail, and partner networks "
                    "as structural scale advantages that smaller entrants cannot match."
                ),
            },
        ],
    },
    {
        "id": "capital_discipline_execution",
        "name": "Capital Allocation, Margin Discipline & Operating Scale",
        "mapped_engine": "attention_predictive_control",
        "mapped_moves": [1, 4, 10],
        "pattern": (
            r"\b(?:capital allocation|cash flow|free cash flow|share repurchase|"
            r"dividend|dividends|operating income|operating margin|balance sheet|"
            r"liquidity|capital expenditure|capital expenditures|research and development|r&d)\b"
        ),
        "min_company_hits": 2,
        "deep_why": (
            "Concrete money numbers cut through vague optimism because listeners "
            "can verify them immediately. Anchoring a story in cash flow, margins, "
            "and capital discipline signals adult operational control."
        ),
        "spin_defense_note": (
            "Watch for adjusted or non-GAAP headline numbers that quietly exclude "
            "recurring stock pay or restructuring costs. Always compare the headline "
            "claim against plain cash flow and GAAP earnings."
        ),
        "subthemes": [
            {
                "id": "cash_flow_capital_returns",
                "name": "Cash Flow, Share Repurchases & Capital Returns",
                "pattern": r"\b(?:cash flow|free cash flow|share repurchase|repurchases|dividend|dividends|capital return|balance sheet|liquidity)\b",
                "min_company_hits": 2,
                "plain_explanation": (
                    "Management highlights cash generation, buybacks, and balance-sheet "
                    "strength to prove financial resilience through market cycles."
                ),
            },
            {
                "id": "capex_rd_reinvestment",
                "name": "R&D and Capital Expenditure Reinvestment",
                "pattern": r"\b(?:research and development|r&d|capital expenditure|capital expenditures|infrastructure investment|long-term investment)\b",
                "min_company_hits": 2,
                "plain_explanation": (
                    "Leaders defend heavy upfront spending by framing R&D and facilities "
                    "as disciplined bets on future capacity rather than runaway costs."
                ),
            },
            {
                "id": "margin_cost_efficiency",
                "name": "Operating Margin & Cost Discipline",
                "pattern": r"\b(?:operating margin|gross margin|cost structure|efficiency|productivity|operating income|profitability|disciplined)\b",
                "min_company_hits": 2,
                "plain_explanation": (
                    "Executives pair growth claims with cost-control language to show "
                    "they can expand without letting expenses outrun revenue."
                ),
            },
        ],
    },
    {
        "id": "workforce_culture_sustainability",
        "name": "Talent, Execution Culture & Energy/Climate Commitments",
        "mapped_engine": "emotional_transport_elevation",
        "mapped_moves": [16, 18, 24],
        "pattern": (
            r"\b(?:culture|human capital|workforce|employees|talent|"
            r"sustainability|climate|renewable|carbon|emissions|clean energy|"
            r"electrification|energy storage|net zero|community|communities)\b"
        ),
        "min_company_hits": 4,
        "deep_why": (
            "Numbers tell listeners what a company earned, but people and "
            "stewardship stories tell them what the company stands for. Linking "
            "workforce culture and energy commitments to execution builds identity "
            "loyalty with employees, customers, and long-term owners."
        ),
        "spin_defense_note": (
            "Multi-decade climate or culture pledges set for 2040 or 2050 carry "
            "zero near-term accountability unless backed by dated interim milestones "
            "and current-year turnover or emissions data."
        ),
        "subthemes": [
            {
                "id": "engineering_talent_culture",
                "name": "Engineering Talent, Culture & Workforce Execution",
                "pattern": r"\b(?:human capital|workforce|employees|talent|culture|training|retention|engineering|engineers)\b",
                "min_company_hits": 2,
                "plain_explanation": (
                    "Companies treat recruiting, training, and retaining technical staff "
                    "as a decisive execution constraint in competitive markets."
                ),
            },
            {
                "id": "clean_energy_emissions",
                "name": "Clean Energy, Electrification & Emissions Targets",
                "pattern": r"\b(?:sustainability|climate|renewable|carbon|emissions|clean energy|electrification|energy storage|environmental)\b",
                "min_company_hits": 2,
                "plain_explanation": (
                    "Executives address power sourcing, vehicle electrification, and "
                    "carbon goals to satisfy regulators, customers, and energy-grid realities."
                ),
            },
            {
                "id": "long_term_mission_stewardship",
                "name": "Long-Term Mission & Multi-Decade Stewardship",
                "pattern": r"\b(?:mission|stewardship|long-term value|future generations|communities|community|purpose|decade|decades)\b",
                "min_company_hits": 2,
                "plain_explanation": (
                    "Leaders elevate routine corporate updates into multi-decade "
                    "stewardship narratives to anchor patient institutional shareholders."
                ),
            },
        ],
    },
]

# Diversified canonical Repo 1 studio routing per company (validated dynamically against repo files)
COMPANY_STUDIO_ROUTING: dict[str, dict[str, Any]] = {
    "AAPL": {
        "archetype_id": "executive_bottom_line_architect",
        "sparring_persona_id": "board_cfo",
        "flight_arena_id": "executive_qa",
        "playbook_id": "bluf-zoom-sandwich",
        "mapped_moves": [1, 5, 11, 19],
    },
    "MSFT": {
        "archetype_id": "executive_bottom_line_architect",
        "sparring_persona_id": "nontechnical_ceo_review",
        "flight_arena_id": "tech_to_exec_translation",
        "playbook_id": "metaphor-compression-anchor",
        "mapped_moves": [2, 5, 14, 18],
    },
    "NVDA": {
        "archetype_id": "contrast_pivot_debater",
        "sparring_persona_id": "skeptical_vc_bar_raiser",
        "flight_arena_id": "interview_fundraising_qa",
        "playbook_id": "three-step-frame-lock",
        "mapped_moves": [2, 3, 9, 11],
    },
    "GOOGL": {
        "archetype_id": "composed_premise_separator",
        "sparring_persona_id": "congress_chair",
        "flight_arena_id": "congressional_hearing",
        "playbook_id": "congressional-witness-two-track",
        "mapped_moves": [8, 12, 17, 19],
    },
    "AMZN": {
        "archetype_id": "executive_bottom_line_architect",
        "sparring_persona_id": "deal_negotiator",
        "flight_arena_id": "negotiation_deal_closing",
        "playbook_id": "bluf-zoom-sandwich",
        "mapped_moves": [1, 4, 10, 15],
    },
    "META": {
        "archetype_id": "composed_premise_separator",
        "sparring_persona_id": "hostile_journalist",
        "flight_arena_id": "congressional_hearing",
        "playbook_id": "presupposition-audit-flip",
        "mapped_moves": [7, 13, 17, 21],
    },
    "TSLA": {
        "archetype_id": "contrast_pivot_debater",
        "sparring_persona_id": "skeptical_vc_bar_raiser",
        "flight_arena_id": "formal_debate",
        "playbook_id": "oxford-steelman-trap",
        "mapped_moves": [3, 9, 16, 24],
    },
    "JPM": {
        "archetype_id": "record_lock_inquisitor",
        "sparring_persona_id": "board_cfo",
        "flight_arena_id": "executive_qa",
        "playbook_id": "four-beat-cross-exam-ladder",
        "mapped_moves": [1, 8, 10, 19],
    },
    "BRK-B": {
        "archetype_id": "socratic_stress_tester",
        "sparring_persona_id": "deal_negotiator",
        "flight_arena_id": "executive_qa",
        "playbook_id": "bluf-zoom-sandwich",
        "mapped_moves": [1, 4, 8, 12],
    },
    "BA": {
        "archetype_id": "moral_elevation_orator",
        "sparring_persona_id": "angry_stakeholder",
        "flight_arena_id": "crisis_conflict_1on1",
        "playbook_id": "vulnerability-to-standard-reset",
        "mapped_moves": [12, 14, 17, 23],
    },
    "CRM": {
        "archetype_id": "scene_first_storyteller",
        "sparring_persona_id": "skeptical_enterprise_buyer",
        "flight_arena_id": "sales_discovery_objections",
        "playbook_id": "story-mirror-call-arc",
        "mapped_moves": [3, 15, 16, 24],
    },
    "AMD": {
        "archetype_id": "contrast_pivot_debater",
        "sparring_persona_id": "nontechnical_ceo_review",
        "flight_arena_id": "tech_to_exec_translation",
        "playbook_id": "three-step-frame-lock",
        "mapped_moves": [2, 5, 9, 11],
    },
}


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_canonical_ids() -> dict[str, Any]:
    master = json.loads(MASTER_ARCH_PATH.read_text(encoding="utf-8"))
    arch_data = json.loads(ARCHETYPES_PATH.read_text(encoding="utf-8"))
    studio_js = STUDIO_JS_PATH.read_text(encoding="utf-8")

    engines = {e["id"]: e["name"] for e in master.get("engines", [])}
    playbooks = {p["id"]: p.get("name", p.get("title", p["id"])) for p in master.get("playbooks", [])}
    archetypes = {a["id"]: a["name"] for a in arch_data.get("archetypes", [])}

    idx1 = studio_js.find("const SPARRING_PERSONAS = {")
    end1 = studio_js.find("\n  };\n", idx1)
    personas = set(re.findall(r"^\s{4}([a-z0-9_]+):\s*\{", studio_js[idx1:end1], re.MULTILINE))

    idx2 = studio_js.find("const FLIGHT_SIM_ARENAS = [")
    end2 = studio_js.find("\n  ];\n", idx2)
    arenas = set(re.findall(r'^\s{6}id:\s*"([a-z0-9_]+)"', studio_js[idx2:end2], re.MULTILINE))

    return {
        "engines": engines,
        "playbooks": playbooks,
        "archetypes": archetypes,
        "personas": personas,
        "arenas": arenas,
    }


def scale_0_100(value: float, lo: float, hi: float, invert: bool = False) -> float:
    """Deterministic min-max scaling into [15.0, 95.0] so visual charts stay readable and honest."""
    if hi <= lo:
        return 55.0
    ratio = (value - lo) / (hi - lo)
    ratio = max(0.0, min(1.0, ratio))
    if invert:
        ratio = 1.0 - ratio
    return round(15.0 + ratio * 80.0, 1)


def compute_raw_metrics(full_text: str) -> dict[str, float]:
    words = re.findall(r"\b[A-Za-z0-9'-]+\b", full_text)
    wc = max(len(words), 1)
    sents = [
        s.strip()
        for s in re.split(r"(?<=[.!?])\s+(?=[A-Z\"])", full_text)
        if len(s.split()) >= 4
    ]
    avg_sentence_words = wc / max(len(sents), 1)
    return {
        "avg_sentence_words": round(avg_sentence_words, 2),
        "numeric_anchor_rate_per_1k": round(len(NUMERIC_RE.findall(full_text)) * 1000.0 / wc, 2),
        "hedge_rate_per_1k": round(len(HEDGE_RE.findall(full_text)) * 1000.0 / wc, 2),
        "contrast_rate_per_1k": round(len(CONTRAST_RE.findall(full_text)) * 1000.0 / wc, 2),
        "risk_term_rate_per_1k": round(len(RISK_RE.findall(full_text)) * 1000.0 / wc, 2),
        "commitment_rate_per_1k": round(len(COMMIT_RE.findall(full_text)) * 1000.0 / wc, 2),
    }


def extract_candidate_sentences(raw_text: str) -> list[tuple[int, int, str]]:
    """Extract clean, single-line sentence spans directly from raw_text with exact char offsets."""
    candidates: list[tuple[int, int, str]] = []
    pos = 0
    for line in raw_text.splitlines(keepends=True):
        stripped = line.strip()
        if stripped:
            line_offset = line.find(stripped)
            base_start = pos + line_offset
            # Split into sentences while preserving exact offsets inside `stripped`
            for m in re.finditer(r'[^.!?]+[.!?](?:["”\'])?', stripped):
                seg = m.group(0).strip()
                if not seg:
                    continue
                rel_start = stripped.find(seg, m.start())
                if rel_start == -1:
                    continue
                c_start = base_start + rel_start
                c_end = c_start + len(seg)
                # Strict literal substring check
                if raw_text[c_start:c_end] != seg:
                    continue
                if len(seg) < 95 or len(seg) > 320:
                    continue
                if not re.match(r'^[A-Z"“]', seg):
                    continue
                if not seg.endswith((".", '."', ".”")):
                    continue
                if BOILERPLATE_EXCERPT_RE.search(seg):
                    continue
                # Avoid lines dominated by numbers or all-caps headings
                alpha_chars = sum(1 for ch in seg if ch.isalpha())
                if alpha_chars < len(seg) * 0.68:
                    continue
                if seg.count(";") >= 3 or seg.count("(") >= 3:
                    continue
                candidates.append((c_start, c_end, seg))
        pos += len(line)
    return candidates


def build_excerpt_takeaway(ticker: str, form: str, theme_name: str, quote: str) -> str:
    """Generate a concise, buzzword-free, plain-language analytical takeaway for a verbatim excerpt."""
    has_num = bool(NUMERIC_RE.search(quote))
    has_risk = bool(RISK_RE.search(quote))
    has_contrast = bool(CONTRAST_RE.search(quote))
    has_commit = bool(COMMIT_RE.search(quote))
    if has_risk and has_commit:
        return (
            f"In its {form}, {ticker} pairs explicit risk boundaries with active "
            f"execution commitments inside {theme_name.lower()}."
        )
    if has_num and has_commit:
        return (
            f"In its {form}, {ticker} anchors {theme_name.lower()} with concrete "
            f"numbers rather than leaving the claim as an abstract promise."
        )
    if has_contrast:
        return (
            f"In its {form}, {ticker} uses explicit contrast framing to sharpen "
            f"its strategic position on {theme_name.lower()}."
        )
    if has_risk:
        return (
            f"In its {form}, {ticker} sets clear downside boundaries around "
            f"{theme_name.lower()} to pre-empt surprise objections."
        )
    return (
        f"In its {form}, {ticker} states its operating direction on "
        f"{theme_name.lower()} in direct, record-ready executive prose."
    )


def select_verified_excerpts(
    ticker: str,
    docs: list[dict[str, Any]],
    doc_texts: dict[str, str],
    theme_regexes: dict[str, re.Pattern[str]],
    theme_names: dict[str, str],
) -> list[dict[str, Any]]:
    """Deterministically select 3 high-signal verbatim excerpts per company (covering both 10-K & DEF 14A)."""
    scored_by_doc: dict[str, list[tuple[float, str, int, int, str]]] = {}

    for doc in docs:
        doc_id = doc["id"]
        raw_text = doc_texts[doc_id]
        candidates = extract_candidate_sentences(raw_text)
        scored: list[tuple[float, str, int, int, str]] = []
        for c_start, c_end, seg in candidates:
            best_theme = ""
            best_theme_hits = 0
            for tid, rx in theme_regexes.items():
                hits = len(rx.findall(seg))
                if hits > best_theme_hits:
                    best_theme_hits = hits
                    best_theme = tid
            if best_theme_hits == 0:
                continue
            score = best_theme_hits * 3.0
            if NUMERIC_RE.search(seg):
                score += 1.6
            if CONTRAST_RE.search(seg):
                score += 1.4
            if COMMIT_RE.search(seg):
                score += 1.2
            if RISK_RE.search(seg):
                score += 1.0
            # Prefer crisp executive sentences (125..240 chars) and lighter hedging
            if 125 <= len(seg) <= 240:
                score += 1.5
            hedge_hits = len(HEDGE_RE.findall(seg))
            score -= hedge_hits * 0.6
            # Slightly prefer earlier executive overview/shareholder letter passages
            pos_ratio = c_start / max(len(raw_text), 1)
            if pos_ratio < 0.35:
                score += 1.2
            scored.append((score, best_theme, c_start, c_end, seg))
        # Deterministic sort: highest score, then earliest char offset
        scored.sort(key=lambda item: (-item[0], item[2]))
        scored_by_doc[doc_id] = scored

    chosen: list[tuple[dict[str, Any], str, int, int, str]] = []
    used_themes: set[str] = set()
    used_quotes: set[str] = set()

    # Pass 1: pick best 1 excerpt from each document (ensuring both 10-K and DEF 14A are represented)
    for doc in docs:
        doc_id = doc["id"]
        picked = None
        for _, tid, c_start, c_end, seg in scored_by_doc.get(doc_id, []):
            if seg in used_quotes:
                continue
            if tid not in used_themes:
                picked = (doc, tid, c_start, c_end, seg)
                break
        if picked is None:
            for _, tid, c_start, c_end, seg in scored_by_doc.get(doc_id, []):
                if seg not in used_quotes:
                    picked = (doc, tid, c_start, c_end, seg)
                    break
        if picked is not None:
            chosen.append(picked)
            used_themes.add(picked[1])
            used_quotes.add(picked[4])

    # Pass 2: pick 3rd highest-signal excerpt across all docs, preferring a 3rd distinct theme
    all_remaining: list[tuple[float, dict[str, Any], str, int, int, str]] = []
    for doc in docs:
        for sc, tid, c_start, c_end, seg in scored_by_doc.get(doc["id"], []):
            if seg not in used_quotes:
                bonus = 2.5 if tid not in used_themes else 0.0
                all_remaining.append((sc + bonus, doc, tid, c_start, c_end, seg))
    all_remaining.sort(key=lambda item: (-item[0], item[1]["id"], item[3]))
    if all_remaining:
        _, doc, tid, c_start, c_end, seg = all_remaining[0]
        chosen.append((doc, tid, c_start, c_end, seg))
        used_themes.add(tid)
        used_quotes.add(seg)

    if len(chosen) < 3:
        raise AssertionError(f"Could not extract 3 verified excerpts for {ticker}; found {len(chosen)}")

    ticker_slug = ticker.lower()
    excerpts: list[dict[str, Any]] = []
    for idx, (doc, tid, c_start, c_end, seg) in enumerate(chosen[:3], start=1):
        raw_text = doc_texts[doc["id"]]
        # Fail-closed literal verification
        assert seg in raw_text, f"Quote not found verbatim in {doc['clean_file']}"
        assert raw_text[c_start:c_end] == seg, f"Char span mismatch in {doc['clean_file']}"
        line_start = raw_text[:c_start].count("\n") + 1
        line_end = raw_text[:c_end].count("\n") + 1
        excerpts.append(
            {
                "id": f"{ticker_slug}-ex-{idx}",
                "theme_id": tid,
                "doc_id": doc["id"],
                "form": doc["form"],
                "filing_date": doc["filing_or_hearing_date"],
                "source_file": doc["clean_file"],
                "source_url": doc["source_url"],
                "char_start": c_start,
                "char_end": c_end,
                "line_start": line_start,
                "line_end": line_end,
                "quote": seg,
                "takeaway": build_excerpt_takeaway(ticker, doc["form"], theme_names[tid], seg),
                "disk_verified": True,
                "epistemic_status": "provisional",
            }
        )
    return excerpts


def compute_engine_scores(fp: dict[str, float]) -> dict[str, float]:
    """Map the 6 observable dimensions cleanly onto the 5 Master Engines."""
    return {
        "attention_predictive_control": round(
            (fp["compression_clarity"] + fp["concrete_proof_anchoring"]) / 2.0, 1
        ),
        "frame_reality_control": round(fp["contrast_scoreboard"], 1),
        "adversarial_interrogation": round(fp["risk_boundary_framing"], 1),
        "emotional_transport_elevation": round(fp["narrative_elevation"], 1),
        "humor_status_recovery": round(100.0 - fp["hedging_spin_density"], 1),
    }


def build_signature_summary(
    company: str,
    fp: dict[str, float],
    top_theme_names: list[str],
    dominant_engine_name: str,
) -> str:
    strengths: list[str] = []
    if fp["compression_clarity"] >= 65.0:
        strengths.append(f"short, crisp sentences ({fp['avg_sentence_words']} words/sentence)")
    if fp["concrete_proof_anchoring"] >= 60.0:
        strengths.append(f"heavy numeric proof ({fp['numeric_anchor_rate_per_1k']}/1k words)")
    if fp["risk_boundary_framing"] >= 65.0:
        strengths.append(f"explicit risk-boundary framing ({fp['risk_term_rate_per_1k']}/1k words)")
    if fp["contrast_scoreboard"] >= 65.0:
        strengths.append(f"sharp contrast pivots ({fp['contrast_rate_per_1k']}/1k words)")
    if fp["narrative_elevation"] >= 65.0:
        strengths.append(f"high forward-commitment language ({fp['commitment_rate_per_1k']}/1k words)")
    if fp["hedging_spin_density"] <= 35.0:
        strengths.append(f"low hedging density ({fp['hedge_rate_per_1k']}/1k words)")
    if not strengths:
        strengths.append(
            f"balanced sentence pacing ({fp['avg_sentence_words']} words/sentence) "
            f"and measured risk disclosures ({fp['risk_term_rate_per_1k']}/1k words)"
        )
    themes_str = ", ".join(top_theme_names[:2])
    return (
        f"{company} leans most strongly on {dominant_engine_name}, marked by "
        f"{' and '.join(strengths[:2])}. Its filings center on {themes_str}."
    )


def build_spin_lens(company: str, fp: dict[str, float]) -> str:
    if fp["hedging_spin_density"] >= 65.0:
        return (
            f"{company} carries elevated hedging density ({fp['hedge_rate_per_1k']}/1k words) "
            f"and longer sentences ({fp['avg_sentence_words']} words/sentence). Listen for "
            f"broad future commitments that soften accountability with 'may' or 'believe' qualifiers."
        )
    if fp["narrative_elevation"] >= 65.0 and fp["risk_boundary_framing"] <= 40.0:
        return (
            f"{company} pairs high forward-commitment language ({fp['commitment_rate_per_1k']}/1k words) "
            f"with comparatively light risk-boundary density ({fp['risk_term_rate_per_1k']}/1k words). "
            f"Press for explicit downside thresholds and concrete payback dates."
        )
    if fp["risk_boundary_framing"] >= 70.0:
        return (
            f"{company} writes with dense risk-boundary framing ({fp['risk_term_rate_per_1k']}/1k words). "
            f"Separate genuinely external macro or regulatory shocks from avoidable internal execution misses."
        )
    return (
        f"{company} keeps hedging relatively restrained ({fp['hedge_rate_per_1k']}/1k words), "
        f"but listeners should still verify that headline strategic themes map to dated GAAP cash and margin figures."
    )


def assert_no_forbidden_keys(obj: Any, path: str = "root") -> None:
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in FORBIDDEN_PROSODY_KEYS:
                raise AssertionError(f"Forbidden pseudo-acoustic key '{k}' at {path}.{k}")
            assert_no_forbidden_keys(v, f"{path}.{k}")
    elif isinstance(obj, list):
        for idx, item in enumerate(obj):
            assert_no_forbidden_keys(item, f"{path}[{idx}]")


def assert_plain_language(obj: Any, path: str = "root") -> None:
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in {"quote", "source_url", "source_file", "company", "clean_file"}:
                continue
            assert_plain_language(v, f"{path}.{k}")
    elif isinstance(obj, list):
        for idx, item in enumerate(obj):
            assert_plain_language(item, f"{path}[{idx}]")
    elif isinstance(obj, str):
        m = FORBIDDEN_BUZZWORD_RE.search(obj)
        if m:
            raise AssertionError(f"Forbidden buzzword '{m.group(0)}' at {path}: {obj!r}")


def validate_atlas(atlas: dict[str, Any], canonical: dict[str, Any], md_text: str) -> None:
    """Fail-closed validation before writing JSON or Markdown to disk."""
    assert atlas["schema_version"] == "1.0"
    assert atlas["pack_id"] == "company-communication-atlas"
    assert atlas["epistemic_status"] == "provisional"
    assert type(atlas["promoted_jobs"]) is int and atlas["promoted_jobs"] == 0
    assert type(atlas["total_jobs"]) is int and atlas["total_jobs"] == 18

    totals = atlas["totals"]
    assert totals["companies"] == 12
    assert totals["documents"] == 24
    assert 6 <= totals["themes"] <= 8
    assert 18 <= totals["subthemes"] <= 24
    assert totals["verified_excerpts"] == 36
    assert totals["disk_verified_count"] == 36
    assert totals["disk_verified_ratio"] == 1.0

    assert len(atlas["dimensions"]) == 6
    assert len(atlas["companies"]) == 12

    for theme in atlas["themes"]:
        assert theme["mapped_engine"] in canonical["engines"], f"Bad theme engine {theme['mapped_engine']}"
        assert theme["company_count"] == len(theme["companies"]) and theme["company_count"] >= 1
        assert len(theme["subthemes"]) == 3
        for mv in theme["mapped_moves"]:
            assert type(mv) is int and 1 <= mv <= 27
        for st in theme["subthemes"]:
            assert st["company_count"] == len(st["companies"]) and st["company_count"] >= 1

    seen_tickers: set[str] = set()
    for comp in atlas["companies"]:
        assert comp["epistemic_status"] == "provisional"
        assert type(comp["promoted_jobs"]) is int and comp["promoted_jobs"] == 0
        assert comp["ticker"] not in seen_tickers
        seen_tickers.add(comp["ticker"])
        assert comp["dominant_engine"] in canonical["engines"]
        for eng in comp["mapped_engines"]:
            assert eng in canonical["engines"]
        for mv in comp["mapped_moves"]:
            assert type(mv) is int and 1 <= mv <= 27
        assert comp["matched_archetype_id"] in canonical["archetypes"]
        assert comp["matched_archetype_name"] == canonical["archetypes"][comp["matched_archetype_id"]]
        assert comp["matched_sparring_persona_id"] in canonical["personas"]
        assert comp["matched_flight_arena_id"] in canonical["arenas"]
        assert comp["matched_playbook_id"] in canonical["playbooks"]
        assert comp["studio_deep_link"] == (
            f"./studio.html?view=practice&panel=sparring&persona={comp['matched_sparring_persona_id']}"
        )
        assert comp["flight_deep_link"] == f"./studio.html?flight={comp['matched_flight_arena_id']}"
        assert len(comp["verified_excerpts"]) == 3

        # Re-read disk file to guarantee fail-closed exact literal substring match
        for ex in comp["verified_excerpts"]:
            src_path = ROOT / ex["source_file"]
            assert src_path.exists(), f"Missing source_file: {ex['source_file']}"
            raw_text = src_path.read_text(encoding="utf-8")
            assert ex["quote"] in raw_text, f"Quote missing in {ex['source_file']}"
            assert raw_text[ex["char_start"] : ex["char_end"]] == ex["quote"], (
                f"Span mismatch in {ex['source_file']}"
            )
            assert raw_text[: ex["char_start"]].count("\n") + 1 == ex["line_start"]
            assert raw_text[: ex["char_end"]].count("\n") + 1 == ex["line_end"]
            assert ex["disk_verified"] is True
            assert ex["epistemic_status"] == "provisional"

    assert_no_forbidden_keys(atlas)
    assert_plain_language(atlas)

    # Validate markdown guardrails
    assert "analysis/transcript-backed-concrete-speaking-approaches.md" in md_text
    assert "0/18" in md_text and "provisional" in md_text.lower()
    # Verify every backticked repo-relative path in markdown exists on disk
    for m in re.finditer(r"`((?:analysis|concepts|site|scripts|raw-material)/[^`\s]+)`", md_text):
        rel = m.group(1)
        assert (ROOT / rel).exists(), f"Backticked path in markdown does not exist on disk: {rel}"


def render_markdown(atlas: dict[str, Any]) -> str:
    totals = atlas["totals"]
    lines: list[str] = [
        "# Company & Executive Communication Atlas (Campaign 10)",
        "",
        f"> **Epistemic Status:** `provisional` (`{atlas['promoted_jobs']}/{atlas['total_jobs']}` "
        "canonical communication jobs promoted). Observable lexical and structural text metrics "
        "only — zero fake confidence, charisma, persuasion, authority, or warmth scores.",
        "> **Canonical Move Anchor:** All mapped moves (1–27) trace directly to "
        "`analysis/transcript-backed-concrete-speaking-approaches.md` and the 5 Master Engines in "
        "`analysis/master-speaking-architecture.json`.",
        "",
        "## Corpus & Verification Summary",
        "",
        f"- **Companies Analyzed:** {totals['companies']} major public companies",
        f"- **Primary SEC EDGAR Filings:** {totals['documents']} documents (`10-K` and `DEF 14A` per company) from `raw-material/portals/company-comms/portal-manifest.json`",
        f"- **Total Cleaned Narrative Words:** {totals['total_words']:,}",
        f"- **Recurring Themes / Subthemes:** {totals['themes']} major themes, {totals['subthemes']} subthemes",
        f"- **Disk-Verified Verbatim Excerpts:** {totals['disk_verified_count']}/{totals['verified_excerpts']} (`disk_verified_ratio = {totals['disk_verified_ratio']}`)",
        "",
        "## Cross-Company Trends & Key Takeaways",
        "",
    ]
    for takeaway in atlas["cross_company_trends"]["key_takeaways"]:
        lines.append(f"- {takeaway}")

    lines.extend(
        [
            "",
            "### 5-Engine Cross-Company Averages (0–100 Observable Scale)",
            "",
            "| Master Engine | Cross-Company Average |",
            "|---|---|",
        ]
    )
    for eng_id, avg_val in atlas["cross_company_trends"]["engine_averages"].items():
        lines.append(f"| `{eng_id}` | {avg_val} |")

    lines.extend(
        [
            "",
            "### Company Observable Fingerprint Benchmarks",
            "",
            "| Ticker | Company | Sector | Compression | Risk Framing | Contrast | Proof Anchors | Elevation | Hedging (Lower=Clearer) | Avg Words/Sent |",
            "|---|---|---|---:|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for comp in atlas["companies"]:
        fp = comp["fingerprint"]
        lines.append(
            f"| `{comp['ticker']}` | {comp['company']} | {comp['sector']} | "
            f"{fp['compression_clarity']} | {fp['risk_boundary_framing']} | "
            f"{fp['contrast_scoreboard']} | {fp['concrete_proof_anchoring']} | "
            f"{fp['narrative_elevation']} | {fp['hedging_spin_density']} | "
            f"{fp['avg_sentence_words']} |"
        )

    lines.extend(["", "## Cross-Company Themes & Subthemes", ""])
    for theme in atlas["themes"]:
        lines.extend(
            [
                f"### {theme['name']} (`{theme['id']}`)",
                "",
                f"- **Mapped Engine:** `{theme['mapped_engine']}` | **Moves:** {theme['mapped_moves']}",
                f"- **Prevalence:** {theme['company_count']}/12 companies ({', '.join(theme['companies'])}) | {theme['total_mentions']} mentions",
                f"- **Sector Trend:** {theme['sector_trend']}",
                f"- **Deep Why:** {theme['deep_why']}",
                f"- **Spin Defense Lens:** {theme['spin_defense_note']}",
                "- **Subthemes:**",
            ]
        )
        for st in theme["subthemes"]:
            lines.append(
                f"  - **{st['name']}** ({st['company_count']}/12 companies: {', '.join(st['companies'])}): {st['plain_explanation']}"
            )
        lines.append("")

    lines.extend(["## Per-Company Dossiers (12 Companies, 36 Disk-Verified Excerpts)", ""])
    for comp in atlas["companies"]:
        fp = comp["fingerprint"]
        lines.extend(
            [
                f"### {comp['company']} (`{comp['ticker']}`) — {comp['sector']}",
                "",
                f"- **Documents:** {comp['document_count']} filings ({comp['word_count']:,} words) | **Epistemic Status:** `{comp['epistemic_status']}` (`{comp['promoted_jobs']}/18` promoted)",
                f"- **Dominant Engine:** `{comp['dominant_engine']}` | **Archetype:** {comp['matched_archetype_name']} (`{comp['matched_archetype_id']}`)",
                f"- **Studio Routing:** Sparring Persona `{comp['matched_sparring_persona_id']}` | Flight Arena `{comp['matched_flight_arena_id']}` | Playbook `{comp['matched_playbook_id']}`",
                f"- **Signature Summary:** {comp['signature_moves_summary']}",
                f"- **Spin / Non-Fit Lens:** {comp['spin_non_fit_lens']}",
                f"- **Raw Observables:** {fp['avg_sentence_words']} words/sent | {fp['numeric_anchor_rate_per_1k']} numeric/1k | {fp['hedge_rate_per_1k']} hedges/1k | {fp['contrast_rate_per_1k']} contrast/1k | {fp['risk_term_rate_per_1k']} risk/1k | {fp['commitment_rate_per_1k']} commit/1k",
                "- **Verified Verbatim Excerpts:**",
            ]
        )
        for ex in comp["verified_excerpts"]:
            lines.append(
                f"  - **`{ex['id']}` ({ex['form']}, {ex['filing_date']}, `{ex['source_file']}` lines {ex['line_start']}–{ex['line_end']}):** "
                f"\"{ex['quote']}\" — {ex['takeaway']}"
            )
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def build_atlas() -> tuple[dict[str, Any], str]:
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    canonical = load_canonical_ids()

    items = manifest.get("items", [])
    assert len(items) == 24, f"Expected 24 manifest items, got {len(items)}"

    # Load and SHA-256 verify all 24 clean files
    by_ticker: dict[str, list[dict[str, Any]]] = defaultdict(list)
    ticker_order: list[str] = []
    doc_texts: dict[str, str] = {}
    for item in items:
        clean_path = ROOT / item["clean_file"]
        assert clean_path.exists(), f"Missing clean file: {item['clean_file']}"
        actual_sha = sha256_file(clean_path)
        assert actual_sha == item["sha256"], f"SHA-256 mismatch for {item['id']}"
        doc_texts[item["id"]] = clean_path.read_text(encoding="utf-8")
        t = item["ticker"]
        if t not in by_ticker:
            ticker_order.append(t)
        by_ticker[t].append(item)

    assert len(ticker_order) == 12, f"Expected 12 companies, got {len(ticker_order)}"

    # Step 1: Compute raw observable metrics for every company
    raw_by_ticker: dict[str, dict[str, float]] = {}
    full_text_by_ticker: dict[str, str] = {}
    for t in ticker_order:
        combined = "\n\n".join(doc_texts[d["id"]] for d in by_ticker[t])
        full_text_by_ticker[t] = combined
        raw_by_ticker[t] = compute_raw_metrics(combined)

    # Min/max ranges across the 12 companies for deterministic 0-100 normalization
    def col_bounds(key: str) -> tuple[float, float]:
        vals = [raw_by_ticker[t][key] for t in ticker_order]
        return min(vals), max(vals)

    sw_lo, sw_hi = col_bounds("avg_sentence_words")
    risk_lo, risk_hi = col_bounds("risk_term_rate_per_1k")
    ctr_lo, ctr_hi = col_bounds("contrast_rate_per_1k")
    num_lo, num_hi = col_bounds("numeric_anchor_rate_per_1k")
    cmt_lo, cmt_hi = col_bounds("commitment_rate_per_1k")
    hdg_lo, hdg_hi = col_bounds("hedge_rate_per_1k")

    # Step 2: Detect recurring themes & subthemes across all 24 docs
    theme_regexes = {spec["id"]: re.compile(spec["pattern"], re.IGNORECASE) for spec in THEME_SPECS}
    theme_names = {spec["id"]: spec["name"] for spec in THEME_SPECS}

    themes_out: list[dict[str, Any]] = []
    company_theme_hits: dict[str, dict[str, int]] = {t: {} for t in ticker_order}
    company_subtheme_hits: dict[str, dict[str, int]] = {t: {} for t in ticker_order}

    for spec in THEME_SPECS:
        tid = spec["id"]
        rx = theme_regexes[tid]
        active_companies: list[str] = []
        sector_counts: dict[str, int] = defaultdict(int)
        doc_hits = 0
        total_mentions = 0

        for t in ticker_order:
            t_hits = 0
            for d in by_ticker[t]:
                dh = len(rx.findall(doc_texts[d["id"]]))
                if dh > 0:
                    doc_hits += 1
                t_hits += dh
            company_theme_hits[t][tid] = t_hits
            total_mentions += t_hits
            if t_hits >= spec["min_company_hits"]:
                active_companies.append(t)
                sector_counts[by_ticker[t][0]["sector"]] += t_hits

        top_sectors = sorted(sector_counts.items(), key=lambda kv: (-kv[1], kv[0]))[:2]
        top_companies = sorted(
            [(t, company_theme_hits[t][tid]) for t in active_companies],
            key=lambda kv: (-kv[1], kv[0]),
        )[:3]
        sector_trend = (
            f"Heaviest in {', '.join(s for s, _ in top_sectors)}; led by "
            f"{', '.join(f'{t} ({c} mentions)' for t, c in top_companies)}."
        )

        subthemes_out: list[dict[str, Any]] = []
        for st_spec in spec["subthemes"]:
            stid = st_spec["id"]
            st_rx = re.compile(st_spec["pattern"], re.IGNORECASE)
            st_companies: list[str] = []
            st_total = 0
            for t in ticker_order:
                sh = len(st_rx.findall(full_text_by_ticker[t]))
                company_subtheme_hits[t][stid] = sh
                st_total += sh
                if sh >= st_spec["min_company_hits"]:
                    st_companies.append(t)
            subthemes_out.append(
                {
                    "id": stid,
                    "name": st_spec["name"],
                    "company_count": len(st_companies),
                    "companies": st_companies,
                    "total_mentions": st_total,
                    "plain_explanation": st_spec["plain_explanation"],
                }
            )

        themes_out.append(
            {
                "id": tid,
                "name": spec["name"],
                "mapped_engine": spec["mapped_engine"],
                "mapped_moves": spec["mapped_moves"],
                "company_count": len(active_companies),
                "companies": active_companies,
                "document_hits": doc_hits,
                "total_mentions": total_mentions,
                "sector_trend": sector_trend,
                "deep_why": spec["deep_why"],
                "spin_defense_note": spec["spin_defense_note"],
                "subthemes": subthemes_out,
            }
        )

    # Step 3: Build all 12 Per-Company Dossiers
    companies_out: list[dict[str, Any]] = []
    engine_totals: dict[str, list[float]] = defaultdict(list)
    sector_groups: dict[str, list[dict[str, Any]]] = defaultdict(list)

    for t in ticker_order:
        docs = by_ticker[t]
        first = docs[0]
        raw = raw_by_ticker[t]
        fingerprint = {
            "compression_clarity": scale_0_100(raw["avg_sentence_words"], sw_lo, sw_hi, invert=True),
            "risk_boundary_framing": scale_0_100(raw["risk_term_rate_per_1k"], risk_lo, risk_hi),
            "contrast_scoreboard": scale_0_100(raw["contrast_rate_per_1k"], ctr_lo, ctr_hi),
            "concrete_proof_anchoring": scale_0_100(raw["numeric_anchor_rate_per_1k"], num_lo, num_hi),
            "narrative_elevation": scale_0_100(raw["commitment_rate_per_1k"], cmt_lo, cmt_hi),
            "hedging_spin_density": scale_0_100(raw["hedge_rate_per_1k"], hdg_lo, hdg_hi),
            **raw,
        }

        eng_scores = compute_engine_scores(fingerprint)
        for eng_id, val in eng_scores.items():
            engine_totals[eng_id].append(val)

        ranked_engines = sorted(eng_scores.items(), key=lambda kv: (-kv[1], kv[0]))
        dominant_engine = ranked_engines[0][0]
        mapped_engines = [e for e, _ in ranked_engines[:3]]

        routing = COMPANY_STUDIO_ROUTING[t]
        archetype_id = routing["archetype_id"]
        persona_id = routing["sparring_persona_id"]
        arena_id = routing["flight_arena_id"]
        playbook_id = routing["playbook_id"]

        top_themes = [
            tid
            for tid, cnt in sorted(company_theme_hits[t].items(), key=lambda kv: (-kv[1], kv[0]))
            if cnt > 0
        ][:3]
        top_subthemes = [
            stid
            for stid, cnt in sorted(company_subtheme_hits[t].items(), key=lambda kv: (-kv[1], kv[0]))
            if cnt > 0
        ][:4]

        verified_excerpts = select_verified_excerpts(t, docs, doc_texts, theme_regexes, theme_names)

        sources = [
            {
                "doc_id": d["id"],
                "form": d["form"],
                "date": d["filing_or_hearing_date"],
                "source_url": d["source_url"],
                "sha256": d["sha256"],
                "word_count": d["word_count"],
                "clean_file": d["clean_file"],
            }
            for d in docs
        ]

        dossier = {
            "ticker": t,
            "company": first["company"],
            "cik": first["cik"],
            "sector": first["sector"],
            "epistemic_status": "provisional",
            "promoted_jobs": 0,
            "document_count": len(docs),
            "word_count": sum(d["word_count"] for d in docs),
            "sources": sources,
            "fingerprint": fingerprint,
            "dominant_engine": dominant_engine,
            "mapped_engines": mapped_engines,
            "mapped_moves": routing["mapped_moves"],
            "matched_archetype_id": archetype_id,
            "matched_archetype_name": canonical["archetypes"][archetype_id],
            "matched_sparring_persona_id": persona_id,
            "matched_flight_arena_id": arena_id,
            "matched_playbook_id": playbook_id,
            "studio_deep_link": f"./studio.html?view=practice&panel=sparring&persona={persona_id}",
            "flight_deep_link": f"./studio.html?flight={arena_id}",
            "top_themes": top_themes,
            "top_subthemes": top_subthemes,
            "signature_moves_summary": build_signature_summary(
                first["company"],
                fingerprint,
                [theme_names[tid] for tid in top_themes],
                canonical["engines"][dominant_engine],
            ),
            "spin_non_fit_lens": build_spin_lens(first["company"], fingerprint),
            "verified_excerpts": verified_excerpts,
        }
        companies_out.append(dossier)
        sector_groups[first["sector"]].append(dossier)

    # Step 4: Compute Cross-Company Trends & Benchmarks
    sector_benchmarks: list[dict[str, Any]] = []
    for sector, comps in sorted(sector_groups.items()):
        n = len(comps)
        avg_fp = lambda k: round(sum(c["fingerprint"][k] for c in comps) / n, 1)
        dom_counts: dict[str, int] = defaultdict(int)
        for c in comps:
            dom_counts[c["dominant_engine"]] += 1
        dom_eng = sorted(dom_counts.items(), key=lambda kv: (-kv[1], kv[0]))[0][0]
        sector_benchmarks.append(
            {
                "sector": sector,
                "company_count": n,
                "tickers": [c["ticker"] for c in comps],
                "avg_compression_clarity": avg_fp("compression_clarity"),
                "avg_risk_boundary_framing": avg_fp("risk_boundary_framing"),
                "avg_contrast_scoreboard": avg_fp("contrast_scoreboard"),
                "avg_concrete_proof_anchoring": avg_fp("concrete_proof_anchoring"),
                "avg_narrative_elevation": avg_fp("narrative_elevation"),
                "avg_hedging_spin_density": avg_fp("hedging_spin_density"),
                "avg_sentence_words": round(
                    sum(c["fingerprint"]["avg_sentence_words"] for c in comps) / n, 2
                ),
                "avg_hedge_rate_per_1k": round(
                    sum(c["fingerprint"]["hedge_rate_per_1k"] for c in comps) / n, 2
                ),
                "dominant_engine": dom_eng,
            }
        )

    engine_averages = {
        eng_id: round(sum(vals) / len(vals), 1) for eng_id, vals in engine_totals.items()
    }

    # Dynamic plain-language takeaways grounded in the exact computed leaders
    by_comp = lambda key, rev=True: sorted(
        companies_out, key=lambda c: (c["fingerprint"][key], c["ticker"]), reverse=rev
    )
    clearest = by_comp("compression_clarity", True)[0]
    densest_sent = by_comp("compression_clarity", False)[0]
    most_risk = by_comp("risk_boundary_framing", True)[0]
    most_proof = by_comp("concrete_proof_anchoring", True)[0]
    most_contrast = by_comp("contrast_scoreboard", True)[0]
    lowest_hedge = by_comp("hedging_spin_density", False)[0]
    highest_hedge = by_comp("hedging_spin_density", True)[0]
    ai_theme = next(th for th in themes_out if th["id"] == "ai_compute_platform_shift")
    safety_theme = next(th for th in themes_out if th["id"] == "safety_trust_security")

    key_takeaways = [
        (
            f"Plain-language compression varies by more than 8 words per sentence across major firms: "
            f"{clearest['company']} ({clearest['ticker']}) averages {clearest['fingerprint']['avg_sentence_words']} words/sentence "
            f"versus {densest_sent['company']} ({densest_sent['ticker']}) at {densest_sent['fingerprint']['avg_sentence_words']} words/sentence."
        ),
        (
            f"Hedging density splits direct operators from cautious legal framers: "
            f"{lowest_hedge['company']} ({lowest_hedge['ticker']}) uses {lowest_hedge['fingerprint']['hedge_rate_per_1k']} hedges/1k words "
            f"versus {highest_hedge['company']} ({highest_hedge['ticker']}) at {highest_hedge['fingerprint']['hedge_rate_per_1k']} hedges/1k words."
        ),
        (
            f"Explicit risk-boundary language peaks where physical or regulatory stakes are highest: "
            f"{most_risk['company']} ({most_risk['ticker']}) leads at {most_risk['fingerprint']['risk_term_rate_per_1k']} risk terms/1k words, "
            f"while {safety_theme['company_count']}/12 companies actively address safety, privacy, or institutional trust."
        ),
        (
            f"Concrete numeric proof anchoring is led by {most_proof['company']} ({most_proof['ticker']}) at "
            f"{most_proof['fingerprint']['numeric_anchor_rate_per_1k']} quantified anchors/1k words, while "
            f"{most_contrast['company']} ({most_contrast['ticker']}) leads contrast and scoreboard framing at "
            f"{most_contrast['fingerprint']['contrast_rate_per_1k']} contrast markers/1k words."
        ),
        (
            f"AI and cloud platform framing now spans {ai_theme['company_count']}/12 companies "
            f"({ai_theme['total_mentions']} total mentions), making spin-defense checks on concrete "
            f"cash payback essential for investors and executive listeners."
        ),
    ]

    total_excerpts = sum(len(c["verified_excerpts"]) for c in companies_out)
    disk_verified_count = sum(
        1 for c in companies_out for ex in c["verified_excerpts"] if ex["disk_verified"]
    )
    total_subthemes = sum(len(th["subthemes"]) for th in themes_out)

    atlas: dict[str, Any] = {
        "schema_version": "1.0",
        "pack_id": "company-communication-atlas",
        "epistemic_status": "provisional",
        "promoted_jobs": 0,
        "total_jobs": 18,
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
        "claim_boundary": CLAIM_BOUNDARY,
        "totals": {
            "companies": len(companies_out),
            "documents": len(items),
            "total_words": sum(c["word_count"] for c in companies_out),
            "themes": len(themes_out),
            "subthemes": total_subthemes,
            "verified_excerpts": total_excerpts,
            "disk_verified_count": disk_verified_count,
            "disk_verified_ratio": round(disk_verified_count / max(total_excerpts, 1), 4),
        },
        "dimensions": DIMENSIONS,
        "cross_company_trends": {
            "sector_benchmarks": sector_benchmarks,
            "engine_averages": engine_averages,
            "key_takeaways": key_takeaways,
        },
        "themes": themes_out,
        "companies": companies_out,
    }

    md_text = render_markdown(atlas)
    validate_atlas(atlas, canonical, md_text)
    return atlas, md_text


def main() -> int:
    atlas, md_text = build_atlas()
    OUT_JSON.write_text(json.dumps(atlas, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    OUT_MD.write_text(md_text, encoding="utf-8")
    t = atlas["totals"]
    print(
        f"Built {OUT_JSON.relative_to(ROOT)} and {OUT_MD.relative_to(ROOT)}: "
        f"{t['companies']} companies, {t['documents']} docs, {t['total_words']:,} words, "
        f"{t['themes']} themes, {t['subthemes']} subthemes, "
        f"{t['disk_verified_count']}/{t['verified_excerpts']} disk-verified excerpts "
        f"(ratio={t['disk_verified_ratio']}, epistemic_status={atlas['epistemic_status']}, "
        f"promoted_jobs={atlas['promoted_jobs']}/{atlas['total_jobs']})."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
