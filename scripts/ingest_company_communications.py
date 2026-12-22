#!/usr/bin/env python3
"""Ingest real, verifiable SEC EDGAR primary executive communication filings.

Fetches the latest 10-K (annual report narrative) and DEF 14A (proxy statement /
shareholder letter & governance narrative) for 12 major public companies using
the official SEC EDGAR API (zero CAPTCHA, descriptive User-Agent, polite rate
limiting, deterministic HTML/XBRL cleaning).

Outputs under raw-material/portals/company-comms/:
- clean/<id>.txt         (clean single-line narrative paragraphs separated by \\n\\n)
- docs/<id>.json         (structured provenance metadata + paragraph array)
- portal-manifest.json   (corpus index with exact SHA-256 checksums)
"""

from __future__ import annotations

import argparse
import gzip
import hashlib
import html as html_lib
import json
import re
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
OUTPUT_ROOT = ROOT / "raw-material" / "portals" / "company-comms"
CLEAN_DIR = OUTPUT_ROOT / "clean"
DOCS_DIR = OUTPUT_ROOT / "docs"
MANIFEST_PATH = OUTPUT_ROOT / "portal-manifest.json"

SEC_USER_AGENT = "SpeakingCommunicationResearchAtlas/1.0 (research@speaking-atlas.org)"
REQUEST_DELAY_SECONDS = 0.2
MAX_RETRIES = 4
MIN_PARAGRAPH_WORDS = 20
MAX_PARAGRAPH_WORDS = 550
MAX_NUMERIC_PUNCT_RATIO = 0.35
TARGET_DOC_WORDS = 4600
MAX_DOC_WORDS = 5200
MIN_DOC_WORDS = 1500

COMPANIES: list[dict[str, str]] = [
    {
        "ticker": "AAPL",
        "company": "Apple Inc.",
        "cik": "0000320193",
        "sector": "Consumer Technology & Hardware",
    },
    {
        "ticker": "MSFT",
        "company": "Microsoft Corporation",
        "cik": "0000789019",
        "sector": "Enterprise Software & Cloud",
    },
    {
        "ticker": "NVDA",
        "company": "NVIDIA Corporation",
        "cik": "0001045810",
        "sector": "Semiconductors & AI Infrastructure",
    },
    {
        "ticker": "GOOGL",
        "company": "Alphabet Inc.",
        "cik": "0001652044",
        "sector": "Search, Ads & Cloud",
    },
    {
        "ticker": "AMZN",
        "company": "Amazon.com, Inc.",
        "cik": "0001018724",
        "sector": "E-Commerce & Cloud",
    },
    {
        "ticker": "META",
        "company": "Meta Platforms, Inc.",
        "cik": "0001326801",
        "sector": "Social Platforms & Digital Ads",
    },
    {
        "ticker": "TSLA",
        "company": "Tesla, Inc.",
        "cik": "0001318605",
        "sector": "Automotive & Clean Energy",
    },
    {
        "ticker": "JPM",
        "company": "JPMorgan Chase & Co.",
        "cik": "0000019617",
        "sector": "Banking & Financial Services",
    },
    {
        "ticker": "BRK-B",
        "company": "Berkshire Hathaway Inc.",
        "cik": "0001067983",
        "sector": "Diversified Conglomerate & Insurance",
    },
    {
        "ticker": "BA",
        "company": "The Boeing Company",
        "cik": "0000012927",
        "sector": "Aerospace & Defense",
    },
    {
        "ticker": "CRM",
        "company": "Salesforce, Inc.",
        "cik": "0001108524",
        "sector": "Enterprise SaaS & CRM",
    },
    {
        "ticker": "AMD",
        "company": "Advanced Micro Devices, Inc.",
        "cik": "0000002488",
        "sector": "Semiconductors & Computing",
    },
]

TARGET_FORMS: list[tuple[str, str, str]] = [
    ("10-K", "10k", "sec_10k_narrative"),
    ("DEF 14A", "def14a", "sec_def14a_proxy"),
]

SKIP_SUBTREE_TAGS = {
    "script",
    "style",
    "noscript",
    "svg",
    "head",
    "title",
    "meta",
    "link",
    "ix:header",
    "ix:hidden",
    "ix:resources",
    "ix:references",
    "ix:footnote",
}

SKIP_TAG_PREFIXES = (
    "xbrli:",
    "xbrldi:",
    "link:",
    "xbrl:",
)

BLOCK_TAGS = {
    "p",
    "div",
    "section",
    "article",
    "blockquote",
    "li",
    "h1",
    "h2",
    "h3",
    "h4",
    "h5",
    "h6",
    "tr",
    "td",
    "th",
    "dd",
    "dt",
    "figcaption",
    "header",
    "footer",
    "main",
    "aside",
}

HIDDEN_STYLE_RE = re.compile(
    r"(?:display\s*:\s*none|visibility\s*:\s*hidden)",
    re.IGNORECASE,
)

XBRL_NOISE_RE = re.compile(
    r"\b(?:us-gaap|dei|xbrli|xbrldi|srt|iso4217|ecd|country|currency|stpr|naics|sic):[A-Za-z0-9_.\-]+",
    re.IGNORECASE,
)

URL_RE = re.compile(r"https?://\S+|www\.\S+", re.IGNORECASE)
TAG_RESIDUAL_RE = re.compile(r"<[^>]+>")
WHITESPACE_RE = re.compile(r"[\s\u00a0\u200b\ufeff]+")
TOKEN_RE = re.compile(r"\S+")
ALPHA_WORD_RE = re.compile(r"^[A-Za-z][A-Za-z'\-\u2019]*[.,;:?!\"')]*$")
NUMERIC_OR_PUNCT_TOKEN_RE = re.compile(r"^[\d$%€£¥.,;:+\-()/–—•·*#\[\]\"']+$")

BOILERPLATE_SUBSTRINGS = (
    "indicate by check mark",
    "commission file number",
    "exact name of registrant",
    "securities registered pursuant to section 12",
    "large accelerated filer",
    "non-accelerated filer",
    "smaller reporting company",
    "emerging growth company",
    "i.r.s. employer identification",
    "irs employer identification",
    "pursuant to the requirements of section 13",
    "pursuant to the requirements of the securities exchange act",
    "table of contents",
    "aggregate market value of",
    "documents incorporated by reference",
    "portions of the registrant's proxy statement",
    "portions of the proxy statement for the registrant",
    "depositary shares, each representing",
    "indicate the number of shares outstanding",
    "power of attorney",
    "know all persons by these presents",
    "if an emerging growth company",
    "check mark whether the registrant",
    "filed electronically via edgar",
    "proxy statement pursuant to section 14(a)",
    "notice of annual meeting of shareholders",
    "notice of annual meeting of stockholders",
    "payment of filing fee",
    "check the appropriate box",
    "preliminary proxy statement",
    "definitive proxy statement",
    "definitive additional materials",
    "soliciting material under",
    "no fee required",
    "fee computed on table below",
)


class SecNarrativeParser(HTMLParser):
    """Deterministic stdlib HTML/XBRL parser extracting clean block text."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self._skip_stack: list[str] = []
        self._current_chunks: list[str] = []
        self.blocks: list[str] = []

    def _flush(self) -> None:
        if not self._current_chunks:
            return
        text = "".join(self._current_chunks)
        self._current_chunks.clear()
        cleaned = normalize_text(text)
        if cleaned:
            self.blocks.append(cleaned)

    def _should_skip_tag(self, tag: str, attrs: list[tuple[str, str | None]]) -> bool:
        if tag in SKIP_SUBTREE_TAGS or tag.startswith(SKIP_TAG_PREFIXES):
            return True
        for name, value in attrs:
            if not value:
                continue
            lname = name.lower()
            if lname == "style" and HIDDEN_STYLE_RE.search(value):
                return True
            if lname == "hidden":
                return True
            if lname == "aria-hidden" and value.strip().lower() == "true":
                return True
        return False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        ltag = tag.lower()
        if self._skip_stack:
            self._skip_stack.append(ltag)
            return
        if self._should_skip_tag(ltag, attrs):
            self._skip_stack.append(ltag)
            return
        if ltag in BLOCK_TAGS:
            self._flush()
        elif ltag == "br":
            self._current_chunks.append(" ")

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        ltag = tag.lower()
        if self._skip_stack:
            return
        if ltag in BLOCK_TAGS:
            self._flush()
        elif ltag == "br":
            self._current_chunks.append(" ")

    def handle_endtag(self, tag: str) -> None:
        ltag = tag.lower()
        if self._skip_stack:
            # Pop back to the matching skipped tag if present
            if ltag in self._skip_stack:
                while self._skip_stack:
                    popped = self._skip_stack.pop()
                    if popped == ltag:
                        break
            return
        if ltag in BLOCK_TAGS:
            self._flush()

    def handle_data(self, data: str) -> None:
        if self._skip_stack or not data:
            return
        self._current_chunks.append(data)

    def close(self) -> None:
        super().close()
        self._flush()


def normalize_text(raw: str) -> str:
    """Normalize whitespace, decode entities, and remove control/XBRL artifacts."""
    text = html_lib.unescape(raw)
    text = TAG_RESIDUAL_RE.sub(" ", text)
    text = XBRL_NOISE_RE.sub(" ", text)
    text = text.replace("\u2018", "'").replace("\u2019", "'")
    text = text.replace("\u201c", '"').replace("\u201d", '"')
    text = text.replace("\u2013", "-").replace("\u2014", " - ")
    text = WHITESPACE_RE.sub(" ", text).strip()
    return text


def is_clean_narrative_paragraph(text: str) -> bool:
    """Return True if text is a readable English narrative prose paragraph."""
    if not text or "<" in text or ">" in text:
        return False
    if XBRL_NOISE_RE.search(text):
        return False

    lowered = text.lower()
    for bp in BOILERPLATE_SUBSTRINGS:
        if bp in lowered:
            return False

    # Reject URL-heavy or taxonomy-heavy lines
    if len(URL_RE.findall(text)) >= 2:
        return False

    tokens = TOKEN_RE.findall(text)
    word_count = len(tokens)
    if word_count < MIN_PARAGRAPH_WORDS or word_count > MAX_PARAGRAPH_WORDS:
        return False

    # Reject paragraphs with too many numeric/punctuation tokens
    num_punct_tokens = sum(1 for tok in tokens if NUMERIC_OR_PUNCT_TOKEN_RE.match(tok))
    if (num_punct_tokens / word_count) >= MAX_NUMERIC_PUNCT_RATIO:
        return False

    # Require real English prose: majority alphabetic words and lowercase letters
    alpha_words = sum(1 for tok in tokens if ALPHA_WORD_RE.match(tok))
    if (alpha_words / word_count) < 0.62:
        return False

    # Reject ALL-CAPS legal headers / tables
    letters = [ch for ch in text if ch.isalpha()]
    if not letters:
        return False
    lower_ratio = sum(1 for ch in letters if ch.islower()) / len(letters)
    if lower_ratio < 0.70:
        return False

    # Require sentence-ending punctuation
    if not re.search(r"[.?!][\"')]*$", text) and text.count(".") < 1:
        return False

    # Reject dot-leader table of contents or repeated punctuation artifacts
    if "...." in text or ". . ." in text or "___" in text:
        return False

    return True


def extract_narrative_paragraphs(raw_html: str) -> list[str]:
    """Extract clean, deduplicated narrative paragraphs capped to compact window."""
    # Pre-strip ix:header / ix:hidden / script / style blocks via regex as belt-and-suspenders
    # before feeding into HTMLParser (handles malformed XBRL namespaces safely).
    stripped = re.sub(
        r"<(ix:header|ix:hidden|ix:resources|ix:references|script|style)\b[^>]*>.*?</\1>",
        " ",
        raw_html,
        flags=re.IGNORECASE | re.DOTALL,
    )

    parser = SecNarrativeParser()
    parser.feed(stripped)
    parser.close()

    paragraphs: list[str] = []
    seen: set[str] = set()
    total_words = 0

    for block in parser.blocks:
        if not is_clean_narrative_paragraph(block):
            continue
        dedup_key = block.lower()
        if dedup_key in seen:
            continue
        wc = len(block.split())
        if total_words >= TARGET_DOC_WORDS:
            break
        if total_words + wc > MAX_DOC_WORDS and total_words >= 3500:
            break
        seen.add(dedup_key)
        paragraphs.append(block)
        total_words += wc

    return paragraphs


def sec_fetch_bytes(url: str, delay: float = REQUEST_DELAY_SECONDS) -> tuple[int, bytes]:
    """Fetch URL from SEC EDGAR with descriptive User-Agent, politeness delay, and retries."""
    last_exc: Exception | None = None
    for attempt in range(1, MAX_RETRIES + 1):
        time.sleep(delay)
        req = urllib.request.Request(
            url,
            headers={
                "User-Agent": SEC_USER_AGENT,
                "Accept": "application/json, text/html, application/xhtml+xml, */*",
                "Accept-Encoding": "gzip",
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=45) as resp:
                status = getattr(resp, "status", 200)
                raw = resp.read()
                encoding = (resp.headers.get("Content-Encoding") or "").lower()
                if encoding == "gzip" or raw[:2] == b"\x1f\x8b":
                    raw = gzip.decompress(raw)
                return status, raw
        except urllib.error.HTTPError as exc:
            last_exc = exc
            if exc.code in (429, 500, 502, 503, 504) and attempt < MAX_RETRIES:
                backoff = 1.0 * (2 ** (attempt - 1))
                print(
                    f"  [retry {attempt}/{MAX_RETRIES}] HTTP {exc.code} for {url}; sleeping {backoff:.1f}s",
                    file=sys.stderr,
                )
                time.sleep(backoff)
                continue
            raise
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            last_exc = exc
            if attempt < MAX_RETRIES:
                backoff = 1.0 * (2 ** (attempt - 1))
                print(
                    f"  [retry {attempt}/{MAX_RETRIES}] {type(exc).__name__} for {url}; sleeping {backoff:.1f}s",
                    file=sys.stderr,
                )
                time.sleep(backoff)
                continue
            raise
    raise RuntimeError(f"Failed to fetch {url}: {last_exc}")


def find_latest_filing(submissions: dict[str, Any], target_form: str) -> dict[str, str]:
    """Locate the most recent exact-match filing from SEC submissions JSON."""
    recent = submissions.get("filings", {}).get("recent", {})
    forms: list[str] = recent.get("form", [])
    accessions: list[str] = recent.get("accessionNumber", [])
    filing_dates: list[str] = recent.get("filingDate", [])
    primary_docs: list[str] = recent.get("primaryDocument", [])

    for idx, form in enumerate(forms):
        if form.strip() == target_form:
            pdoc = primary_docs[idx].strip()
            # Handle occasional ix?doc= prefix if present
            if "/" in pdoc:
                pdoc = pdoc.split("/")[-1]
            return {
                "form": form.strip(),
                "accession_number": accessions[idx].strip(),
                "filing_date": filing_dates[idx].strip(),
                "primary_document": pdoc,
            }
    raise RuntimeError(f"Could not find form {target_form!r} in recent filings")


def ingest_all(tickers_filter: set[str] | None = None) -> dict[str, Any]:
    """Ingest all 12 companies (24 filings) and write clean corpus + manifest."""
    CLEAN_DIR.mkdir(parents=True, exist_ok=True)
    DOCS_DIR.mkdir(parents=True, exist_ok=True)

    # Clear stale files when doing a full run
    if not tickers_filter:
        for old_file in CLEAN_DIR.glob("*.txt"):
            old_file.unlink()
        for old_file in DOCS_DIR.glob("*.json"):
            old_file.unlink()

    manifest_items: list[dict[str, Any]] = []
    ingested_companies: set[str] = set()
    total_words_all = 0

    selected_companies = [
        c for c in COMPANIES if not tickers_filter or c["ticker"] in tickers_filter
    ]

    for comp in selected_companies:
        ticker = comp["ticker"]
        cik = comp["cik"]
        cik_int = str(int(cik))
        sub_url = f"https://data.sec.gov/submissions/CIK{cik}.json"
        print(f"[{ticker}] Fetching submissions: {sub_url}")
        sub_status, sub_bytes = sec_fetch_bytes(sub_url)
        if sub_status != 200:
            raise RuntimeError(f"Expected HTTP 200 for {sub_url}, got {sub_status}")
        submissions = json.loads(sub_bytes.decode("utf-8"))
        ingested_companies.add(ticker)

        for form_code, form_slug, source_type in TARGET_FORMS:
            filing = find_latest_filing(submissions, form_code)
            accession = filing["accession_number"]
            accession_nodash = accession.replace("-", "")
            filing_date = filing["filing_date"]
            primary_doc = filing["primary_document"]
            doc_url = (
                f"https://www.sec.gov/Archives/edgar/data/"
                f"{cik_int}/{accession_nodash}/{primary_doc}"
            )

            print(f"  [{ticker} {form_code}] Fetching {filing_date} -> {doc_url}")
            doc_status, doc_bytes = sec_fetch_bytes(doc_url)
            if doc_status != 200:
                raise RuntimeError(f"Expected HTTP 200 for {doc_url}, got {doc_status}")

            raw_html = doc_bytes.decode("utf-8", errors="replace")
            paragraphs = extract_narrative_paragraphs(raw_html)
            clean_text = "\n\n".join(paragraphs) + "\n"
            word_count = sum(len(p.split()) for p in paragraphs)

            if word_count < MIN_DOC_WORDS:
                raise RuntimeError(
                    f"[{ticker} {form_code}] Extracted only {word_count} words "
                    f"(minimum {MIN_DOC_WORDS}) from {doc_url}"
                )

            doc_id = f"{ticker.lower()}-{form_slug}-{filing_date}"
            clean_rel = f"raw-material/portals/company-comms/clean/{doc_id}.txt"
            doc_rel = f"raw-material/portals/company-comms/docs/{doc_id}.json"
            clean_path = ROOT / clean_rel
            doc_path = ROOT / doc_rel

            clean_bytes = clean_text.encode("utf-8")
            sha256_hex = hashlib.sha256(clean_bytes).hexdigest()
            clean_path.write_bytes(clean_bytes)

            item_meta: dict[str, Any] = {
                "id": doc_id,
                "company": comp["company"],
                "ticker": ticker,
                "cik": cik,
                "sector": comp["sector"],
                "source_type": source_type,
                "form": form_code,
                "filing_or_hearing_date": filing_date,
                "accession_number": accession,
                "source_url": doc_url,
                "http_status": doc_status,
                "paragraph_count": len(paragraphs),
                "word_count": word_count,
                "sha256": sha256_hex,
                "clean_file": clean_rel,
                "doc_file": doc_rel,
            }

            doc_payload = {
                **item_meta,
                "paragraphs": [
                    {
                        "index": idx,
                        "word_count": len(para.split()),
                        "text": para,
                    }
                    for idx, para in enumerate(paragraphs, start=1)
                ],
            }
            doc_path.write_text(
                json.dumps(doc_payload, indent=2, ensure_ascii=False) + "\n",
                encoding="utf-8",
            )

            manifest_items.append(item_meta)
            total_words_all += word_count
            print(
                f"    -> Saved {doc_id}: {len(paragraphs)} paragraphs, "
                f"{word_count} words, sha256={sha256_hex[:12]}..."
            )

    manifest = {
        "portal": "company-comms",
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "source_policy": "Official SEC EDGAR API (10-K & DEF 14A primary filings, zero CAPTCHA)",
        "companies_count": len(ingested_companies),
        "documents_count": len(manifest_items),
        "total_words": total_words_all,
        "items": manifest_items,
    }
    MANIFEST_PATH.write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(
        f"\nCompleted ingestion: {manifest['companies_count']} companies, "
        f"{manifest['documents_count']} documents, {manifest['total_words']:,} total words."
    )
    return manifest


def verify_corpus() -> None:
    """Fail-closed verification of manifest, SHA-256 integrity, and text cleanliness."""
    if not MANIFEST_PATH.exists():
        raise RuntimeError(f"Missing manifest: {MANIFEST_PATH}")
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    items = manifest.get("items", [])
    if manifest.get("portal") != "company-comms":
        raise RuntimeError(f"Unexpected portal: {manifest.get('portal')}")
    if manifest.get("companies_count") != 12 or manifest.get("documents_count") != 24:
        raise RuntimeError(
            f"Expected 12 companies / 24 docs, got "
            f"{manifest.get('companies_count')} / {manifest.get('documents_count')}"
        )
    if len(items) != 24:
        raise RuntimeError(f"Expected 24 manifest items, got {len(items)}")

    required_keys = {
        "id",
        "company",
        "ticker",
        "cik",
        "sector",
        "source_type",
        "form",
        "filing_or_hearing_date",
        "accession_number",
        "source_url",
        "paragraph_count",
        "word_count",
        "sha256",
        "clean_file",
        "doc_file",
    }

    for item in items:
        missing = required_keys - set(item.keys())
        if missing:
            raise RuntimeError(f"Item {item.get('id')} missing keys: {sorted(missing)}")
        clean_path = ROOT / item["clean_file"]
        doc_path = ROOT / item["doc_file"]
        if not clean_path.exists():
            raise RuntimeError(f"Missing clean_file: {clean_path}")
        if not doc_path.exists():
            raise RuntimeError(f"Missing doc_file: {doc_path}")

        raw_bytes = clean_path.read_bytes()
        actual_sha = hashlib.sha256(raw_bytes).hexdigest()
        if actual_sha != item["sha256"]:
            raise RuntimeError(
                f"SHA-256 mismatch for {item['id']}: manifest={item['sha256']} actual={actual_sha}"
            )
        text = raw_bytes.decode("utf-8")
        if "<" in text or ">" in text:
            raise RuntimeError(f"Residual HTML/angle bracket found in {item['id']}")
        if XBRL_NOISE_RE.search(text):
            raise RuntimeError(f"Residual XBRL taxonomy token found in {item['id']}")
        actual_wc = len(text.split())
        if actual_wc < MIN_DOC_WORDS:
            raise RuntimeError(f"Word count too low for {item['id']}: {actual_wc}")
        if actual_wc != item["word_count"]:
            raise RuntimeError(
                f"Word count mismatch for {item['id']}: manifest={item['word_count']} actual={actual_wc}"
            )

    total_bytes = sum(p.stat().st_size for p in OUTPUT_ROOT.rglob("*") if p.is_file())
    if total_bytes > 3 * 1024 * 1024:
        raise RuntimeError(f"Corpus directory too large: {total_bytes / (1024 * 1024):.2f} MB")

    print(
        f"Verification PASSED: 12 companies, 24 documents, "
        f"{manifest['total_words']:,} words, {total_bytes / (1024 * 1024):.2f} MB total, "
        f"24/24 SHA-256 matches, 0 HTML/XBRL artifacts."
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Ingest SEC EDGAR primary company communications.")
    parser.add_argument(
        "--tickers",
        help="Optional comma-separated subset of tickers (e.g. AAPL,MSFT) for debugging.",
    )
    parser.add_argument(
        "--verify-only",
        action="store_true",
        help="Only verify existing corpus on disk without fetching.",
    )
    args = parser.parse_args()

    if args.verify_only:
        verify_corpus()
        return 0

    tickers_filter = (
        {t.strip().upper() for t in args.tickers.split(",") if t.strip()}
        if args.tickers
        else None
    )
    ingest_all(tickers_filter=tickers_filter)
    if not tickers_filter:
        verify_corpus()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
