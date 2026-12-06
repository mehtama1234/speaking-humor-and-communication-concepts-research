#!/usr/bin/env python3
"""Ingest real primary-source adversarial & great-speech transcripts from official public portals.

Portals supported (official public APIs / HTML, zero CAPTCHA):
1. Oyez Supreme Court Oral Arguments (api.oyez.org) — speaker-diarized, sub-second timestamped turns
2. GovInfo U.S. Senate / House Hearings (www.govinfo.gov) — speaker-diarized hearing Q&A turns
3. Miller Center Landmark Historical Speeches (millercenter.org) — structured speech paragraphs
4. Commission on Presidential Debates (www.debates.org) — speaker-diarized Presidential & VP formal debates

Outputs under raw-material/portals/<portal-slug>/:
- turns/<id>.json     (uniform list of {turn_index, speaker, start_seconds, end_seconds, text})
- clean/<id>.txt      (clean readable transcript)
- portal-manifest.json (provenance, counts, SHA-256 / source URLs)
"""

from __future__ import annotations

import html as html_lib
import json
import re
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
PORTALS_ROOT = ROOT / "raw-material" / "portals"
UA = {"User-Agent": "Mozilla/5.0 (compatible; SpeakingResearchAtlas/1.0)"}

OYEZ_CASES: list[tuple[str, str]] = [
    # Original 6
    ("2023", "23-719"),   # Trump v. Anderson
    ("2022", "20-1199"),  # Students for Fair Admissions v. Harvard
    ("2022", "21-1333"),  # Gonzalez v. Google
    ("2023", "22-277"),   # Moody v. NetChoice
    ("2023", "22-451"),   # Loper Bright Enterprises v. Raimondo
    ("2022", "21-476"),   # 303 Creative LLC v. Elenis
    # Expanded 19 (total 25 SCOTUS oral arguments)
    ("2024", "23-477"),   # United States v. Skrmetti
    ("2024", "23-852"),   # Bondi v. VanDerStok
    ("2024", "23-753"),   # City and County of San Francisco v. EPA
    ("2024", "23-970"),   # NVIDIA Corporation v. E. Ohman J:or Fonder AB
    ("2024", "23-980"),   # Facebook v. Amalgamated Bank
    ("2024", "22-7466"),  # Glossip v. Oklahoma
    ("2023", "22-448"),   # CFPB v. Community Financial Services Association of America
    ("2023", "22-859"),   # SEC v. Jarkesy
    ("2023", "22-915"),   # United States v. Rahimi
    ("2023", "22-555"),   # NetChoice, LLC v. Paxton
    ("2023", "22-611"),   # Lindke v. Freed
    ("2023", "22-807"),   # Alexander v. South Carolina State Conference of the NAACP
    ("2023", "22-800"),   # Moore v. United States
    ("2022", "21-454"),   # Sackett v. Environmental Protection Agency
    ("2022", "21-869"),   # Andy Warhol Foundation for the Visual Arts, Inc. v. Goldsmith
    ("2022", "21-1271"),  # Moore v. Harper
    ("2022", "21-468"),   # National Pork Producers Council v. Ross
    ("2021", "19-1392"),  # Dobbs v. Jackson Women's Health Organization
    ("2021", "20-843"),   # New York State Rifle & Pistol Association Inc. v. Bruen
]

GOVINFO_HEARINGS: list[str] = [
    # Original 3
    "CHRG-118shrg55135",  # Administration of Upcoming Elections
    "CHRG-118shrg55132",  # Commodity Programs, Credit, and Crop Insurance Part 1
    "CHRG-118shrg55133",  # Commodity Programs, Credit, and Crop Insurance Part 2
    # Wave 1 Expanded 12 (total 15)
    "CHRG-118shrg54719",  # The Cyber Safety Review Board: Expectations, Outcomes, and Enduring Questions
    "CHRG-118shrg54677",  # The Use of Artificial Intelligence at the Library of Congress, GPO, and Smithsonian
    "CHRG-118shrg55395",  # Reforming Federal Records Management to Improve Transparency and Accountability
    "CHRG-118shrg56046",  # Streamlining the Federal Cybersecurity Regulatory Process
    "CHRG-118shrg55278",  # The President's Fiscal Year 2025 Budget Proposal
    "CHRG-118shrg54922",  # The Great Tax Escape: Closing Corporate Loopholes
    "CHRG-118shrg55848",  # Addressing Long COVID: Advancing Research and Improving Patient Care
    "CHRG-118shrg55341",  # Medicare and Medicare Advantage: Challenges and Opportunities
    "CHRG-118shrg54921",  # Investing in the Future: Safeguarding Municipal Bonds from Climate Risk
    "CHRG-118shrg55276",  # No Rights to Speak Of: Economic Harms of Restricting Reproductive Freedom
    "CHRG-118hhrg54769",  # Overseeing the Department of Health and Human Services' Compliance with Congress
    "CHRG-118hhrg54582",  # The Next Generation: Empowering American Nuclear Energy
    # Campaign 2 Expanded 15 (total 30 Congressional oversight hearings)
    "CHRG-118shrg55721",  # Worldwide Threats Assessment 2024
    "CHRG-118shrg56403",  # Risky Research: High-Risk Virus Research Oversight
    "CHRG-118hhrg55455",  # Defending America from CCP Political Warfare, Part I
    "CHRG-118shrg57256",  # Reading the Room: Preparing Workers for AI
    "CHRG-118hhrg54569",  # Immigration Policy Oversight
    "CHRG-118hhrg56071",  # Too Critical to Fail: Software Innovation
    "CHRG-118hhrg56650",  # Countering China on the World Stage
    "CHRG-118hhrg56839",  # Consequences of Soft-on-Crime Policies
    "CHRG-118shrg56441",  # CBO 2024-2034 Economic Outlook
    "CHRG-118shrg56473",  # Status of Social Security
    "CHRG-118shrg57701",  # FY25 State Dept Budget & Diplomacy
    "CHRG-118hhrg56520",  # PHA Oversight & Mismanagement
    "CHRG-118hhrg59635",  # TSA & U.S. Adversaries
    "CHRG-118hhrg62995",  # Eliminating U.S. Aid to Terrorists
    "CHRG-118shrg57203",  # Toxic Substances Control Act Oversight
]

MILLER_SPEECHES: list[tuple[str, str, str]] = [
    # Original 15
    ("washington-1796-farewell", "George Washington", "https://millercenter.org/the-presidency/presidential-speeches/september-19-1796-farewell-address"),
    ("lincoln-1863-gettysburg", "Abraham Lincoln", "https://millercenter.org/the-presidency/presidential-speeches/november-19-1863-gettysburg-address"),
    ("lincoln-1865-second-inaugural", "Abraham Lincoln", "https://millercenter.org/the-presidency/presidential-speeches/march-4-1865-second-inaugural-address"),
    ("fdr-1933-first-inaugural", "Franklin D. Roosevelt", "https://millercenter.org/the-presidency/presidential-speeches/march-4-1933-first-inaugural-address"),
    ("fdr-1941-four-freedoms", "Franklin D. Roosevelt", "https://millercenter.org/the-presidency/presidential-speeches/january-6-1941-state-union-four-freedoms"),
    ("fdr-1941-pearl-harbor", "Franklin D. Roosevelt", "https://millercenter.org/the-presidency/presidential-speeches/december-8-1941-address-congress-requesting-declaration-war"),
    ("truman-1947-truman-doctrine", "Harry S. Truman", "https://millercenter.org/the-presidency/presidential-speeches/march-12-1947-truman-doctrine"),
    ("eisenhower-1961-farewell", "Dwight D. Eisenhower", "https://millercenter.org/the-presidency/presidential-speeches/january-17-1961-farewell-address"),
    ("jfk-1961-inaugural", "John F. Kennedy", "https://millercenter.org/the-presidency/presidential-speeches/january-20-1961-inaugural-address"),
    ("jfk-1962-rice-moon", "John F. Kennedy", "https://millercenter.org/the-presidency/presidential-speeches/september-12-1962-address-space-effort"),
    ("jfk-1962-cuban-missile-crisis", "John F. Kennedy", "https://millercenter.org/the-presidency/presidential-speeches/october-22-1962-address-buildup-arms-cuba"),
    ("jfk-1963-ich-bin-ein-berliner", "John F. Kennedy", "https://millercenter.org/the-presidency/presidential-speeches/june-26-1963-ich-bin-ein-berliner-speech"),
    ("lbj-1965-voting-rights", "Lyndon B. Johnson", "https://millercenter.org/the-presidency/presidential-speeches/march-15-1965-speech-congress-voting-rights"),
    ("reagan-1986-challenger", "Ronald Reagan", "https://millercenter.org/the-presidency/presidential-speeches/january-28-1986-address-space-shuttle-challenger"),
    ("reagan-1987-brandenburg-gate", "Ronald Reagan", "https://millercenter.org/the-presidency/presidential-speeches/june-12-1987-address-brandenburg-gate-berlin-wall"),
    # Campaign 2 Expanded 15 (total 30 landmark presidential speeches)
    ("lincoln-1861-first-inaugural", "Abraham Lincoln", "https://millercenter.org/the-presidency/presidential-speeches/march-4-1861-first-inaugural-address"),
    ("wilson-1917-war-message", "Woodrow Wilson", "https://millercenter.org/the-presidency/presidential-speeches/april-2-1917-address-congress-requesting-declaration-war"),
    ("wilson-1918-fourteen-points", "Woodrow Wilson", "https://millercenter.org/the-presidency/presidential-speeches/january-8-1918-wilsons-fourteen-points"),
    ("fdr-1933-fireside-chat-1", "Franklin D. Roosevelt", "https://millercenter.org/the-presidency/presidential-speeches/march-12-1933-fireside-chat-1-banking-crisis"),
    ("fdr-1940-arsenal-democracy", "Franklin D. Roosevelt", "https://millercenter.org/the-presidency/presidential-speeches/december-29-1940-fireside-chat-16-arsenal-democracy"),
    ("nixon-1952-checkers", "Richard Nixon", "https://millercenter.org/the-presidency/presidential-speeches/september-23-1952-checkers-speech"),
    ("jfk-1963-american-university", "John F. Kennedy", "https://millercenter.org/the-presidency/presidential-speeches/june-10-1963-american-university-commencement"),
    ("jfk-1963-civil-rights", "John F. Kennedy", "https://millercenter.org/the-presidency/presidential-speeches/june-11-1963-address-civil-rights"),
    ("lbj-1964-great-society", "Lyndon B. Johnson", "https://millercenter.org/the-presidency/presidential-speeches/may-22-1964-remarks-university-michigan"),
    ("nixon-1974-resignation", "Richard Nixon", "https://millercenter.org/the-presidency/presidential-speeches/august-8-1974-address-nation-announcing-decision-resign-office"),
    ("carter-1979-crisis-confidence", "Jimmy Carter", "https://millercenter.org/the-presidency/presidential-speeches/july-15-1979-crisis-confidence-speech"),
    ("reagan-1983-evil-empire", "Ronald Reagan", "https://millercenter.org/the-presidency/presidential-speeches/march-8-1983-evil-empire-speech"),
    ("reagan-1984-d-day-40th", "Ronald Reagan", "https://millercenter.org/the-presidency/presidential-speeches/june-6-1984-40th-anniversary-d-day"),
    ("bush-2001-9-11-address", "George W. Bush", "https://millercenter.org/the-presidency/presidential-speeches/september-20-2001-address-us-response-attacks-september-11"),
    ("obama-2015-selma-50th", "Barack Obama", "https://millercenter.org/the-presidency/presidential-speeches/march-7-2015-remarks-50th-anniversary-selma-marches"),
]

CPD_DEBATES: list[tuple[str, str, str]] = [
    ("cpd-2020-presidential-1", "2020 First Presidential Debate (Trump-Biden)", "https://www.debates.org/voter-education/debate-transcripts/september-29-2020-debate-transcript/"),
    ("cpd-2020-vp", "2020 Vice Presidential Debate (Harris-Pence)", "https://www.debates.org/voter-education/debate-transcripts/vice-presidential-debate-at-the-university-of-utah-in-salt-lake-city-utah/"),
    ("cpd-2020-presidential-2", "2020 Second Presidential Debate (Trump-Biden)", "https://www.debates.org/voter-education/debate-transcripts/october-22-2020-debate-transcript/"),
    ("cpd-2016-presidential-1", "2016 First Presidential Debate (Clinton-Trump)", "https://www.debates.org/voter-education/debate-transcripts/september-26-2016-debate-transcript/"),
    ("cpd-2016-vp", "2016 Vice Presidential Debate (Kaine-Pence)", "https://www.debates.org/voter-education/debate-transcripts/october-4-2016-debate-transcript/"),
    ("cpd-2016-presidential-2", "2016 Second Presidential Debate (Clinton-Trump Town Hall)", "https://www.debates.org/voter-education/debate-transcripts/october-9-2016-debate-transcript/"),
    ("cpd-2016-presidential-3", "2016 Third Presidential Debate (Clinton-Trump)", "https://www.debates.org/voter-education/debate-transcripts/october-19-2016-debate-transcript/"),
    ("cpd-2012-presidential-1", "2012 First Presidential Debate (Obama-Romney)", "https://www.debates.org/voter-education/debate-transcripts/october-3-2012-debate-transcript/"),
    ("cpd-2012-vp", "2012 Vice Presidential Debate (Biden-Ryan)", "https://www.debates.org/voter-education/debate-transcripts/october-11-2012-the-biden-romney-vice-presidential-debate/"),
    ("cpd-2012-presidential-2", "2012 Second Presidential Debate (Obama-Romney)", "https://www.debates.org/voter-education/debate-transcripts/october-16-2012-the-second-obama-romney-presidential-debate/"),
    ("cpd-2012-presidential-3", "2012 Third Presidential Debate (Obama-Romney)", "https://www.debates.org/voter-education/debate-transcripts/october-22-2012-the-third-obama-romney-presidential-debate/"),
    ("cpd-2008-presidential-1", "2008 First Presidential Debate (Obama-McCain)", "https://www.debates.org/voter-education/debate-transcripts/2008-debate-transcript/"),
    ("cpd-2008-vp", "2008 Vice Presidential Debate (Biden-Palin)", "https://www.debates.org/voter-education/debate-transcripts/2008-debate-transcript-2/"),
    ("cpd-2008-presidential-2", "2008 Second Presidential Debate (Obama-McCain)", "https://www.debates.org/voter-education/debate-transcripts/october-7-2008-debate-transcrip/"),
    ("cpd-2008-presidential-3", "2008 Third Presidential Debate (Obama-McCain)", "https://www.debates.org/voter-education/debate-transcripts/october-15-2008-debate-transcript/"),
    ("cpd-1980-presidential-2", "1980 Presidential Debate (Carter-Reagan)", "https://www.debates.org/voter-education/debate-transcripts/october-28-1980-debate-transcript/"),
    ("cpd-1980-presidential-1", "1980 Presidential Debate (Reagan-Anderson)", "https://www.debates.org/voter-education/debate-transcripts/september-21-1980-debate-transcript/"),
    ("cpd-1976-presidential-2", "1976 Second Presidential Debate (Ford-Carter)", "https://www.debates.org/voter-education/debate-transcripts/october-6-1976-debate-transcript/"),
    ("cpd-1960-presidential-1", "1960 First Presidential Debate (Kennedy-Nixon)", "https://www.debates.org/voter-education/debate-transcripts/september-26-1960-debate-transcript/"),
    ("cpd-1960-presidential-4", "1960 Fourth Presidential Debate (Kennedy-Nixon)", "https://www.debates.org/voter-education/debate-transcripts/october-21-1960-debate-transcript/"),
]

CPD_HEADER_KEYS = {
    "PARTICIPANTS",
    "MODERATOR",
    "MODERATORS",
    "PANELISTS",
    "PANELIST",
    "SPEAKERS",
    "DATE",
    "LOCATION",
    "SPONSOR",
    "HOST",
    "VENUE",
    "TOPIC",
    "TOPICS",
    "NOTE",
    "TRANSCRIPT",
    "ANNOUNCER",
}


def fetch_text(url: str, timeout: int = 20, retries: int = 3, backoff: float = 0.8) -> str:
    last_exc: Exception | None = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.read().decode("utf-8", errors="ignore")
        except Exception as exc:
            last_exc = exc
            if attempt + 1 < retries:
                time.sleep(backoff * (attempt + 1))
    assert last_exc is not None
    raise last_exc


def clean_ws(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def write_portal_item(
    portal_dir: Path,
    item_id: str,
    title: str,
    source_url: str,
    turns: list[dict[str, Any]],
) -> dict[str, Any]:
    turns_dir = portal_dir / "turns"
    clean_dir = portal_dir / "clean"
    turns_dir.mkdir(parents=True, exist_ok=True)
    clean_dir.mkdir(parents=True, exist_ok=True)

    (turns_dir / f"{item_id}.json").write_text(
        json.dumps(turns, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    clean_lines = [f"{t['speaker']}: {t['text']}" for t in turns if t.get("text")]
    clean_text = "\n\n".join(clean_lines) + "\n"
    (clean_dir / f"{item_id}.txt").write_text(clean_text, encoding="utf-8")

    word_count = sum(len(t["text"].split()) for t in turns)
    speakers = sorted({t["speaker"] for t in turns if t.get("speaker")})
    return {
        "id": item_id,
        "title": title,
        "source_url": source_url,
        "turn_count": len(turns),
        "word_count": word_count,
        "unique_speakers": len(speakers),
        "turns_file": f"turns/{item_id}.json",
        "clean_file": f"clean/{item_id}.txt",
    }


def ingest_oyez() -> dict[str, Any]:
    portal_dir = PORTALS_ROOT / "oyez-scotus"
    portal_dir.mkdir(parents=True, exist_ok=True)
    items: list[dict[str, Any]] = []

    for term, docket in OYEZ_CASES:
        case_url = f"https://api.oyez.org/cases/{term}/{docket}"
        try:
            case = json.loads(fetch_text(case_url))
            oa_list = case.get("oral_argument_audio") or []
            if not oa_list:
                print(f"  [oyez] SKIP {term}/{docket}: no oral_argument_audio", flush=True)
                continue
            oa_url = oa_list[0]["href"]
            oa = json.loads(fetch_text(oa_url))
            sections = (oa.get("transcript") or {}).get("sections") or []
            turns: list[dict[str, Any]] = []
            idx = 0
            for sec in sections:
                for raw_t in sec.get("turns") or []:
                    spk = (raw_t.get("speaker") or {}).get("name") or "Unknown Speaker"
                    blocks = raw_t.get("text_blocks") or []
                    text = clean_ws(" ".join(str(b.get("text", "")) for b in blocks))
                    if not text:
                        continue
                    turns.append(
                        {
                            "turn_index": idx,
                            "speaker": spk,
                            "start_seconds": round(float(raw_t.get("start") or 0.0), 2),
                            "end_seconds": round(float(raw_t.get("stop") or 0.0), 2),
                            "text": text,
                        }
                    )
                    idx += 1
            if not turns:
                print(f"  [oyez] SKIP {term}/{docket}: 0 turns", flush=True)
                continue
            item_id = f"scotus-{term}-{docket}"
            title = f"{case.get('name', docket)} ({oa.get('title', 'Oral Argument')})"
            meta = write_portal_item(portal_dir, item_id, title, oa_url, turns)
            items.append(meta)
            print(
                f"  [oyez] {item_id}: {meta['turn_count']} turns, {meta['word_count']} words ({meta['unique_speakers']} speakers)",
                flush=True,
            )
            time.sleep(0.15)
        except Exception as exc:
            print(f"  [oyez] SKIP {term}/{docket}: {exc}", flush=True)

    manifest = {
        "portal": "oyez-scotus",
        "arena": "courtroom_cross_exam",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "items": items,
    }
    (portal_dir / "portal-manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    return manifest


def parse_govinfo_hearing_turns(raw_html: str) -> tuple[str, list[dict[str, Any]]]:
    title_m = re.search(r"<title[^>]*>(.*?)</title>", raw_html, re.S | re.I)
    title = clean_ws(html_lib.unescape(title_m.group(1))) if title_m else "Congressional Hearing"
    title = title.lstrip("- ").strip()

    pre_m = re.search(r"<pre[^>]*>(.*?)</pre>", raw_html, re.S | re.I)
    body = pre_m.group(1) if pre_m else raw_html
    body = re.sub(r"<[^>]+>", "", body)
    body = html_lib.unescape(body)

    # Match GPO congressional speaker labels like "    Senator Klobuchar. " or "    Mr. Smith of Texas. "
    # Require capitalized name tokens (with optional single hyphen/apostrophe) and exclude '.' so dialogue never bleeds in.
    speaker_re = re.compile(
        r"(?m)^\s{2,10}((?:Chair(?:man|woman|person)?|Senator|Representative|Mr\.|Ms\.|Mrs\.|Dr\.|Secretary|Director|General|Judge|Ambassador)\s+[A-Z][A-Za-z']*(?:-[A-Z][A-Za-z']*)?(?:\s+(?:of\s+[A-Z][A-Za-z']*(?:\s+[A-Z][A-Za-z']*)?|[A-Z][A-Za-z']*(?:-[A-Z][A-Za-z']*)?)){0,2})(?<!\s[A-Z])\.\s+"
    )
    matches = list(speaker_re.finditer(body))
    turns: list[dict[str, Any]] = []
    for i, m in enumerate(matches):
        speaker = clean_ws(m.group(1))
        start_pos = m.end()
        end_pos = matches[i + 1].start() if i + 1 < len(matches) else len(body)
        chunk = body[start_pos:end_pos]
        # Strip page headers / form feeds / bracketed table noise
        chunk = re.sub(r"\[\[Page \d+\]\]", " ", chunk)
        chunk = re.sub(r"\s{3,}", " ", chunk)
        text = clean_ws(chunk)
        # Skip huge prepared written statements (> 1400 words) or empty lines
        words = text.split()
        if len(words) < 4:
            continue
        if len(words) > 900:
            text = " ".join(words[:900]) + " [...]"
        turns.append(
            {
                "turn_index": len(turns),
                "speaker": speaker,
                "start_seconds": None,
                "end_seconds": None,
                "text": text,
            }
        )
    return title, turns


def ingest_govinfo() -> dict[str, Any]:
    portal_dir = PORTALS_ROOT / "govinfo-congress"
    portal_dir.mkdir(parents=True, exist_ok=True)
    items: list[dict[str, Any]] = []

    for pkg_id in GOVINFO_HEARINGS:
        url = f"https://www.govinfo.gov/content/pkg/{pkg_id}/html/{pkg_id}.htm"
        try:
            raw_html = fetch_text(url, timeout=25)
            title, turns = parse_govinfo_hearing_turns(raw_html)
            if not turns:
                print(f"  [govinfo] SKIP {pkg_id}: 0 turns", flush=True)
                continue
            item_id = pkg_id.lower()
            meta = write_portal_item(portal_dir, item_id, title, url, turns)
            items.append(meta)
            print(
                f"  [govinfo] {item_id}: {meta['turn_count']} turns, {meta['word_count']} words ({meta['unique_speakers']} speakers)",
                flush=True,
            )
            time.sleep(0.15)
        except Exception as exc:
            print(f"  [govinfo] SKIP {pkg_id}: {exc}", flush=True)

    manifest = {
        "portal": "govinfo-congress",
        "arena": "congressional_hearing",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "items": items,
    }
    (portal_dir / "portal-manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    return manifest


def parse_miller_speech(raw_html: str, speaker_name: str) -> tuple[str, list[dict[str, Any]]]:
    title_m = re.search(r"<title[^>]*>(.*?)</title>", raw_html, re.S | re.I)
    title = clean_ws(html_lib.unescape(title_m.group(1))).replace(" | Miller Center", "") if title_m else "Historical Speech"

    # Match transcript-inner BEFORE view-transcript so the expandable button wrapper never shadows the body
    sec_m = re.search(r'class="transcript-inner"[^>]*>(.*?)</div>', raw_html, re.S | re.I)
    if not sec_m:
        sec_m = re.search(r'class="view-transcript"[^>]*>(.*?)</div>\s*</div>', raw_html, re.S | re.I)
    block = sec_m.group(1) if sec_m else raw_html
    paras = re.findall(r"<p[^>]*>(.*?)</p>", block, re.S | re.I)
    if len(paras) <= 2:
        source_html = "\n".join(paras) if paras else block
        split_paras = re.split(r"<br\s*/?>", source_html, flags=re.I)
        if len(split_paras) > len(paras):
            paras = split_paras

    turns: list[dict[str, Any]] = []
    for p in paras:
        text = clean_ws(html_lib.unescape(re.sub(r"<[^>]+>", " ", p)))
        if len(text.split()) < 6:
            continue
        if any(skip in text.lower() for skip in ("miller center", "university of virginia", "cookie", "donate", "newsletter")):
            continue
        turns.append(
            {
                "turn_index": len(turns),
                "speaker": speaker_name,
                "start_seconds": None,
                "end_seconds": None,
                "text": text,
            }
        )
    return title, turns


def ingest_miller() -> dict[str, Any]:
    portal_dir = PORTALS_ROOT / "millercenter-speeches"
    portal_dir.mkdir(parents=True, exist_ok=True)
    items: list[dict[str, Any]] = []

    for slug, speaker_name, url in MILLER_SPEECHES:
        try:
            raw_html = fetch_text(url, timeout=20)
            title, turns = parse_miller_speech(raw_html, speaker_name)
            if not turns:
                print(f"  [miller] SKIP {slug}: 0 paragraphs", flush=True)
                continue
            meta = write_portal_item(portal_dir, slug, title, url, turns)
            items.append(meta)
            print(
                f"  [miller] {slug}: {meta['turn_count']} paragraphs, {meta['word_count']} words ({speaker_name})",
                flush=True,
            )
            time.sleep(0.15)
        except Exception as exc:
            print(f"  [miller] SKIP {slug}: {exc}", flush=True)

    manifest = {
        "portal": "millercenter-speeches",
        "arena": "motivational_keynote",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "items": items,
    }
    (portal_dir / "portal-manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    return manifest


def normalize_cpd_speaker(raw_label: str) -> str:
    label = clean_ws(raw_label)
    # Drop trailing outlet/role descriptors after a comma (e.g. "HOWARD K. SMITH, MODERATOR" -> "HOWARD K. SMITH")
    if "," in label:
        head = label.split(",", 1)[0].strip()
        if len(head) >= 3:
            label = head
    # Title-case cleanly while preserving common acronyms/initials
    tokens: list[str] = []
    for tok in label.split():
        if tok in {"U.S.", "VP", "ABC", "NBC", "CBS", "PBS", "CNN", "FOX"}:
            tokens.append(tok)
        elif tok.startswith("MC") and len(tok) > 2 and tok.isalpha():
            tokens.append("Mc" + tok[2:].capitalize())
        elif "-" in tok:
            tokens.append("-".join(part.capitalize() for part in tok.split("-")))
        else:
            tokens.append(tok.capitalize())
    return " ".join(tokens)


def parse_cpd_debate_turns(raw_html: str, fallback_title: str) -> tuple[str, list[dict[str, Any]]]:
    title_m = re.search(r"<title[^>]*>(.*?)</title>", raw_html, re.S | re.I)
    title = (
        clean_ws(html_lib.unescape(title_m.group(1)))
        .replace("CPD: ", "")
        .replace(" | Commission on Presidential Debates", "")
        if title_m
        else fallback_title
    )
    if not title or title.lower() in {"debate transcript", "transcript"}:
        title = fallback_title

    content_m = re.search(r'<div[^>]+id="content-sm"[^>]*>(.*?)</div>', raw_html, re.S | re.I)
    block = content_m.group(1) if content_m else raw_html
    paras = re.findall(r"<p[^>]*>(.*?)</p>", block, re.S | re.I)

    # Match ALLCAPS speaker prefixes (optionally preceded by bracketed markers like "[*] ")
    speaker_re = re.compile(
        r"^(?:\[[^\]]{1,12}\]\s*)?([A-Z][A-Z0-9 .,'&/-]{1,65}):\s*(.*)$"
    )

    turns: list[dict[str, Any]] = []
    current_speaker: str | None = None
    current_chunks: list[str] = []

    def flush_turn() -> None:
        nonlocal current_speaker, current_chunks
        if current_speaker and current_chunks:
            text = clean_ws(" ".join(current_chunks))
            if text:
                turns.append(
                    {
                        "turn_index": len(turns),
                        "speaker": current_speaker,
                        "start_seconds": None,
                        "end_seconds": None,
                        "text": text,
                    }
                )
        current_chunks = []

    for raw_p in paras:
        p_text = clean_ws(html_lib.unescape(re.sub(r"<[^>]+>", " ", raw_p)))
        if not p_text:
            continue
        if p_text.lower().startswith(("return to ", "back to ", "copyright ", "commission on presidential debates")):
            continue
        m = speaker_re.match(p_text)
        if m:
            raw_key = clean_ws(m.group(1))
            rest = clean_ws(m.group(2))
            first_word = raw_key.split()[0].rstrip(".,")
            # Skip metadata header lines (PARTICIPANTS:, MODERATOR:, SPEAKERS:, DATE:, etc.)
            if raw_key in CPD_HEADER_KEYS or first_word in CPD_HEADER_KEYS:
                continue
            # Require at least 2 letters and no lowercase characters in speaker label
            alpha_chars = [ch for ch in raw_key if ch.isalpha()]
            if len(alpha_chars) >= 2 and raw_key == raw_key.upper():
                flush_turn()
                current_speaker = normalize_cpd_speaker(raw_key)
                if rest:
                    current_chunks.append(rest)
                continue
        # Continuation paragraph for the active speaker
        if current_speaker is not None:
            current_chunks.append(p_text)

    flush_turn()
    return fallback_title or title, turns


def ingest_cpd_debates() -> dict[str, Any]:
    portal_dir = PORTALS_ROOT / "cpd-debates"
    portal_dir.mkdir(parents=True, exist_ok=True)
    items: list[dict[str, Any]] = []

    for slug, debate_title, url in CPD_DEBATES:
        try:
            raw_html = fetch_text(url, timeout=25)
            title, turns = parse_cpd_debate_turns(raw_html, debate_title)
            if len(turns) < 20:
                print(f"  [cpd] SKIP {slug}: only {len(turns)} turns", flush=True)
                continue
            meta = write_portal_item(portal_dir, slug, title, url, turns)
            items.append(meta)
            print(
                f"  [cpd] {slug}: {meta['turn_count']} turns, {meta['word_count']} words ({meta['unique_speakers']} speakers)",
                flush=True,
            )
            time.sleep(0.15)
        except Exception as exc:
            print(f"  [cpd] SKIP {slug}: {exc}", flush=True)

    manifest = {
        "portal": "cpd-debates",
        "arena": "formal_debate",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "items": items,
    }
    (portal_dir / "portal-manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    return manifest


def main() -> None:
    print("Ingesting real primary-source adversarial & great-speech corpora...", flush=True)
    oyez = ingest_oyez()
    govinfo = ingest_govinfo()
    miller = ingest_miller()
    cpd = ingest_cpd_debates()
    portals = (oyez, govinfo, miller, cpd)
    total_items = sum(len(p["items"]) for p in portals)
    total_turns = sum(i["turn_count"] for p in portals for i in p["items"])
    total_words = sum(i["word_count"] for p in portals for i in p["items"])
    print(
        f"Done: {total_items} primary-source transcripts, {total_turns} turns/paragraphs, {total_words:,} words.",
        flush=True,
    )


if __name__ == "__main__":
    main()
