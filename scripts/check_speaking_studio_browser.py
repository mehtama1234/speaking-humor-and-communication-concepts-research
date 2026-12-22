#!/usr/bin/env python3
"""Headless Playwright smoke test for Speaking Practice Studio (site/studio.html)."""

from __future__ import annotations

import functools
import http.server
import json
import threading
import urllib.parse
from pathlib import Path

from playwright.sync_api import Error as PlaywrightError, sync_playwright

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(ROOT))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()

    console_errors: list[str] = []
    page_errors: list[str] = []

    try:
        with sync_playwright() as p:
            for width in (390, 1280):
                launch_args = [
                    "--disable-dev-shm-usage",
                    "--no-sandbox",
                    "--disable-gpu",
                    "--disable-seccomp-filter-sandbox",
                    "--disable-site-isolation-trials",
                    "--disable-background-timer-throttling",
                    "--disable-renderer-backgrounding",
                    "--js-flags=--jitless",
                ]
                browser = p.chromium.launch(args=launch_args)
                context = browser.new_context(viewport={"width": width, "height": 900})
                page = None

                def open_page(url: str):
                    nonlocal page
                    last_exc: Exception | None = None
                    for _attempt in range(4):
                        prev_page = page
                        new_page = context.new_page()
                        new_page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)
                        new_page.on("pageerror", lambda exc: page_errors.append(str(exc)))
                        if prev_page is not None and not prev_page.is_closed():
                            try:
                                prev_page.close()
                            except PlaywrightError:
                                pass
                        page = new_page
                        try:
                            page.goto(url, wait_until="load")
                            return page
                        except PlaywrightError as exc:
                            msg = str(exc)
                            if (
                                "Page crashed" in msg
                                or "Target page, context or browser has been closed" in msg
                                or "net::ERR_ABORTED" in msg
                            ):
                                last_exc = exc
                                continue
                            raise
                    assert last_exc is not None
                    raise last_exc

                try:
                    open_page(f"http://127.0.0.1:{port}/site/studio.html")
                    page.wait_for_selector("#room-options .choice-btn", timeout=15000)
                    page.evaluate("window.__printCalls = 0; window.print = () => { window.__printCalls += 1; };")

                    # Check no horizontal overflow
                    overflow = page.evaluate("document.documentElement.scrollWidth > window.innerWidth + 1")
                    assert not overflow, f"Horizontal overflow detected at width={width}"

                    # Diagnose view renders 11 rooms and a matched plan
                    assert page.locator("#room-options .choice-btn").count() == 11
                    assert page.locator("#plan-launch-lab").is_visible()
                    assert page.locator('.studio-header a[href="./pilot-kit.html"]').is_visible()
                    assert page.locator('.studio-header a[href="./domains.html"]').is_visible()
                    assert page.locator('.studio-header a[href="./companies.html"]').is_visible()
                    assert page.locator('.studio-header a[href="./roleplay.html"]').is_visible()
                    assert "0/18 promoted" in page.locator("#epistemic-summary").inner_text()
                    assert "8 masterclasses" in page.locator("#epistemic-summary").inner_text()

                    # Campaign 8 & 9 (390px & 1280px): 14-Arena Flight Simulator Launcher & 13-Persona Sparring Arena
                    assert page.locator("#flight-simulator-bar").is_visible()
                    assert page.locator("#flight-arena-grid [data-flight-arena]").count() == 14
                    page.locator('#flight-arena-grid [data-flight-arena="negotiation_deal_closing"]').click()
                    assert page.locator("#flight-sim-dock").is_visible()
                    assert "negotiation" in page.locator("#flight-dock-label").inner_text().lower()
                    overflow_flight = page.evaluate("document.documentElement.scrollWidth > window.innerWidth + 1")
                    assert not overflow_flight, f"Horizontal overflow on 14-Arena Flight Simulator at width={width}"
                    page.locator("#btn-flight-sparring").click()
                    assert page.locator("#view-practice.is-active").is_visible()
                    assert page.locator("#sparring-arena-panel").is_visible()
                    assert page.locator("#sparring-persona-bar [data-persona]").count() == 13
                    assert page.locator('#sparring-persona-bar [data-persona="deal_negotiator"].btn-dark').is_visible()
                    assert "Round 1 of 3" in page.locator("#sparring-round-badge").inner_text()
                    page.fill(
                        "#sparring-response-input",
                        "It sounds like budget certainty is your top priority. Based on market data for this scope, our target is $180K—how can we structure performance milestones so that fits?",
                    )
                    page.locator("#btn-sparring-grade").click()
                    assert page.locator("#sparring-feedback").is_visible()
                    overflow_sparring13 = page.evaluate("document.documentElement.scrollWidth > window.innerWidth + 1")
                    assert not overflow_sparring13, f"Horizontal overflow on 13-Persona Sparring Arena at width={width}"
                    # Campaign 9: verify applied arena click/routing (sales_discovery_objections -> skeptical_enterprise_buyer)
                    page.locator('#flight-arena-grid [data-flight-arena="sales_discovery_objections"]').click()
                    assert page.locator("#flight-sim-dock").is_visible()
                    assert "sales" in page.locator("#flight-dock-label").inner_text().lower()
                    page.locator("#btn-flight-sparring").click()
                    assert page.locator("#view-practice.is-active").is_visible()
                    assert page.locator('#sparring-persona-bar [data-persona="skeptical_enterprise_buyer"].btn-dark').is_visible()
                    assert "Round 1 of 3" in page.locator("#sparring-round-badge").inner_text()
                    overflow_applied_sparring = page.evaluate("document.documentElement.scrollWidth > window.innerWidth + 1")
                    assert not overflow_applied_sparring, f"Horizontal overflow on applied arena sparring route at width={width}"
                    # Reset sparring persona and return to Diagnose view for subsequent checks
                    page.locator('#sparring-persona-bar [data-persona="congress_chair"]').click()
                    page.locator("#tab-diagnose").click()
                    assert page.locator("#view-diagnose.is-active").is_visible()

                    if width == 390:
                        # Campaign 3 Track 1 + Campaign 4 Track 3a (390px): Speech Diagnostic Workbench + Exports + 0 overflow
                        page.locator("#btn-diag-sample-qa").click()
                        page.locator("#btn-run-speech-diagnostic").click()
                        assert page.locator("#speech-diagnostic-results").is_visible()
                        diag_txt_390 = page.locator("#diag-epistemic-banner").inner_text()
                        assert "Provisional" in diag_txt_390 and "0/18" in diag_txt_390
                        assert page.locator("#diag-benchmark-grid .diag-metric-tile").count() == 6
                        assert page.locator("#diag-playbook-recs [data-diag-playbook-rec]").count() == 3
                        overflow_diag_390 = page.evaluate("document.documentElement.scrollWidth > window.innerWidth + 1")
                        assert not overflow_diag_390, "Horizontal overflow on Speech Diagnostic Workbench at width=390"

                        with page.expect_download() as dl_diag_390:
                            page.locator("#btn-diag-export-md").click()
                        diag_md_390 = Path(dl_diag_390.value.path()).read_text(encoding="utf-8")
                        assert "Provisional (0/18 communication jobs promoted)" in diag_md_390
                        prev_prints = page.evaluate("window.__printCalls")
                        page.locator("#btn-diag-print").click()
                        assert page.evaluate("window.__printCalls") == prev_prints + 1
                        sheet_diag_390 = page.locator("#studio-print-sheet").inner_html()
                        assert "Personal Speech Diagnostic Report" in sheet_diag_390 and "0/18" in sheet_diag_390

                        # Campaign 4 Track 2b & 3a (390px): 1-Page War-Room Brief Generator + Exports + 0 overflow
                        page.locator("#btn-wr-sample").click()
                        page.locator("#btn-wr-generate").click()
                        assert page.locator("#war-room-brief-output").is_visible()
                        wr_banner_390 = page.locator("#wr-brief-banner").inner_text()
                        assert "Provisional" in wr_banner_390 and "0/18" in wr_banner_390
                        assert page.locator("#wr-opening-beats .wr-beat-card").count() == 3
                        assert page.locator("#wr-traps-list .wr-trap-card").count() == 3
                        assert "Track A" in page.locator("#wr-traps-list").inner_text()
                        assert "Track B" in page.locator("#wr-traps-list").inner_text()
                        assert page.locator("#wr-cadence-grid .wr-cadence-tile").count() == 4
                        overflow_wr_390 = page.evaluate("document.documentElement.scrollWidth > window.innerWidth + 1")
                        assert not overflow_wr_390, "Horizontal overflow on War-Room Brief Generator at width=390"

                        with page.expect_download() as dl_wr_390:
                            page.locator("#btn-wr-export-md").click()
                        wr_md_390 = Path(dl_wr_390.value.path()).read_text(encoding="utf-8")
                        assert "War-Room Brief" in wr_md_390 and "Provisional (0/18 communication jobs promoted)" in wr_md_390
                        prev_prints = page.evaluate("window.__printCalls")
                        page.locator("#btn-wr-print").click()
                        assert page.evaluate("window.__printCalls") == prev_prints + 1
                        sheet_wr_390 = page.locator("#studio-print-sheet").inner_html()
                        assert "War-Room Brief" in sheet_wr_390 and "0/18" in sheet_wr_390

                        # Campaign 5 Track 1 (390px): Red-Team My Talk + 5 Attacks + 1-Click Sparring Arena Load + 0 overflow
                        page.locator("#btn-rt-sample-pitch").click()
                        page.locator("#btn-rt-scan").click()
                        assert page.locator("#red-team-results").is_visible()
                        rt_banner_390 = page.locator("#rt-epistemic-banner").inner_text()
                        assert "Provisional" in rt_banner_390 and "0/18" in rt_banner_390
                        assert page.locator("#rt-vuln-summary .rt-vuln-tile").count() == 3
                        assert page.locator("#rt-attacks-list .rt-attack-card").count() == 5
                        rt_attacks_txt_390 = page.locator("#rt-attacks-list").inner_text()
                        assert "Track A" in rt_attacks_txt_390 and "Track B" in rt_attacks_txt_390
                        overflow_rt_390 = page.evaluate("document.documentElement.scrollWidth > window.innerWidth + 1")
                        assert not overflow_rt_390, "Horizontal overflow on Red-Team My Talk at width=390"

                        page.locator("#btn-rt-load-sparring").click()
                        assert page.locator("#view-practice.is-active").is_visible()
                        assert "Round 1 of 5" in page.locator("#sparring-round-badge").inner_text()
                        overflow_rt_sp_390 = page.evaluate("document.documentElement.scrollWidth > window.innerWidth + 1")
                        assert not overflow_rt_sp_390, "Horizontal overflow on Red-Team Sparring load at width=390"

                        # Campaign 5 Track 2b (390px): Acoustic Mirror Arena Target Bands + 0 overflow
                        page.locator("#btn-sample-after").click()
                        page.wait_for_selector("#acoustic-panel:not([hidden])", timeout=10000)
                        assert page.locator("#acoustic-arena-select option").count() == 4
                        band_card_390 = page.locator("#acoustic-target-band-card").inner_text()
                        assert "Provisional" in band_card_390 and "WPM Arena IQR" in band_card_390
                        assert "Confidence score" not in band_card_390 and "Charisma score" not in band_card_390
                        page.select_option("#acoustic-arena-select", "standup_storytelling")
                        assert "Stand-up & Storytelling" in page.locator("#acoustic-target-band-card").inner_text()
                        overflow_ac_390 = page.evaluate("document.documentElement.scrollWidth > window.innerWidth + 1")
                        assert not overflow_ac_390, "Horizontal overflow on Acoustic Arena Target Bands at width=390"

                        # Campaign 5 Track 3 (390px): 5-Engine SVG Skill Radar & 14-Day Mastery Plan + checkoff persistence
                        page.locator("#tab-ledger").click()
                        assert page.locator("#mastery-tracker-panel").is_visible()
                        assert page.locator("#mt-radar-svg-wrap svg polygon").count() >= 2
                        assert page.locator("#mt-engine-breakdown .mt-engine-row").count() == 5
                        assert page.locator("#mt-plan-grid .mt-day-card").count() == 14
                        assert "0/18" in page.locator("#mt-focus-summary").inner_text()
                        page.locator('#mt-plan-grid input[data-mt-day="day_1"]').check()
                        assert "1 / 14 days checked" in page.locator("#mt-plan-progress").inner_text()
                        mt_persisted_390 = page.evaluate(
                            "Boolean(JSON.parse(localStorage.getItem('speaking_practice_studio_state_v1'))?.masteryPlanChecks?.day_1)"
                        )
                        assert mt_persisted_390, "Expected masteryPlanChecks.day_1 persisted at width=390"
                        overflow_mt_390 = page.evaluate("document.documentElement.scrollWidth > window.innerWidth + 1")
                        assert not overflow_mt_390, "Horizontal overflow on Mastery Tracker at width=390"

                        page.locator("#tab-diagnose").click()
                        page.locator("#btn-diag-launch-drill").click()
                        assert page.locator("#view-practice.is-active").is_visible()
                        assert page.locator("#lab-diagnostic-drill-banner").is_visible()
                        overflow_drill_390 = page.evaluate("document.documentElement.scrollWidth > window.innerWidth + 1")
                        assert not overflow_drill_390, "Horizontal overflow on Practice Lab diagnostic drill banner at width=390"

                        # Campaign 4 Track 3a (390px): Sparring Delta Replay .md & Print export + 0 overflow
                        page.locator('#sparring-persona-bar [data-persona="board_cfo"]').click()
                        page.fill("#sparring-response-input", "Um basically sort of we think things look fine")
                        page.locator("#btn-sparring-grade").click()
                        page.locator("#btn-sparring-next").click()
                        page.fill(
                            "#sparring-response-input",
                            "Fair challenge—we missed Q1, so for Q3 we benchmarked 70% in staging and gated spend at week 4 with a 30% latency checkpoint.",
                        )
                        page.locator("#btn-sparring-grade").click()
                        page.locator("#btn-sparring-next").click()
                        page.fill(
                            "#sparring-response-input",
                            "At $600K we ship the checkout latency fix first—capturing 80% of churn savings—and defer multi-currency to Q4. I recommend approving phase one today.",
                        )
                        page.locator("#btn-sparring-grade").click()
                        assert page.locator("#sparring-delta-replay").is_visible()
                        with page.expect_download() as dl_sp_390:
                            page.locator("#btn-sparring-export-md").click()
                        sp_md_390 = Path(dl_sp_390.value.path()).read_text(encoding="utf-8")
                        assert "Sparring Gauntlet Delta Replay" in sp_md_390 and "Provisional (0/18 communication jobs promoted)" in sp_md_390
                        prev_prints = page.evaluate("window.__printCalls")
                        page.locator("#btn-sparring-print").click()
                        assert page.evaluate("window.__printCalls") == prev_prints + 1
                        sheet_sp_390 = page.locator("#studio-print-sheet").inner_html()
                        assert "Sparring Gauntlet Delta Replay" in sheet_sp_390 and "0/18" in sheet_sp_390
                        overflow_sp_390 = page.evaluate("document.documentElement.scrollWidth > window.innerWidth + 1")
                        assert not overflow_sp_390, "Horizontal overflow on Sparring Delta Replay at width=390"

                        # Verify Archetypes subtab & signature matrix have zero horizontal overflow on mobile
                        page.locator("#tab-library").click()
                        page.locator('[data-subtab="archetypes"]').click()
                        assert page.locator("#archetype-signature-matrix").is_visible()
                        overflow_arch_390 = page.evaluate("document.documentElement.scrollWidth > window.innerWidth + 1")
                        assert not overflow_arch_390, "Horizontal overflow on Archetypes subtab at width=390"

                        # Campaign 4 Track 2a (390px): 8 Masterclasses Step-Through Viewer + 0 overflow
                        page.locator('[data-subtab="masterclasses"]').click()
                        assert page.locator("#masterclass-viewer-panel").is_visible()
                        assert page.locator("#library-grid [data-masterclass-card]").count() == 8
                        assert "0/18" in page.locator("#mc-epistemic-badge").inner_text()
                        page.locator("#mc-choices-grid [data-mc-choice]").first.click()
                        assert page.locator("#mc-reveal-box").is_visible()
                        assert len(page.locator("#mc-verbatim-quote").inner_text().strip()) > 20
                        assert "/ 1" in page.locator("#mc-score-badge").inner_text()
                        page.locator("#btn-mc-next").click()
                        assert "Beat 2 of" in page.locator("#mc-progress-badge").inner_text()
                        overflow_mc_390 = page.evaluate("document.documentElement.scrollWidth > window.innerWidth + 1")
                        assert not overflow_mc_390, "Horizontal overflow on Masterclass Step-Through Viewer at width=390"

                        # Campaign 3 Track 2 (390px): 300+ Proof Finder + 0 overflow
                        page.locator('[data-subtab="proofs"]').click()
                        assert page.locator("#proof-finder-bar").is_visible()
                        proof_cnt_390 = page.locator("#proof-finder-count").inner_text()
                        proof_cnt_all_390 = int(proof_cnt_390.split()[0])
                        assert "335 matching" in proof_cnt_390 or proof_cnt_all_390 >= 300
                        assert page.locator("#library-grid [data-proof-card]").count() == 30
                        corpus_vals_390 = page.eval_on_selector_all(
                            "#proof-corpus-select option", "opts => opts.map(o => o.value)"
                        )
                        assert len(corpus_vals_390) == 19, f"Expected 19 corpus options at 390px, got {len(corpus_vals_390)}"
                        assert "oyez-scotus" in corpus_vals_390 and "0" not in corpus_vals_390, (
                            f"Unexpected #proof-corpus-select options at 390px: {corpus_vals_390}"
                        )
                        page.select_option("#proof-corpus-select", "oyez-scotus")
                        proof_cnt_oyez_390 = int(page.locator("#proof-finder-count").inner_text().split()[0])
                        assert 1 <= proof_cnt_oyez_390 < proof_cnt_all_390, (
                            f"Expected filtered oyez-scotus proofs at 390px, got {proof_cnt_oyez_390}"
                        )
                        assert page.locator("#library-grid [data-proof-card]").count() > 0
                        page.locator("#btn-proof-reset").click()
                        assert int(page.locator("#proof-finder-count").inner_text().split()[0]) == proof_cnt_all_390
                        overflow_proof_390 = page.evaluate("document.documentElement.scrollWidth > window.innerWidth + 1")
                        assert not overflow_proof_390, "Horizontal overflow on Proof Finder subtab at width=390"

                        # Campaign 6 Track 2 (390px): Next-Beat Recommender + 0 overflow
                        assert page.locator("#talk-next-beat-recommender").is_visible()
                        assert page.locator("#talk-next-beat-recommender .nb-rec-card").count() >= 3
                        prev_beats_390 = int(page.locator("#talk-beat-count").inner_text())
                        page.locator("#talk-next-beat-recommender [data-nb-add-move]").first.click()
                        assert int(page.locator("#talk-beat-count").inner_text()) == prev_beats_390 + 1
                        overflow_nb_390 = page.evaluate("document.documentElement.scrollWidth > window.innerWidth + 1")
                        assert not overflow_nb_390, "Horizontal overflow on Next-Beat Recommender at width=390"

                        # Campaign 6 Track 1 (390px): Live Teleprompter & Stage Coach + 0 overflow
                        page.locator("#btn-talk-launch-teleprompter").click()
                        assert page.locator("#view-practice.is-active").is_visible()
                        assert page.locator("#teleprompter-coach-panel").is_visible()
                        assert page.locator("#tp-viewport").is_visible()
                        page.locator("#tp-btn-sample").click()
                        assert page.locator("#tp-script-display .tp-cue-pause").count() >= 1
                        assert page.locator("#tp-script-display .tp-cue-volume").count() >= 1
                        page.select_option("#tp-arena-select", "courtroom_cross_exam")
                        assert "186 WPM" in page.locator("#tp-wpm-readout").inner_text()
                        page.locator("#tp-btn-mirror").click()
                        assert page.locator("#tp-viewport").evaluate("el => el.classList.contains('tp-mirrored')")
                        page.locator("#tp-btn-mirror").click()
                        overflow_tp_390 = page.evaluate("document.documentElement.scrollWidth > window.innerWidth + 1")
                        assert not overflow_tp_390, "Horizontal overflow on Teleprompter Coach at width=390"

                        # Campaign 3 Track 3 (390px): Ledger backup controls + 0 overflow
                        page.locator("#tab-ledger").click()
                        assert page.locator("#btn-export-backup").is_visible()
                        assert page.locator("#btn-copy-backup-json").is_visible()
                        overflow_ledger_390 = page.evaluate("document.documentElement.scrollWidth > window.innerWidth + 1")
                        assert not overflow_ledger_390, "Horizontal overflow on Ledger view at width=390"

                    if width == 1280:
                        # Campaign 3 Track 1 + Campaign 4 Track 3a (1280px): Speech Diagnostic Workbench + Exports
                        page.locator("#btn-diag-sample-qa").click()
                        page.locator("#btn-run-speech-diagnostic").click()
                        assert page.locator("#speech-diagnostic-results").is_visible()
                        diag_banner_txt = page.locator("#diag-epistemic-banner").inner_text()
                        assert "Provisional" in diag_banner_txt and "0/18" in diag_banner_txt
                        assert page.locator("#diag-benchmark-grid .diag-metric-tile").count() == 6
                        assert page.locator("#diag-archetype-match").inner_text().strip() != ""
                        assert page.locator("#diag-playbook-recs [data-diag-playbook-rec]").count() == 3
                        assert page.locator("#diag-weakest-section").is_visible()
                        with page.expect_download() as dl_diag_1280:
                            page.locator("#btn-diag-export-md").click()
                        diag_md_1280 = Path(dl_diag_1280.value.path()).read_text(encoding="utf-8")
                        assert "Provisional (0/18 communication jobs promoted)" in diag_md_1280
                        prev_prints = page.evaluate("window.__printCalls")
                        page.locator("#btn-diag-print").click()
                        assert page.evaluate("window.__printCalls") == prev_prints + 1
                        assert "Personal Speech Diagnostic Report" in page.locator("#studio-print-sheet").inner_html()

                        page.locator("#btn-diag-save-snapshot").click()
                        diag_saved_cnt = page.evaluate(
                            "(JSON.parse(localStorage.getItem('speaking_practice_studio_state_v1'))?.speechDiagnostics || []).length"
                        )
                        assert diag_saved_cnt == 1, f"Expected 1 saved speech diagnostic snapshot, got {diag_saved_cnt}"

                        # Campaign 4 Track 2b & 3a (1280px): 1-Page War-Room Brief Generator + Exports
                        page.locator("#btn-wr-sample").click()
                        page.locator("#btn-wr-generate").click()
                        assert page.locator("#war-room-brief-output").is_visible()
                        wr_banner_1280 = page.locator("#wr-brief-banner").inner_text()
                        assert "Provisional" in wr_banner_1280 and "0/18" in wr_banner_1280
                        assert page.locator("#wr-opening-beats .wr-beat-card").count() == 3
                        assert page.locator("#wr-traps-list .wr-trap-card").count() == 3
                        assert "Track A" in page.locator("#wr-traps-list").inner_text()
                        assert "Track B" in page.locator("#wr-traps-list").inner_text()
                        assert page.locator("#wr-cadence-grid .wr-cadence-tile").count() == 4
                        page.locator("#btn-wr-save").click()
                        wr_saved_cnt = page.evaluate(
                            "(JSON.parse(localStorage.getItem('speaking_practice_studio_state_v1'))?.warRoomBriefs || []).length"
                        )
                        assert wr_saved_cnt == 1, f"Expected 1 saved war-room brief, got {wr_saved_cnt}"
                        with page.expect_download() as dl_wr_1280:
                            page.locator("#btn-wr-export-md").click()
                        wr_md_1280 = Path(dl_wr_1280.value.path()).read_text(encoding="utf-8")
                        assert "War-Room Brief" in wr_md_1280 and "Provisional (0/18 communication jobs promoted)" in wr_md_1280
                        prev_prints = page.evaluate("window.__printCalls")
                        page.locator("#btn-wr-print").click()
                        assert page.evaluate("window.__printCalls") == prev_prints + 1
                        assert "War-Room Brief" in page.locator("#studio-print-sheet").inner_html()

                        page.locator("#btn-diag-launch-drill").click()
                        assert page.locator("#view-practice.is-active").is_visible()
                        assert page.locator("#lab-diagnostic-drill-banner").is_visible()
                        page.locator("#btn-clear-diag-drill").click()
                        assert not page.locator("#lab-diagnostic-drill-banner").is_visible()
                        page.locator("#tab-diagnose").click()
                        # 1. Click through to Study Move & Evidence drawer
                        page.locator("#plan-study-move").click()
                        assert page.locator("#view-library.is-active").is_visible()
                        assert page.locator("#study-drawer").is_visible()
                        assert page.locator("#study-drawer .quote-box").count() >= 1

                        # 2. Switch to 55 Themes & Subthemes and add one to Talk Outline
                        page.locator('[data-subtab="patterns"]').click()
                        assert page.locator("#library-grid .item-card").count() == 55
                        page.locator("#library-grid [data-add-pattern]").first.click()
                        assert page.locator("#talk-beat-count").inner_text() == "1"

                        # 2a. Load Starter 3-Min Update, launch Full-Talk Cue-Card Rehearsal + Surprise Interruption
                        page.locator("#btn-starter-update").click()
                        assert page.locator("#talk-beat-count").inner_text() == "4"
                        page.locator("#btn-rehearse-talk").click()
                        assert page.locator("#rehearse-overlay").is_visible()
                        assert page.locator("#rehearse-beat-pills .beat-pill").count() == 4
                        page.locator("#btn-fire-interruption").click()
                        assert page.locator("#rehearse-interruption").is_visible()
                        page.locator("#btn-return-to-route").click()
                        assert not page.locator("#rehearse-interruption").is_visible()
                        page.locator("#btn-rehearse-next").click()
                        page.locator("#btn-rehearse-finish").click()
                        assert page.locator("#rehearse-summary").is_visible()
                        assert page.locator("#rehearse-beat-breakdown .plan-item").count() == 4
                        page.locator("#btn-save-talk-rehearsal").click()
                        page.locator("#btn-rehearse-done-close").click()
                        assert not page.locator("#rehearse-overlay").is_visible()

                        # Campaign 6 Track 2 (1280px): Interactive Next-Beat Recommender in Talk Architect
                        assert page.locator("#talk-next-beat-recommender").is_visible()
                        nb_txt_1280 = page.locator("#talk-next-beat-recommender").inner_text()
                        assert "Provisional" in nb_txt_1280 and "0/18" in nb_txt_1280
                        assert page.locator("#talk-next-beat-recommender .nb-rec-card").count() >= 3
                        assert page.locator("#talk-next-beat-recommender .nb-example-box").count() >= 1
                        prev_beats_1280 = int(page.locator("#talk-beat-count").inner_text())
                        page.locator("#talk-next-beat-recommender [data-nb-add-move]").first.click()
                        assert int(page.locator("#talk-beat-count").inner_text()) == prev_beats_1280 + 1
                        overflow_nb_1280 = page.evaluate("document.documentElement.scrollWidth > window.innerWidth + 1")
                        assert not overflow_nb_1280, "Horizontal overflow on Next-Beat Recommender at width=1280"

                        # Campaign 6 Track 1 (1280px): Live Teleprompter & Stage Coach (Talk Outline, War-Room Brief, Pasted Text, WPM, Cues, Mirror, Keyboard)
                        page.locator("#btn-talk-launch-teleprompter").click()
                        assert page.locator("#view-practice.is-active").is_visible()
                        assert page.locator("#teleprompter-coach-panel").is_visible()
                        assert page.locator("#tp-viewport").is_visible()
                        assert page.locator("#tp-script-display .tp-cue-pause").count() >= 1
                        page.locator("#tp-src-brief").click()
                        assert page.locator("#tp-script-display .tp-cue-volume").count() >= 1
                        page.locator("#tp-src-paste").click()
                        page.fill("#tp-script-input", "Opening headline [PAUSE] lower voice [DROP VOLUME] steady finish.")
                        assert page.locator("#tp-script-display .tp-cue-pause").count() >= 1
                        assert page.locator("#tp-script-display .tp-cue-volume").count() >= 1
                        page.select_option("#tp-arena-select", "standup_storytelling")
                        assert "135 WPM" in page.locator("#tp-wpm-readout").inner_text()
                        assert "Provisional" in page.locator("#tp-iqr-pill").inner_text()
                        # Keyboard safety: 'm' inside textarea must NOT toggle mirror mode
                        page.locator("#tp-script-input").focus()
                        page.keyboard.press("m")
                        assert not page.locator("#tp-viewport").evaluate("el => el.classList.contains('tp-mirrored')")
                        # Clicking Mirror button + 'm' when viewport focused toggles tp-mirrored
                        page.locator("#tp-btn-mirror").click()
                        assert page.locator("#tp-viewport").evaluate("el => el.classList.contains('tp-mirrored')")
                        page.locator("#tp-viewport").focus()
                        page.keyboard.press("m")
                        assert not page.locator("#tp-viewport").evaluate("el => el.classList.contains('tp-mirrored')")
                        overflow_tp_1280 = page.evaluate("document.documentElement.scrollWidth > window.innerWidth + 1")
                        assert not overflow_tp_1280, "Horizontal overflow on Teleprompter Coach at width=1280"
                        page.locator("#tab-library").click()

                        # 2b. Switch to 24 Compound Sequences, 23 Style Concepts, and 16 Rhetoric & Framing
                        page.locator('[data-subtab="triads"]').click()
                        assert page.locator("#library-grid .item-card").count() == 24
                        page.locator('[data-subtab="concepts"]').click()
                        assert page.locator("#library-grid .item-card").count() == 23
                        page.locator('[data-subtab="rhetoric"]').click()
                        assert page.locator("#library-grid .item-card").count() == 16
                        page.locator("#library-grid [data-study-rhetoric]").first.click()
                        assert page.locator("#study-drawer").is_visible()
                        assert "Counter-move:" in page.locator("#study-drawer").inner_text()

                        page.locator('[data-subtab="arenas"]').click()
                        assert page.locator("#library-grid .item-card").count() == 12
                        page.locator("#library-grid [data-study-arena]").first.click()
                        assert page.locator("#study-drawer").is_visible()
                        assert "pass 4 — reusable" in page.locator("#study-drawer").inner_text().lower()
                        page.fill("#dec-title", "House Oversight Hearing — Two-Track Reset")
                        page.fill("#dec-moves", "Pause -> Separate tracks -> Answer fact")
                        page.fill("#dec-turning", "2s silence before separating bundle")
                        page.fill("#dec-skeleton", "Before I answer [X], let's separate [A] and [B].")
                        page.fill("#dec-nonfit", "Do not split simple fair questions.")
                        page.locator('#clip-deconstruct-form button[type="submit"]').click()
                        assert page.locator("#saved-deconstructions-list .plan-item").count() == 1

                        page.locator('[data-subtab="synthesis"]').click()
                        assert page.locator("#library-grid .item-card").count() >= 11
                        assert "Warmth vs. Authority" in page.locator("#library-grid").inner_text()
                        assert "Primary-Source Adversarial Turn Analysis" in page.locator("#library-grid").inner_text()

                        # Campaign 2 Track 3: Interactive Arena & Archetype Signature Explorer
                        page.locator('[data-subtab="archetypes"]').click()
                        assert page.locator("#archetype-arena-bar").is_visible()
                        assert page.locator("#archetype-signature-matrix").is_visible()
                        matrix_txt = page.locator("#archetype-signature-matrix").inner_text()
                        assert "Provisional" in matrix_txt and "0/18" in matrix_txt
                        assert page.locator("#library-grid [data-archetype-card]").count() == 8
                        page.locator('#archetype-arena-bar [data-arch-arena="courtroom_cross_exam"]').click()
                        filtered_arch_count = page.locator("#library-grid [data-archetype-card]").count()
                        assert 1 <= filtered_arch_count < 8, f"Expected 1..7 filtered archetypes, got {filtered_arch_count}"
                        page.locator('#archetype-arena-bar [data-arch-arena="all"]').click()
                        assert page.locator("#library-grid [data-archetype-card]").count() == 8
                        page.locator("#library-grid [data-study-archetype]").first.click()
                        assert page.locator("#study-drawer").is_visible()
                        arch_drawer_txt = page.locator("#study-drawer").inner_text().lower()
                        assert "non-fit boundary" in arch_drawer_txt
                        assert "provisional" in arch_drawer_txt
                        assert page.locator("#study-drawer .quote-box").count() >= 1
                        page.locator("#close-drawer").click()

                        # Campaign 3 Track 2 (1280px): 300+ Verbatim Proof Finder
                        page.locator('[data-subtab="proofs"]').click()
                        assert page.locator("#proof-finder-bar").is_visible()
                        proof_bar_txt = page.locator("#proof-finder-bar").inner_text()
                        assert "Provisional" in proof_bar_txt and "0/18" in proof_bar_txt
                        proof_cnt_all = int(page.locator("#proof-finder-count").inner_text().split()[0])
                        assert proof_cnt_all >= 300, f"Expected >=300 proofs, got {proof_cnt_all}"
                        assert page.locator("#library-grid [data-proof-card]").count() == 30
                        assert page.locator("#btn-proof-load-more").is_visible()
                        page.locator("#btn-proof-load-more").click()
                        assert page.locator("#library-grid [data-proof-card]").count() == 60
                        page.select_option("#proof-arena-select", "courtroom_cross_exam")
                        proof_cnt_arena = int(page.locator("#proof-finder-count").inner_text().split()[0])
                        assert 1 <= proof_cnt_arena < proof_cnt_all, (
                            f"Expected filtered courtroom proofs < {proof_cnt_all}, got {proof_cnt_arena}"
                        )
                        page.fill("#library-search", "question")
                        proof_cnt_search = int(page.locator("#proof-finder-count").inner_text().split()[0])
                        assert proof_cnt_search <= proof_cnt_arena
                        page.locator("#btn-proof-reset").click()
                        proof_cnt_reset = int(page.locator("#proof-finder-count").inner_text().split()[0])
                        assert proof_cnt_reset == proof_cnt_all
                        corpus_vals_1280 = page.eval_on_selector_all(
                            "#proof-corpus-select option", "opts => opts.map(o => o.value)"
                        )
                        assert len(corpus_vals_1280) == 19, f"Expected 19 corpus options at 1280px, got {len(corpus_vals_1280)}"
                        assert "oyez-scotus" in corpus_vals_1280 and "0" not in corpus_vals_1280, (
                            f"Unexpected #proof-corpus-select options at 1280px: {corpus_vals_1280}"
                        )
                        page.select_option("#proof-corpus-select", "oyez-scotus")
                        proof_cnt_oyez_1280 = int(page.locator("#proof-finder-count").inner_text().split()[0])
                        assert 1 <= proof_cnt_oyez_1280 < proof_cnt_all, (
                            f"Expected filtered oyez-scotus proofs at 1280px, got {proof_cnt_oyez_1280}"
                        )
                        assert page.locator("#library-grid [data-proof-card]").count() > 0
                        page.locator("#btn-proof-reset").click()
                        assert int(page.locator("#proof-finder-count").inner_text().split()[0]) == proof_cnt_all

                        page.locator('[data-subtab="master"]').click()
                        assert page.locator("#master-engine-bar").is_visible()
                        assert page.locator("#master-arena-bar").is_visible()
                        assert page.locator("#library-grid .item-card").count() == 36  # 1 overview + 15 playbooks + 20 subthemes
                        page.locator('[data-marena="courtroom_cross_exam"]').click()
                        assert "In Courtroom Cross-Exam:" in page.locator("#library-grid").inner_text()
                        page.locator('[data-study-playbook="four-beat-cross-exam-ladder"]').click()
                        assert "step-by-step beat execution" in page.locator("#study-drawer").inner_text().lower()
                        page.locator("#close-drawer").click()

                        # Track B: Verify verbatim SCOTUS + Congressional primary-source proofs in Engine 3 & Engine 2 drawers
                        page.locator('[data-study-subtheme="funnel-box-in-sequence"]').click()
                        drawer_txt_e3 = page.locator("#study-drawer").inner_text()
                        assert "6-arena cross-transfer matrix" in drawer_txt_e3.lower()
                        assert "primary-source verbatim proofs" in drawer_txt_e3.lower()
                        assert "Oyez SCOTUS" in drawer_txt_e3 and "GovInfo Congress" in drawer_txt_e3
                        assert page.locator("#study-drawer .quote-box").count() >= 2
                        page.locator("#close-drawer").click()

                        page.locator('[data-study-subtheme="presupposition-engineering"]').click()
                        drawer_txt_e2 = page.locator("#study-drawer").inner_text()
                        assert "primary-source verbatim proofs" in drawer_txt_e2.lower()
                        assert "Oyez SCOTUS" in drawer_txt_e2 and "GovInfo Congress" in drawer_txt_e2
                        page.locator("#close-drawer").click()

                        # Campaign 4 Track 2a (1280px): 8 Masterclasses Step-Through Viewer
                        page.locator('[data-subtab="masterclasses"]').click()
                        assert page.locator("#masterclass-viewer-panel").is_visible()
                        assert page.locator("#library-grid [data-masterclass-card]").count() == 8
                        assert "0/18" in page.locator("#mc-epistemic-badge").inner_text()
                        page.locator("#mc-choices-grid [data-mc-choice]").first.click()
                        assert page.locator("#mc-reveal-box").is_visible()
                        assert len(page.locator("#mc-verbatim-quote").inner_text().strip()) > 20
                        assert "/ 1" in page.locator("#mc-score-badge").inner_text()
                        page.locator("#btn-mc-next").click()
                        assert "Beat 2 of" in page.locator("#mc-progress-badge").inner_text()
                        overflow_mc_1280 = page.evaluate("document.documentElement.scrollWidth > window.innerWidth + 1")
                        assert not overflow_mc_1280, "Horizontal overflow on Masterclass Step-Through Viewer at width=1280"

                        # 2c. Switch to 18 Communication Jobs tab
                        page.locator('[data-subtab="jobs"]').click()
                        assert page.locator("#library-grid .item-card").count() == 18

                        # 3. Switch to 11 Curricula tab
                        page.locator('[data-subtab="curricula"]').click()
                        assert page.locator("#library-grid .item-card").count() == 11

                        # 4. Launch Practice Lab, exercise Live Adversarial Sparring Arena + Acoustic Mirror
                        page.locator("#tab-practice").click()
                        assert page.locator("#view-practice.is-active").is_visible()
                        assert page.locator("#adaptive-queue-list .adaptive-item").count() == 3
                        assert page.locator("#sparring-arena-panel").is_visible()
                        page.fill(
                            "#sparring-response-input",
                            "Senator, that blends two distinct issues: timing and intent. On timing, yes—disclosure went out 18 hours late on March 4. On intent, no—engineering logs show zero concealment.",
                        )
                        page.locator("#btn-sparring-grade").click()
                        assert "4 / 4 Gates Passed" in page.locator("#sparring-feedback").inner_text()
                        page.locator("#btn-sparring-model").click()
                        assert page.locator("#sparring-model-box").is_visible()
                        page.locator("#btn-sparring-next").click()
                        assert "Round 2 of 3" in page.locator("#sparring-round-badge").inner_text()

                        # Track C1: Live STT / Text Fallback status pill (0 errors)
                        page.locator("#btn-sparring-voice-start").click()
                        stt_status_text = page.locator("#sparring-stt-status").inner_text()
                        assert ("Listening" in stt_status_text) or ("Text Fallback" in stt_status_text), (
                            f"Unexpected STT status pill text: {stt_status_text}"
                        )
                        if page.locator("#btn-sparring-voice-stop").is_visible() and page.locator("#btn-sparring-voice-stop").is_enabled():
                            page.locator("#btn-sparring-voice-stop").click()

                        # Track C2: Timed mid-answer interruption buzzer + deliberate-silence recovery
                        page.check("#sparring-buzzer-mute")
                        page.locator("#btn-sparring-trigger-interrupt").click()
                        assert page.locator("#sparring-interruption-alert").is_visible()
                        assert len(page.locator("#sparring-interruption-text").inner_text().strip()) > 10
                        page.locator("#btn-sparring-recovered").click()
                        assert not page.locator("#sparring-interruption-alert").is_visible()

                        page.locator("#btn-sample-before").click()
                        page.locator("#acoustic-panel").wait_for(state="visible", timeout=5000)
                        assert page.locator("#acoustic-metrics .acoustic-metric").count() == 5
                        page.locator("#btn-save-take-1").click()

                        page.locator("#btn-sample-after").click()
                        page.wait_for_function(
                            "document.getElementById('rec-status').textContent.includes('Paused & Varied')",
                            timeout=5000,
                        )
                        page.locator("#btn-save-take-2").click()
                        assert page.locator("#take-compare-panel").is_visible()
                        assert "Before / After Take Comparison" in page.locator("#take-compare-panel").inner_text()

                        # Track C3: Fused Acoustic Mirror + 5-Engine Grader (including logged interruption recovery)
                        page.locator("#btn-sparring-attach-acoustic").click()
                        page.locator("#sparring-acoustic-badge").wait_for(state="visible", timeout=5000)
                        page.fill(
                            "#sparring-response-input",
                            "Chair, that combines two separate questions: root cause and remediation. On root cause, yes—the config drifted on Tuesday. On remediation, we deployed automated guardrails within four hours.",
                        )
                        page.locator("#btn-sparring-grade").click()
                        assert page.locator("#sparring-acoustic-fusion").is_visible()
                        fusion_text = page.locator("#sparring-acoustic-fusion").inner_text()
                        assert "Fused Acoustic Mirror + Delivery Readout" in fusion_text
                        assert "WPM" in fusion_text
                        assert "recovered after" in fusion_text.lower()
                        assert "Epistemic boundary:" in fusion_text
                        page.locator("#btn-sparring-clear-acoustic").click()

                        # Campaign 2 Track 3: Adaptive Sparring Escalation & Round 1 vs. Round 3 Delta Replay
                        page.locator('#sparring-persona-bar [data-persona="board_cfo"]').click()
                        assert "Round 1 of 3" in page.locator("#sparring-round-badge").inner_text()
                        page.fill("#sparring-response-input", "Um basically sort of we think things look fine")
                        page.locator("#btn-sparring-grade").click()
                        r1_fb = page.locator("#sparring-feedback").inner_text()
                        assert "4 / 4 Gates Passed" not in r1_fb, f"Expected <4/4 gates on weak R1, got: {r1_fb}"

                        page.locator("#btn-sparring-next").click()
                        assert "Round 2 of 3" in page.locator("#sparring-round-badge").inner_text()
                        assert page.locator("#sparring-adaptive-banner").is_visible()
                        r2_banner = page.locator("#sparring-adaptive-banner").inner_text()
                        assert "Adaptive Round 2 Escalation" in r2_banner
                        assert "Escalating Round 1 Gate:" in r2_banner

                        page.fill(
                            "#sparring-response-input",
                            "Fair challenge—we missed Q1, so for Q3 we benchmarked 70% in staging and gated spend at week 4 with a 30% latency checkpoint.",
                        )
                        page.locator("#btn-sparring-grade").click()
                        page.locator("#btn-sparring-next").click()
                        assert "Round 3 of 3" in page.locator("#sparring-round-badge").inner_text()
                        assert page.locator("#sparring-adaptive-banner").is_visible()

                        page.fill(
                            "#sparring-response-input",
                            "At $600K we ship the checkout latency fix first—capturing 80% of churn savings—and defer multi-currency to Q4. I recommend approving phase one today.",
                        )
                        page.locator("#btn-sparring-grade").click()
                        assert "4 / 4 Gates Passed" in page.locator("#sparring-feedback").inner_text()
                        assert page.locator("#sparring-delta-replay").is_visible()
                        delta_txt = page.locator("#sparring-delta-replay").inner_text()
                        assert "Round 1 vs. Round 3 Delta Replay" in delta_txt
                        assert "4/4" in delta_txt
                        assert "Word Count Delta" in delta_txt
                        assert "Hedge & Filler Delta" in delta_txt
                        assert "Provisional" in delta_txt and "0/18" in delta_txt
                        with page.expect_download() as dl_sp_1280:
                            page.locator("#btn-sparring-export-md").click()
                        sp_md_1280 = Path(dl_sp_1280.value.path()).read_text(encoding="utf-8")
                        assert "Sparring Gauntlet Delta Replay" in sp_md_1280 and "Provisional (0/18 communication jobs promoted)" in sp_md_1280
                        prev_prints = page.evaluate("window.__printCalls")
                        page.locator("#btn-sparring-print").click()
                        assert page.evaluate("window.__printCalls") == prev_prints + 1
                        assert "Sparring Gauntlet Delta Replay" in page.locator("#studio-print-sheet").inner_html()

                        page.locator("#btn-sparring-restart").click()
                        assert "Round 1 of 3" in page.locator("#sparring-round-badge").inner_text()
                        assert not page.locator("#sparring-delta-replay").is_visible()

                        # Track C4: Custom Scenario Builder (create -> launch -> localStorage persistence -> clean delete)
                        page.locator("#custom-scenario-details summary").click()
                        page.fill("#cs-label", "Series B Lead Investor")
                        page.select_option("#cs-engine", "Engine 2 · Frame Control & Persuasion")
                        page.fill("#cs-opening-trap", "False binary on burn rate vs growth")
                        page.fill("#cs-target-play", "Separate unit economics from R&D investment")
                        page.fill("#cs-opening-prompt", "Your burn doubled last quarter—are you reckless with capital or hiding churn?")
                        page.fill("#cs-followup-prompt", "Give me one concrete cohort retention number from Q3.")
                        page.fill("#cs-interruption-prompt", "Stop—skip the vision slide and answer the burn question directly.")
                        page.fill("#cs-keywords", "separate, cohort, retention, unit")
                        page.locator("#btn-cs-save").click()
                        assert "★ Series B Lead Investor" in page.locator("#sparring-persona-bar").inner_text()
                        assert "Your burn doubled last quarter" in page.locator("#sparring-prompt-box").inner_text()
                        custom_saved_count = page.evaluate(
                            "(JSON.parse(localStorage.getItem('speaking_practice_studio_state_v1'))?.customSparringScenarios || []).length"
                        )
                        assert custom_saved_count == 1, f"Expected 1 custom scenario persisted, got {custom_saved_count}"
                        page.locator("#btn-cs-delete").click()
                        assert "Series B Lead Investor" not in page.locator("#sparring-persona-bar").inner_text()
                        custom_after_delete = page.evaluate(
                            "(JSON.parse(localStorage.getItem('speaking_practice_studio_state_v1'))?.customSparringScenarios || []).length"
                        )
                        assert custom_after_delete == 0, f"Expected 0 custom scenarios after delete, got {custom_after_delete}"

                        # Log practice record and verify acoustic_observation is attached
                        # Campaign 5 Track 2b (1280px): Acoustic Mirror Arena Target Bands + 0 overflow
                        assert page.locator("#acoustic-arena-select option").count() == 4
                        band_card_1280 = page.locator("#acoustic-target-band-card").inner_text()
                        assert "Provisional" in band_card_1280 and "WPM Arena IQR" in band_card_1280
                        assert "Confidence score" not in band_card_1280 and "Charisma score" not in band_card_1280
                        page.select_option("#acoustic-arena-select", "executive_qa")
                        assert "Executive Q&A" in page.locator("#acoustic-target-band-card").inner_text()
                        overflow_ac_1280 = page.evaluate("document.documentElement.scrollWidth > window.innerWidth + 1")
                        assert not overflow_ac_1280, "Horizontal overflow on Acoustic Arena Target Bands at width=1280"

                        page.fill("#log-worked", "Paused 1.5 seconds before stating my recommendation.")
                        page.fill("#log-friction", "Spoke slightly fast during the example.")
                        page.fill("#log-revision", "Slow down on the final sentence.")
                        page.locator('#practice-log-form button[type="submit"]').click()
                        has_acoustic = page.evaluate(
                            "Boolean(JSON.parse(localStorage.getItem('speaking_practice_studio_state_v1')).practiceRecords[0]?.acoustic_observation)"
                        )
                        assert has_acoustic, "Expected acoustic_observation attached to practice record"

                        # Campaign 5 Track 1 (1280px): Red-Team My Talk + 5 Attacks + 1-Click Sparring Arena Load
                        page.locator("#tab-diagnose").click()
                        page.locator("#btn-rt-sample-policy").click()
                        page.locator("#btn-rt-scan").click()
                        assert page.locator("#red-team-results").is_visible()
                        rt_banner_1280 = page.locator("#rt-epistemic-banner").inner_text()
                        assert "Provisional" in rt_banner_1280 and "0/18" in rt_banner_1280
                        assert page.locator("#rt-vuln-summary .rt-vuln-tile").count() == 3
                        assert page.locator("#rt-attacks-list .rt-attack-card").count() == 5
                        rt_attacks_txt_1280 = page.locator("#rt-attacks-list").inner_text()
                        assert "Track A" in rt_attacks_txt_1280 and "Track B" in rt_attacks_txt_1280
                        overflow_rt_1280 = page.evaluate("document.documentElement.scrollWidth > window.innerWidth + 1")
                        assert not overflow_rt_1280, "Horizontal overflow on Red-Team My Talk at width=1280"

                        page.locator("#btn-rt-load-sparring").click()
                        assert page.locator("#view-practice.is-active").is_visible()
                        assert "Round 1 of 5" in page.locator("#sparring-round-badge").inner_text()
                        rt_runs_cnt = page.evaluate(
                            "(JSON.parse(localStorage.getItem('speaking_practice_studio_state_v1'))?.redTeamRuns || []).length"
                        )
                        assert rt_runs_cnt >= 1, f"Expected >=1 redTeamRuns persisted, got {rt_runs_cnt}"

                        # 5. Check Missions & Sprint + Listener Check (partial alignment -> Adaptive Queue priority)
                        page.locator("#tab-missions").click()
                        assert page.locator("#missions-list input[data-mission]").count() == 10
                        page.select_option("#listener-move-select", "6")
                        page.fill("#listener-restatement", "They heard part of my recommendation.")
                        page.select_option("#listener-clarity", "partial")
                        page.locator('#listener-check-form button[type="submit"]').click()

                        # Verify Adaptive Queue promotes Move #6 as Partial Match
                        page.locator("#tab-practice").click()
                        queue_text = page.locator("#adaptive-queue-list").inner_text()
                        assert "Partial Match" in queue_text and "Move #6" in queue_text
                        page.locator('#adaptive-queue-list [data-load-adaptive="6"]').click()
                        assert page.locator("#lab-approach-select").input_value() == "6"

                        # 6. Check Progress & Ledger displays all 3 records (full talk + lab rep + listener check)
                        page.locator("#tab-ledger").click()
                        assert page.locator("#ledger-list .ledger-row").count() == 3

                        # Campaign 5 Track 3 (1280px): 5-Engine SVG Skill Radar & 14-Day Mastery Plan + checkoff persistence
                        assert page.locator("#mastery-tracker-panel").is_visible()
                        assert page.locator("#mt-radar-svg-wrap svg polygon").count() >= 2
                        assert page.locator("#mt-engine-breakdown .mt-engine-row").count() == 5
                        assert page.locator("#mt-plan-grid .mt-day-card").count() == 14
                        assert "0/18" in page.locator("#mt-focus-summary").inner_text()
                        page.locator('#mt-plan-grid input[data-mt-day="day_1"]').check()
                        assert "1 / 14 days checked" in page.locator("#mt-plan-progress").inner_text()
                        mt_persisted_1280 = page.evaluate(
                            "Boolean(JSON.parse(localStorage.getItem('speaking_practice_studio_state_v1'))?.masteryPlanChecks?.day_1)"
                        )
                        assert mt_persisted_1280, "Expected masteryPlanChecks.day_1 persisted at width=1280"
                        overflow_mt_1280 = page.evaluate("document.documentElement.scrollWidth > window.innerWidth + 1")
                        assert not overflow_mt_1280, "Horizontal overflow on Mastery Tracker at width=1280"

                        # Campaign 3 Track 3: Full State Backup Envelope Export & Round-Trip Restore
                        with page.expect_download() as dl_info:
                            page.locator("#btn-export-backup").click()
                        dl = dl_info.value
                        dl_path = dl.path()
                        assert dl_path is not None, "Expected downloaded backup file path"
                        exported_envelope = json.loads(Path(dl_path).read_text(encoding="utf-8"))
                        assert exported_envelope.get("backup_type") == "speaking_practice_studio_full_state"
                        assert exported_envelope.get("schema_version") == "2.6"
                        assert exported_envelope.get("storage_key") == "speaking_practice_studio_state_v1"
                        assert len(exported_envelope.get("state", {}).get("practiceRecords", [])) >= 2
                        assert len(exported_envelope.get("state", {}).get("speechDiagnostics", [])) == 1
                        assert len(exported_envelope.get("state", {}).get("warRoomBriefs", [])) == 1
                        assert len(exported_envelope.get("state", {}).get("redTeamRuns", [])) >= 1
                        assert exported_envelope.get("state", {}).get("masteryPlanChecks", {}).get("day_1") is True
                        assert page.locator("#backup-restore-status").is_visible()

                        # Inject a custom sparring scenario + clear localStorage, then restore from backup envelope
                        exported_envelope["state"]["customSparringScenarios"] = [
                            {
                                "id": "custom_restore_test",
                                "isCustom": True,
                                "label": "Restored Board Chair",
                                "engine": "Engine 2 · Frame Control & Persuasion",
                                "rounds": [
                                    {
                                        "trap": "Restored trap",
                                        "prompt": "Restored prompt?",
                                        "interruption_prompt": "Answer now.",
                                        "target_play": "Separate premise.",
                                        "model_response": "Two separate points.",
                                        "trap_keywords": ["separate"],
                                    }
                                ],
                            }
                        ]
                        restore_payload = json.dumps(exported_envelope, indent=2).encode("utf-8")
                        page.evaluate("localStorage.removeItem('speaking_practice_studio_state_v1')")
                        page.locator("#input-import-backup").set_input_files(
                            {
                                "name": "speaking-studio-backup.json",
                                "mimeType": "application/json",
                                "buffer": restore_payload,
                            }
                        )
                        assert page.locator("#backup-restore-status").is_visible()
                        restore_status_txt = page.locator("#backup-restore-status").inner_text()
                        assert "Restored full Studio state" in restore_status_txt
                        assert page.locator("#ledger-list .ledger-row").count() == 3
                        restored_custom = page.evaluate(
                            "(JSON.parse(localStorage.getItem('speaking_practice_studio_state_v1'))?.customSparringScenarios || []).length"
                        )
                        assert restored_custom == 1, f"Expected 1 restored custom sparring scenario, got {restored_custom}"

                        # 7. Check Validation Workbench tab renders review links, 18-job matrix, and 15 novel candidates
                        page.locator("#tab-validation").click()
                        assert page.locator("#view-validation.is-active").is_visible()
                        assert page.locator('a[href="./pattern-review-wave-2.html"]').is_visible()
                        assert page.locator("#promotion-matrix-list .plan-item").count() == 18
                        assert page.locator("#novel-candidates-grid .item-card").count() == 15

                        # 8. Check PWA manifest, service worker activation, and SW v18 cache name
                        manifest_ok = page.evaluate(
                            "fetch('./manifest.webmanifest').then(r => r.json()).then(m => m.name === 'Speaking Practice Studio')"
                        )
                        assert manifest_ok, "PWA manifest failed validation"
                        sw_ok = page.evaluate(
                            "'serviceWorker' in navigator ? navigator.serviceWorker.ready.then(reg => Boolean(reg.active)) : false"
                        )
                        assert sw_ok, "PWA service worker failed to activate"
                        sw_src = (ROOT / "site/sw.js").read_text(encoding="utf-8")
                        assert "speaking-practice-studio-v18" in sw_src, "Expected site/sw.js to contain speaking-practice-studio-v18"
                        assert "./red-team-coach.js" in sw_src and "./mastery-tracker.js" in sw_src, "Expected site/sw.js to precache Campaign 5 modules"
                        assert "./teleprompter-coach.js" in sw_src and "./workbook.html" in sw_src, "Expected site/sw.js to precache Campaign 6 assets"
                        assert "./domains.html" in sw_src and "./course-editorial.css" in sw_src, "Expected site/sw.js to precache Campaign 8 assets"
                        assert "./roleplay.html" in sw_src, "Expected site/sw.js to precache Campaign 9 ./roleplay.html"
                        assert "./companies.html" in sw_src, "Expected site/sw.js to precache Campaign 10 ./companies.html"

                    # 9. Verify standalone shareable 2-minute listener check page
                    open_page(
                        f"http://127.0.0.1:{port}/site/listener-check.html?move=3&job=answer_or_response&room=Meetings&speaker=Alex"
                    )
                    page.wait_for_selector("#context-text", timeout=10000)
                    overflow_lc = page.evaluate("document.documentElement.scrollWidth > window.innerWidth + 1")
                    assert not overflow_lc, f"Horizontal overflow on listener-check.html at width={width}"
                    assert "Move #3" in page.locator("#context-text").inner_text()
                    if width == 1280:
                        page.fill("#lc-main-point", "Prioritize the Q3 migration before adding features.")
                        page.fill("#lc-clarity-friction", "Opening recommendation was crisp; timeline detail was brief.")
                        page.fill("#lc-next-step", "Confirm owner by Thursday.")
                        page.check("#lc-consent")
                        page.locator('#standalone-listener-form button[type="submit"]').click()
                        assert page.locator("#lc-output-panel").is_visible()
                        assert "Prioritize the Q3 migration" in page.locator("#lc-summary-text").inner_text()

                    # 10. Verify Human Pilot & Reviewer Launch Kit (site/pilot-kit.html) — Track D
                    open_page(f"http://127.0.0.1:{port}/site/pilot-kit.html")
                    page.wait_for_selector("#cohort-packet-panel", timeout=10000)
                    overflow_pk = page.evaluate("document.documentElement.scrollWidth > window.innerWidth + 1")
                    assert not overflow_pk, f"Horizontal overflow on pilot-kit.html at width={width}"
                    assert page.locator("#cohort-packet-panel").is_visible()
                    assert page.locator('.studio-header a[href="./index.html"]').is_visible()
                    assert page.locator("#cohort-job-select option").count() == 19  # all_18 + 18 jobs
                    assert page.locator("#rev-job option").count() == 18
                    assert page.locator("#bl-listener-id").is_visible()
                    if width == 1280:
                        # Cohort Packet exports: JSON, CSV, Markdown
                        page.locator("#btn-export-cohort-json").click()
                        assert page.locator("#pilot-preview-panel").is_visible()
                        assert "horizon3_pilot_cohort_packet" in page.locator("#pilot-preview-json").inner_text()

                        page.locator("#btn-export-cohort-csv").click()
                        assert "blinding_id,role,canonical_job" in page.locator("#pilot-preview-json").inner_text()

                        page.locator("#btn-export-cohort-md").click()
                        md_preview = page.locator("#pilot-preview-json").inner_text()
                        assert "Target Communication Job Definitions" in md_preview
                        assert "Coordinator-Only Blinding Key" in md_preview

                        # Existing Flow A: Independent Reviewer export
                        page.fill("#rev-id", "rev-smoke-01")
                        page.fill("#rev-notes", "Examples and non-fit boundaries hold clearly.")
                        page.locator('#reviewer-export-form button[type="submit"]').click()
                        assert page.locator("#pilot-preview-panel").is_visible()
                        assert "independent_review_record" in page.locator("#pilot-preview-json").inner_text()

                        # Flow C: Blinded Listener export with optional #bl-listener-id
                        page.fill("#bl-listener-id", "cohort-2026-q4-LST-01")
                        page.fill("#bl-stimulus", "STIM-opening-X")
                        page.fill("#bl-recall", "Opening established one clear recommendation within ten seconds.")
                        page.check("#bl-consent")
                        page.locator('#blinded-export-form button[type="submit"]').click()
                        bl_preview = page.locator("#pilot-preview-json").inner_text()
                        assert "blinded_listener_outcome" in bl_preview
                        assert "cohort-2026-q4-LST-01" in bl_preview

                    # 10b. Verify Standalone Offline Field Workbook (site/workbook.html) at BOTH 390px & 1280px
                    open_page(f"http://127.0.0.1:{port}/site/workbook.html")
                    page.wait_for_selector("#wb-flashcard-stage", timeout=10000)
                    overflow_wb = page.evaluate("document.documentElement.scrollWidth > window.innerWidth + 1")
                    assert not overflow_wb, f"Horizontal overflow on workbook.html at width={width}"
                    wb_epistemic = page.locator("#wb-epistemic-banner").inner_text()
                    assert "Provisional" in wb_epistemic and "0/18" in wb_epistemic
                    assert page.locator("main.workbook-main").is_visible()
                    for nav_href in ("./index.html", "./domains.html", "./companies.html", "./studio.html", "./roleplay.html", "./workbook.html", "./pilot-kit.html", "./speaking-practice.html"):
                        assert page.locator(f'.studio-header a[href="{nav_href}"]').first.is_visible(), (
                            f"Missing unified nav link {nav_href} on workbook.html at width={width}"
                        )
                    assert page.locator("#wb-prosody-grid [data-wb-arena]").count() == 4
                    assert page.locator("#wb-engines-grid [data-wb-engine]").count() == 5
                    assert page.locator("#wb-playbooks-grid [data-wb-playbook]").count() == 15
                    assert page.locator("#wb-transitions-tbody tr").count() >= 6
                    assert page.locator("#wb-moves-grid [data-wb-move]").count() == 27
                    assert page.locator("#wb-everyday-domains-section").is_visible()
                    assert page.locator("#wb-everyday-domains-grid [data-wb-domain]").count() == 4
                    assert page.locator("#wb-applied-domains-section").is_visible()
                    assert page.locator("#wb-applied-domains-grid [data-wb-domain]").count() == 4
                    assert not page.locator("#wb-flashcard-stage").evaluate("el => el.classList.contains('is-flipped')")
                    page.locator("#btn-wb-flip").click()
                    assert page.locator("#wb-flashcard-stage").evaluate("el => el.classList.contains('is-flipped')")
                    assert "Counter-Move" in page.locator("#wb-fc-body").inner_text()
                    page.locator("#btn-wb-got-it").click()
                    wb_mastery_saved = page.evaluate(
                        "Object.values(JSON.parse(localStorage.getItem('speaking_workbook_flashcards_v1') || '{}')).includes('got_it')"
                    )
                    assert wb_mastery_saved, f"Expected workbook flashcard mastery persisted at width={width}"
                    wb_summary_txt = page.locator("#wb-mastery-summary").inner_text()
                    assert "1 / 63" in wb_summary_txt, f"Expected '1 / 63' in workbook mastery summary, got: {wb_summary_txt}"
                    wb_html_src = (ROOT / "site/workbook.html").read_text(encoding="utf-8")
                    assert "@media print" in wb_html_src and ".workbook-main" in wb_html_src

                    # 11. Verify Atlas Landing & Onboarding Funnel (site/index.html) at both 390px & 1280px
                    open_page(f"http://127.0.0.1:{port}/site/index.html")
                    page.wait_for_selector("#atlas-epistemic-strip", timeout=10000)
                    overflow_idx = page.evaluate("document.documentElement.scrollWidth > window.innerWidth + 1")
                    assert not overflow_idx, f"Horizontal overflow on index.html at width={width}"
                    epistemic_txt = page.locator("#atlas-epistemic-strip").inner_text()
                    assert "Provisional" in epistemic_txt and "0/18" in epistemic_txt
                    idx_body_lower = page.evaluate("document.body.innerText.toLowerCase()")
                    assert "campaign 2" not in idx_body_lower, f"Stale 'Campaign 2' text found on index.html at width={width}"
                    assert "ten complementary" not in idx_body_lower, f"Stale 'ten complementary' text found on index.html at width={width}"
                    assert page.locator('.topnav a[href="./domains.html"]').is_visible()
                    assert page.locator('.topnav a[href="./companies.html"]').is_visible()
                    assert page.locator('.topnav a[href="./studio.html"]').is_visible()
                    assert page.locator('.topnav a[href="./roleplay.html"]').is_visible()
                    assert page.locator('.topnav a[href="./pilot-kit.html"]').is_visible()
                    assert page.locator('.topnav a[href="./workbook.html"]').is_visible()
                    assert page.locator('.hero-actions a[href="./domains.html"]').is_visible()
                    assert page.locator('.hero-actions a[href="./companies.html"]').is_visible()
                    assert page.locator('.hero-actions a[href="./studio.html"]').is_visible()
                    assert page.locator('.hero-actions a[href="./roleplay.html"]').is_visible()
                    assert page.locator('.hero-actions a[href="./pilot-kit.html"]').is_visible()
                    assert page.locator('.hero-actions a[href="./workbook.html"]').is_visible()
                    assert page.locator("#onboarding-funnel").is_visible()
                    ql_cards = page.locator("#quick-launch-showcase a.ql-card")
                    assert ql_cards.count() == 8, f"Expected 8 Quick-Launch cards on index.html, got {ql_cards.count()}"
                    expected_ql_hrefs = [
                        "./studio.html?view=library&subtab=master",
                        "./studio.html?view=library&subtab=masterclasses",
                        "./studio.html?view=library&subtab=proofs",
                        "./studio.html?view=diagnose&panel=red-team",
                        "./studio.html?view=practice&panel=sparring&persona=congress_chair",
                        "./studio.html?view=practice&panel=teleprompter&preset=executive_qa",
                        "./workbook.html",
                        "./pilot-kit.html",
                    ]
                    actual_ql_hrefs = [ql_cards.nth(i).get_attribute("href") for i in range(8)]
                    assert actual_ql_hrefs == expected_ql_hrefs, (
                        f"Quick-Launch href mismatch on index.html: {actual_ql_hrefs} != {expected_ql_hrefs}"
                    )
                    idx_svg_box = page.locator("#five-engine-os-svg").bounding_box()
                    assert idx_svg_box and idx_svg_box["width"] > 0 and idx_svg_box["height"] > 0, (
                        f"Expected non-zero bounding box for #five-engine-os-svg at width={width}, got {idx_svg_box}"
                    )

                    # 12. Verify Studio Deep-Link Query Parameters at both 390px & 1280px
                    deep_link_cases = [
                        (
                            "?view=library&subtab=master",
                            lambda p: (
                                p.locator("#view-library.is-active").is_visible()
                                and p.locator('[data-subtab="master"].is-active').is_visible()
                            ),
                        ),
                        (
                            "?view=library&subtab=master&playbook=bluf-zoom-sandwich",
                            lambda p: (
                                p.locator("#view-library.is-active").is_visible()
                                and p.locator("#study-drawer").is_visible()
                                and "bluf" in p.locator("#study-drawer").inner_text().lower()
                            ),
                        ),
                        (
                            "?view=library&subtab=masterclasses&mc=mc-03-senate-blinken-fy25",
                            lambda p: (
                                p.locator("#view-library.is-active").is_visible()
                                and p.locator("#masterclass-viewer-panel").is_visible()
                                and "blinken" in p.locator("#masterclass-viewer-panel").inner_text().lower()
                            ),
                        ),
                        (
                            "?view=library&subtab=proofs",
                            lambda p: (
                                p.locator("#view-library.is-active").is_visible()
                                and p.locator('[data-subtab="proofs"].is-active').is_visible()
                                and p.locator("#proof-arena-select").is_visible()
                            ),
                        ),
                        (
                            "?view=diagnose&panel=red-team",
                            lambda p: (
                                p.locator("#view-diagnose.is-active").is_visible()
                                and p.locator("#red-team-coach-panel").is_visible()
                            ),
                        ),
                        (
                            "?view=practice&panel=sparring&persona=congress_chair",
                            lambda p: (
                                p.locator("#view-practice.is-active").is_visible()
                                and p.locator("#sparring-arena-panel").is_visible()
                                and p.locator('#sparring-persona-bar [data-persona="congress_chair"].btn-dark').is_visible()
                            ),
                        ),
                        (
                            "?view=practice&panel=teleprompter&preset=executive_qa",
                            lambda p: (
                                p.locator("#view-practice.is-active").is_visible()
                                and p.locator("#teleprompter-coach-panel").is_visible()
                                and p.locator("#tp-arena-select").input_value() == "executive_qa"
                            ),
                        ),
                        (
                            "?flight=negotiation_deal_closing",
                            lambda p: (
                                p.locator("#flight-simulator-bar").is_visible()
                                and p.locator("#flight-sim-dock").is_visible()
                                and "negotiation" in p.locator("#flight-dock-label").inner_text().lower()
                            ),
                        ),
                        (
                            "?view=practice&panel=sparring&persona=deal_negotiator",
                            lambda p: (
                                p.locator("#view-practice.is-active").is_visible()
                                and p.locator("#sparring-arena-panel").is_visible()
                                and p.locator('#sparring-persona-bar [data-persona="deal_negotiator"].btn-dark').is_visible()
                            ),
                        ),
                        (
                            "?view=diagnose&panel=war-room&arena=crisis_conflict_1on1",
                            lambda p: (
                                p.locator("#view-diagnose.is-active").is_visible()
                                and p.locator("#war-room-brief-panel").is_visible()
                                and p.locator("#wr-event-type").input_value() == "crisis_conflict_1on1"
                            ),
                        ),
                        (
                            "?view=diagnose&panel=red-team&arena=investor_interview_pitch",
                            lambda p: (
                                p.locator("#view-diagnose.is-active").is_visible()
                                and p.locator("#red-team-coach-panel").is_visible()
                                and p.locator("#rt-sample-select").input_value() == "investor_interview_pitch"
                            ),
                        ),
                        (
                            "?flight=sales_discovery_objections",
                            lambda p: (
                                p.locator("#flight-simulator-bar").is_visible()
                                and p.locator("#flight-sim-dock").is_visible()
                                and "sales" in p.locator("#flight-dock-label").inner_text().lower()
                            ),
                        ),
                        (
                            "?view=practice&panel=sparring&persona=nontechnical_ceo_review",
                            lambda p: (
                                p.locator("#view-practice.is-active").is_visible()
                                and p.locator("#sparring-arena-panel").is_visible()
                                and p.locator('#sparring-persona-bar [data-persona="nontechnical_ceo_review"].btn-dark').is_visible()
                            ),
                        ),
                        (
                            "?view=diagnose&panel=war-room&arena=teaching_mentoring_feedback",
                            lambda p: (
                                p.locator("#view-diagnose.is-active").is_visible()
                                and p.locator("#war-room-brief-panel").is_visible()
                                and p.locator("#wr-event-type").input_value() == "teaching_mentoring_feedback"
                            ),
                        ),
                        (
                            "?view=diagnose&panel=red-team&arena=ceremonial_tribute_speech",
                            lambda p: (
                                p.locator("#view-diagnose.is-active").is_visible()
                                and p.locator("#red-team-coach-panel").is_visible()
                                and p.locator("#rt-sample-select").input_value() == "ceremonial_tribute_speech"
                            ),
                        ),
                    ]
                    for query_str, check_fn in deep_link_cases:
                        open_page(f"http://127.0.0.1:{port}/site/studio.html{query_str}")
                        page.wait_for_selector("#epistemic-summary", timeout=10000)
                        overflow_dl = page.evaluate("document.documentElement.scrollWidth > window.innerWidth + 1")
                        assert not overflow_dl, f"Horizontal overflow on studio.html{query_str} at width={width}"
                        assert check_fn(page), f"Studio deep-link check failed for {query_str} at width={width}"

                    # 13. Verify Curriculum & Units 1–6 (site/curriculum.html & site/unit-1..6.html) at both 390px & 1280px
                    unit_studio_links = {
                        "unit-1.html": [
                            "./studio.html?view=library&subtab=master&playbook=bluf-zoom-sandwich",
                            "./studio.html?view=library&subtab=masterclasses&mc=mc-06-debate-2020-trump-biden",
                            "./studio.html?view=practice&panel=sparring&persona=board_cfo",
                            "./studio.html?view=practice&panel=teleprompter&preset=executive_qa",
                        ],
                        "unit-2.html": [
                            "./studio.html?view=library&subtab=master&playbook=congressional-witness-two-track",
                            "./studio.html?view=library&subtab=masterclasses&mc=mc-03-senate-blinken-fy25",
                            "./studio.html?view=practice&panel=sparring&persona=congress_chair",
                            "./studio.html?view=practice&panel=teleprompter&preset=courtroom_cross_exam",
                        ],
                        "unit-3.html": [
                            "./studio.html?view=library&subtab=master&playbook=anaphora-quiet-drop-close",
                            "./studio.html?view=library&subtab=masterclasses&mc=mc-08-speech-lbj-voting-rights",
                            "./studio.html?view=practice&panel=sparring&persona=oxford_debate",
                            "./studio.html?view=practice&panel=teleprompter&preset=motivational_keynote",
                        ],
                        "unit-4.html": [
                            "./studio.html?view=library&subtab=master&playbook=tension-release-ladder",
                            "./studio.html?view=library&subtab=masterclasses&mc=mc-07-speech-jfk-rice-moon",
                            "./studio.html?view=practice&panel=sparring&persona=scotus_counsel",
                            "./studio.html?view=practice&panel=teleprompter&preset=motivational_keynote",
                        ],
                        "unit-5.html": [
                            "./studio.html?view=library&subtab=master&playbook=elephant-first-hostile-reset",
                            "./studio.html?view=library&subtab=masterclasses&mc=mc-05-debate-2012-obama-romney",
                            "./studio.html?view=practice&panel=sparring&persona=hostile_journalist",
                            "./studio.html?view=practice&panel=teleprompter&preset=standup_storytelling",
                        ],
                        "unit-6.html": [
                            "./studio.html?view=library&subtab=master&playbook=story-mirror-call-arc",
                            "./studio.html?view=library&subtab=masterclasses&mc=mc-07-speech-jfk-rice-moon",
                            "./studio.html?view=practice&panel=sparring&persona=oxford_debate",
                            "./studio.html?view=practice&panel=teleprompter&preset=standup_storytelling",
                        ],
                    }
                    for course_page in ("curriculum.html", "unit-1.html", "unit-2.html", "unit-3.html", "unit-4.html", "unit-5.html", "unit-6.html"):
                        open_page(f"http://127.0.0.1:{port}/site/{course_page}")
                        page.wait_for_selector(".c7-unit-deep-dive", timeout=10000)
                        overflow_course = page.evaluate("document.documentElement.scrollWidth > window.innerWidth + 1")
                        assert not overflow_course, f"Horizontal overflow on {course_page} at width={width}"
                        for nav_href in ("./index.html", "./domains.html", "./companies.html", "./studio.html", "./roleplay.html", "./workbook.html", "./pilot-kit.html", "./speaking-practice.html"):
                            assert page.locator(f'.c7-topnav a[href="{nav_href}"]').first.is_visible(), (
                                f"Missing unified nav link {nav_href} on {course_page} at width={width}"
                            )
                        assert page.locator(".c7-unit-deep-dive").is_visible(), (
                            f"Deep Why section not visible on {course_page} at width={width}"
                        )
                        assert page.locator(".c7-why-step").count() == 5, (
                            f"Expected 5 Deep Why steps on {course_page} at width={width}"
                        )
                        course_svg_box = page.locator(".c7-diagram-frame svg").first.bounding_box()
                        assert course_svg_box and course_svg_box["width"] > 0 and course_svg_box["height"] > 0, (
                            f"Expected non-zero SVG bounding box on {course_page} at width={width}, got {course_svg_box}"
                        )
                        if course_page in unit_studio_links:
                            root_children = page.evaluate("(document.getElementById('root')?.children || []).length")
                            assert root_children >= 1, (
                                f"Expected #root React app mounted on {course_page} at width={width}, got {root_children} children"
                            )
                            action_links = page.locator('.c7-practice-strip a[href^="./studio.html?"]')
                            assert action_links.count() == 4, (
                                f"Expected 4 'Practice This Unit Live' links on {course_page} at width={width}, got {action_links.count()}"
                            )
                            actual_unit_hrefs = [action_links.nth(i).get_attribute("href") for i in range(4)]
                            assert actual_unit_hrefs == unit_studio_links[course_page], (
                                f"Studio deep-link mismatch on {course_page}: {actual_unit_hrefs} != {unit_studio_links[course_page]}"
                            )

                    # 14. Verify Readable Course Book (site/speaking-practice.html) at both 390px & 1280px
                    open_page(f"http://127.0.0.1:{port}/site/speaking-practice.html")
                    page.wait_for_selector(".jump-index", timeout=10000)
                    overflow_sp = page.evaluate("document.documentElement.scrollWidth > window.innerWidth + 1")
                    assert not overflow_sp, f"Horizontal overflow on speaking-practice.html at width={width}"
                    for nav_href in ("./index.html", "./domains.html", "./companies.html", "./studio.html", "./roleplay.html", "./workbook.html", "./pilot-kit.html", "./speaking-practice.html"):
                        assert page.locator(f'nav.top a[href="{nav_href}"]').first.is_visible(), (
                            f"Missing unified nav link {nav_href} on speaking-practice.html at width={width}"
                        )
                    assert page.locator(".jump-index").is_visible(), f".jump-index not visible at width={width}"
                    jump_box = page.locator(".jump-index").bounding_box()
                    assert jump_box and jump_box["height"] < 64, (
                        f"Expected collapsed .jump-index height < 64px at width={width}, got {jump_box}"
                    )
                    drill_strips = page.locator(".drill-in-studio")
                    assert drill_strips.count() == 27, (
                        f"Expected 27 .drill-in-studio strips on speaking-practice.html, got {drill_strips.count()}"
                    )
                    assert page.locator('.drill-in-studio a[href^="./studio.html?"]').count() >= 27, (
                        f"Expected Studio deep links inside .drill-in-studio at width={width}"
                    )

                    # 15. Verify Illustrated Domains Showcase (site/domains.html) at both 390px & 1280px
                    open_page(f"http://127.0.0.1:{port}/site/domains.html")
                    page.wait_for_selector("#domains-epistemic-banner", timeout=10000)
                    overflow_dom = page.evaluate("document.documentElement.scrollWidth > window.innerWidth + 1")
                    assert not overflow_dom, f"Horizontal overflow on domains.html at width={width}"
                    dom_epistemic = page.locator("#domains-epistemic-banner").inner_text()
                    assert "Provisional" in dom_epistemic and "0/18" in dom_epistemic, (
                        f"Missing provisional 0/18 notice on domains.html at width={width}: {dom_epistemic}"
                    )
                    for nav_href in ("./index.html", "./domains.html", "./companies.html", "./studio.html", "./roleplay.html", "./workbook.html", "./pilot-kit.html", "./speaking-practice.html"):
                        assert page.locator(f'.c7-topnav a[href="{nav_href}"]').first.is_visible(), (
                            f"Missing unified nav link {nav_href} on domains.html at width={width}"
                        )
                    assert page.locator("#fourteen-arena-overview-grid .c8-arena-card").count() == 14, (
                        f"Expected 14 arena overview cards on domains.html at width={width}"
                    )
                    for svg_id in (
                        "#svg-negotiation-anchor",
                        "#svg-deescalation-curve",
                        "#svg-proof-triangle",
                        "#svg-impromptu-bridge",
                        "#svg-sales-funnel",
                        "#svg-tech-exec-ladder",
                        "#svg-feedback-matrix",
                        "#svg-ceremonial-arc",
                    ):
                        svg_box = page.locator(svg_id).bounding_box()
                        assert svg_box and svg_box["width"] > 0 and svg_box["height"] > 0, (
                            f"Expected non-zero bounding box for {svg_id} on domains.html at width={width}, got {svg_box}"
                        )
                    assert page.locator('a[href^="./studio.html?"]').count() >= 46, (
                        f"Expected >= 46 direct Studio deep links on domains.html at width={width}"
                    )

                    # 16. Verify Live 2-Person Partner Roleplay Mode (site/roleplay.html) at both 390px & 1280px
                    open_page(f"http://127.0.0.1:{port}/site/roleplay.html")
                    page.wait_for_selector("#rp-arena-select", timeout=10000)
                    overflow_rp = page.evaluate("document.documentElement.scrollWidth > window.innerWidth + 1")
                    assert not overflow_rp, f"Horizontal overflow on roleplay.html (Speaker View) at width={width}"
                    rp_epistemic = page.locator("#rp-epistemic-banner").inner_text()
                    assert "Provisional" in rp_epistemic and "0/18" in rp_epistemic, (
                        f"Missing provisional 0/18 notice on roleplay.html at width={width}: {rp_epistemic}"
                    )
                    for nav_href in ("./index.html", "./domains.html", "./companies.html", "./studio.html", "./roleplay.html", "./workbook.html", "./pilot-kit.html", "./speaking-practice.html"):
                        assert page.locator(f'.c7-topnav a[href="{nav_href}"]').first.is_visible(), (
                            f"Missing unified nav link {nav_href} on roleplay.html at width={width}"
                        )
                    assert page.locator("#rp-arena-select option").count() == 14, (
                        f"Expected 14 selectable arenas on roleplay.html at width={width}"
                    )
                    page.select_option("#rp-arena-select", "sales_discovery_objections")
                    assert "room 11" in page.locator("#rp-speaker-arena-tag").inner_text().lower()
                    assert len(page.locator("#rp-cue-opening").inner_text().strip()) > 10
                    assert len(page.locator("#rp-cue-prosody").inner_text().strip()) > 10
                    assert len(page.locator("#rp-cue-nonfit").inner_text().strip()) > 10

                    # Speaker View live timer starts and ticks
                    assert page.locator("#rp-speaker-view").is_visible()
                    assert not page.locator("#rp-partner-view").is_visible()
                    assert page.locator("#rp-timer-display").inner_text().strip() == "00:00"
                    page.locator("#rp-timer-start").click()
                    page.wait_for_function(
                        "document.getElementById('rp-timer-display')?.textContent?.trim() !== '00:00'",
                        timeout=4000,
                    )
                    page.locator("#rp-timer-pause").click()

                    # Toggle to Partner/Coach View
                    page.locator("#rp-btn-role-partner").click()
                    assert page.locator("#rp-partner-view").is_visible()
                    assert not page.locator("#rp-speaker-view").is_visible()
                    overflow_rp_partner = page.evaluate("document.documentElement.scrollWidth > window.innerWidth + 1")
                    assert not overflow_rp_partner, f"Horizontal overflow on roleplay.html (Partner View) at width={width}"
                    assert len(page.locator("#rp-trap-opener").inner_text().strip()) > 10
                    assert page.locator("#rp-trap-followups li").count() == 3

                    # Live interruption trigger increments and logs
                    assert page.locator("#rp-interrupt-count").inner_text().strip() == "0"
                    page.locator("#rp-interrupt-trigger").click()
                    assert page.locator("#rp-interrupt-count").inner_text().strip() == "1"
                    assert page.locator("#rp-interrupt-log li").count() == 1

                    # 4-gate Observer Scorecard interactive
                    assert page.locator("#rp-gate-list .rp-gate-row").count() == 4
                    gate1_pass = page.locator('#rp-gate-list button[data-gate="gate_opening_clarity"][data-status="pass"]')
                    gate3_work = page.locator('#rp-gate-list button[data-gate="gate_frame_recovery"][data-status="needs_work"]')
                    gate1_pass.click()
                    gate3_work.click()
                    assert gate1_pass.get_attribute("aria-pressed") == "true"
                    assert gate3_work.get_attribute("aria-pressed") == "true"
                    page.fill("#rp-observer-notes", "Clean discovery question before pricing; hold a 2-second pause on interruption.")

                    # Listener Check launch link carries valid move=, canonical job=, room= params
                    studio_data_obj = json.loads((ROOT / "site" / "studio-data.json").read_text(encoding="utf-8"))
                    valid_canonical_jobs = {j["canonical_job"] for j in studio_data_obj["communication_jobs"]}
                    assert len(valid_canonical_jobs) == 18, (
                        f"Expected 18 canonical jobs in studio-data.json, got {len(valid_canonical_jobs)}"
                    )
                    lc_href = page.locator("#rp-listener-link-partner").get_attribute("href")
                    assert lc_href and lc_href.startswith("./listener-check.html?"), f"Unexpected listener-check href: {lc_href}"
                    lc_qs = urllib.parse.parse_qs(urllib.parse.urlparse(lc_href).query)
                    assert lc_qs.get("move") and lc_qs["move"][0].isdigit(), f"Invalid move param in {lc_href}"
                    assert lc_qs.get("job") and lc_qs["job"][0] in valid_canonical_jobs, (
                        f"Non-canonical job param in {lc_href}: {lc_qs.get('job')}"
                    )
                    assert lc_qs.get("room") and "Sales" in lc_qs["room"][0], f"Invalid room param in {lc_href}"

                    # 1-click JSON export produces valid provisional observer scorecard with zero forbidden prosody keys
                    with page.expect_download() as dl_rp:
                        page.locator("#rp-export-json-btn").click()
                    rp_dl_path = dl_rp.value.path()
                    assert rp_dl_path is not None, "Expected downloaded roleplay scorecard JSON path"
                    rp_json_raw = Path(rp_dl_path).read_text(encoding="utf-8")
                    rp_payload = json.loads(rp_json_raw)
                    assert rp_payload.get("record_type") == "partner_roleplay_observer_scorecard"
                    assert rp_payload.get("epistemic_status") == "provisional"
                    assert rp_payload.get("promoted_jobs") == 0
                    assert rp_payload.get("arena_id") == "sales_discovery_objections"
                    assert rp_payload.get("interruptions_triggered") == 1
                    assert rp_payload.get("elapsed_seconds", 0) >= 1
                    assert rp_payload.get("gates", {}).get("gate_opening_clarity") == "pass"
                    assert rp_payload.get("gates", {}).get("gate_frame_recovery") == "needs_work"
                    assert len(rp_payload.get("gates", {})) == 4
                    for forbidden_key in (
                        "confidence_score",
                        "charisma_score",
                        "persuasion_score",
                        "authority_score",
                        "warmth_score",
                    ):
                        assert forbidden_key not in rp_json_raw, f"Forbidden prosody key {forbidden_key} found in roleplay export"

                    # Shareable URL encodes arena + custom prompt
                    custom_prompt_text = "Disarm the 30% discount demand without defending price."
                    page.fill("#rp-prompt-input", custom_prompt_text)
                    share_url = page.locator("#rp-share-url").inner_text().strip()
                    assert "arena=sales_discovery_objections" in share_url, f"Missing arena in share URL: {share_url}"
                    assert "prompt=" in share_url, f"Missing prompt in share URL: {share_url}"

                    # Switching arenas cleanly resets per-arena interruptions, scorecard gates, and notes
                    page.select_option("#rp-arena-select", "tech_to_exec_translation")
                    assert page.locator("#rp-interrupt-count").inner_text().strip() == "0"
                    assert page.locator("#rp-interrupt-log li").count() == 0
                    assert (
                        page.locator('#rp-gate-list button[data-gate="gate_opening_clarity"][data-status="unscored"]').get_attribute("aria-pressed")
                        == "true"
                    )
                    assert (
                        page.locator('#rp-gate-list button[data-gate="gate_frame_recovery"][data-status="unscored"]').get_attribute("aria-pressed")
                        == "true"
                    )
                    assert page.locator("#rp-observer-notes").input_value() == ""

                    # Navigating to shareable URL restores arena + custom prompt
                    open_page(share_url)
                    page.wait_for_selector("#rp-arena-select", timeout=10000)
                    overflow_rp_shared = page.evaluate("document.documentElement.scrollWidth > window.innerWidth + 1")
                    assert not overflow_rp_shared, f"Horizontal overflow on shared roleplay URL at width={width}"
                    assert page.locator("#rp-arena-select").input_value() == "sales_discovery_objections"
                    assert page.locator("#rp-prompt-input").input_value() == custom_prompt_text
                    page.locator("#rp-btn-role-speaker").click()
                    assert page.locator("#rp-speaker-custom-wrap").is_visible()
                    assert custom_prompt_text in page.locator("#rp-speaker-custom-text").inner_text()

                    # Object.prototype key in ?arena=toString produces 0 page errors and falls back cleanly to executive_qa
                    page_errors_before_proto = len(page_errors)
                    open_page(f"http://127.0.0.1:{port}/site/roleplay.html?arena=toString")
                    page.wait_for_selector("#rp-arena-select", timeout=10000)
                    assert len(page_errors) == page_errors_before_proto, (
                        f"Expected 0 page errors on ?arena=toString, got {page_errors[page_errors_before_proto:]}"
                    )
                    assert page.locator("#rp-arena-select").input_value() == "executive_qa", (
                        f"Expected ?arena=toString fallback to executive_qa, got {page.locator('#rp-arena-select').input_value()}"
                    )
                    overflow_rp_proto = page.evaluate("document.documentElement.scrollWidth > window.innerWidth + 1")
                    assert not overflow_rp_proto, f"Horizontal overflow on roleplay.html?arena=toString at width={width}"

                    # 17. Verify Company & Executive Communication Atlas (site/companies.html) at both 390px & 1280px
                    open_page(f"http://127.0.0.1:{port}/site/companies.html")
                    page.wait_for_selector("#company-selector-grid .co-company-btn", timeout=10000)
                    overflow_co = page.evaluate("document.documentElement.scrollWidth > window.innerWidth + 1")
                    assert not overflow_co, f"Horizontal overflow on companies.html at width={width}"
                    co_epistemic = page.locator("#companies-epistemic-banner").inner_text()
                    assert "Provisional" in co_epistemic and "0/18" in co_epistemic, (
                        f"Missing provisional 0/18 notice on companies.html at width={width}: {co_epistemic}"
                    )
                    for nav_href in (
                        "./index.html",
                        "./domains.html",
                        "./companies.html",
                        "./studio.html",
                        "./roleplay.html",
                        "./workbook.html",
                        "./pilot-kit.html",
                        "./speaking-practice.html",
                        "./curriculum.html",
                    ):
                        assert page.locator(f'.c7-topnav a[href="{nav_href}"]').first.is_visible(), (
                            f"Missing unified nav link {nav_href} on companies.html at width={width}"
                        )
                    assert page.locator('.c7-topnav a[href="./companies.html"]').first.get_attribute("aria-current") == "page", (
                        f"Expected aria-current='page' on ./companies.html nav link at width={width}"
                    )
                    for svg_id in ("#svg-company-engine-map", "#svg-company-theme-prevalence"):
                        co_svg_box = page.locator(svg_id).bounding_box()
                        assert co_svg_box and co_svg_box["width"] > 0 and co_svg_box["height"] > 0, (
                            f"Expected non-zero bounding box for {svg_id} on companies.html at width={width}, got {co_svg_box}"
                        )

                    atlas_companies = page.evaluate(
                        "(window.SPEAKING_STUDIO_DATA && window.SPEAKING_STUDIO_DATA.company_communication_atlas && window.SPEAKING_STUDIO_DATA.company_communication_atlas.companies) || []"
                    )
                    assert len(atlas_companies) >= 10, (
                        f"Expected >= 10 companies in SPEAKING_STUDIO_DATA.company_communication_atlas, got {len(atlas_companies)}"
                    )
                    total_co_cards = page.locator("#company-selector-grid .co-company-btn").count()
                    assert total_co_cards == len(atlas_companies) and total_co_cards >= 10, (
                        f"Expected {len(atlas_companies)} selectable company cards on companies.html, got {total_co_cards}"
                    )

                    # Interactive Sector / Engine / Theme filters & Reset
                    first_sector = atlas_companies[0]["sector"]
                    page.select_option("#filter-sector", first_sector)
                    sector_count = page.locator("#company-selector-grid .co-company-btn").count()
                    assert 1 <= sector_count < total_co_cards, (
                        f"Expected sector filter '{first_sector}' to narrow cards, got {sector_count}/{total_co_cards}"
                    )
                    assert not page.evaluate("document.documentElement.scrollWidth > window.innerWidth + 1"), (
                        f"Horizontal overflow after sector filter on companies.html at width={width}"
                    )
                    page.locator("#filter-reset").click()
                    assert page.locator("#company-selector-grid .co-company-btn").count() == total_co_cards

                    first_engine = atlas_companies[0]["dominant_engine"]
                    page.select_option("#filter-engine", first_engine)
                    engine_count = page.locator("#company-selector-grid .co-company-btn").count()
                    assert 1 <= engine_count < total_co_cards, (
                        f"Expected engine filter '{first_engine}' to narrow cards, got {engine_count}/{total_co_cards}"
                    )
                    assert not page.evaluate("document.documentElement.scrollWidth > window.innerWidth + 1"), (
                        f"Horizontal overflow after engine filter on companies.html at width={width}"
                    )
                    page.locator("#filter-reset").click()
                    assert page.locator("#company-selector-grid .co-company-btn").count() == total_co_cards

                    theme_options = page.eval_on_selector_all(
                        "#filter-theme option", "opts => opts.map(o => o.value).filter(v => v !== 'all')"
                    )
                    assert len(theme_options) >= 6, f"Expected >= 6 theme filter options, got {len(theme_options)}"
                    page.select_option("#filter-theme", theme_options[0])
                    theme_count = page.locator("#company-selector-grid .co-company-btn").count()
                    assert 1 <= theme_count <= total_co_cards, (
                        f"Expected theme filter '{theme_options[0]}' to show >= 1 card, got {theme_count}"
                    )
                    assert not page.evaluate("document.documentElement.scrollWidth > window.innerWidth + 1"), (
                        f"Horizontal overflow after theme filter on companies.html at width={width}"
                    )
                    page.locator("#filter-reset").click()
                    assert page.locator("#company-selector-grid .co-company-btn").count() == total_co_cards
                    assert f"Showing {total_co_cards} of {total_co_cards}" in page.locator("#companies-visible-count").inner_text()

                    # Interactive per-company dossier switcher
                    initial_company_name = page.locator("#dossier-company-name").inner_text().strip()
                    initial_spar_href = page.locator("#dossier-spar-link").get_attribute("href") or ""
                    initial_flight_href = page.locator("#dossier-flight-link").get_attribute("href") or ""
                    target_company = next(
                        (
                            c
                            for c in atlas_companies[1:]
                            if c.get("studio_deep_link") != initial_spar_href
                            or c.get("flight_deep_link") != initial_flight_href
                        ),
                        atlas_companies[1],
                    )
                    target_ticker = target_company["ticker"]
                    page.locator(f'#company-selector-grid .co-company-btn[data-ticker="{target_ticker}"]').click()
                    assert page.locator("#dossier-ticker").inner_text().strip() == target_ticker
                    updated_company_name = page.locator("#dossier-company-name").inner_text().strip()
                    assert updated_company_name != initial_company_name and updated_company_name == target_company["company"]
                    assert page.locator("#dossier-dimensions .co-dim-row").count() == 6
                    assert page.locator("#dossier-raw-rates .co-raw-pill").count() == 6
                    assert page.locator("#dossier-themes-chips .co-chip").count() >= 2
                    assert len(page.locator("#dossier-moves-summary").inner_text().strip()) > 20
                    assert len(page.locator("#dossier-spin-lens").inner_text().strip()) > 20
                    excerpt_cards = page.locator("#dossier-excerpts .co-excerpt-card")
                    assert excerpt_cards.count() >= 2, f"Expected >= 2 verbatim excerpts for {target_ticker}, got {excerpt_cards.count()}"
                    for ex_idx in range(excerpt_cards.count()):
                        card = excerpt_cards.nth(ex_idx)
                        assert len(card.locator(".co-excerpt-quote").inner_text().strip()) > 20
                        meta_txt = card.locator(".co-excerpt-meta").inner_text().strip()
                        assert "202" in meta_txt or "201" in meta_txt, f"Expected filing date in excerpt meta: {meta_txt}"
                        ex_url = card.locator("a.co-excerpt-link").get_attribute("href") or ""
                        assert ex_url.startswith("https://"), f"Expected https:// SEC source URL, got {ex_url}"
                    updated_spar_href = page.locator("#dossier-spar-link").get_attribute("href") or ""
                    updated_flight_href = page.locator("#dossier-flight-link").get_attribute("href") or ""
                    assert updated_spar_href.startswith("./studio.html?"), f"Unexpected spar deep-link: {updated_spar_href}"
                    assert updated_flight_href.startswith("./studio.html?"), f"Unexpected flight deep-link: {updated_flight_href}"
                    assert updated_spar_href != initial_spar_href or updated_flight_href != initial_flight_href, (
                        f"Expected Studio deep-link to update when switching from {initial_company_name} to {updated_company_name}"
                    )
                    assert not page.evaluate("document.documentElement.scrollWidth > window.innerWidth + 1"), (
                        f"Horizontal overflow after switching dossier to {target_ticker} at width={width}"
                    )

                    # Clicking Studio deep-link from company dossier lands cleanly on studio.html with expected persona active
                    spar_qs = urllib.parse.parse_qs(urllib.parse.urlparse(updated_spar_href).query)
                    expected_persona = spar_qs.get("persona", [""])[0]
                    assert expected_persona, f"Expected persona query param in {updated_spar_href}"
                    page.locator("#dossier-spar-link").click()
                    page.wait_for_selector("#epistemic-summary", timeout=10000)
                    assert page.locator("#view-practice.is-active").is_visible(), (
                        f"Expected Practice view active after clicking Studio deep-link {updated_spar_href} at width={width}"
                    )
                    assert page.locator("#sparring-arena-panel").is_visible()
                    assert page.locator(f'#sparring-persona-bar [data-persona="{expected_persona}"].btn-dark').is_visible(), (
                        f"Expected sparring persona '{expected_persona}' active after clicking {updated_spar_href} at width={width}"
                    )
                    assert not page.evaluate("document.documentElement.scrollWidth > window.innerWidth + 1"), (
                        f"Horizontal overflow after Studio deep-link from companies.html at width={width}"
                    )

                    # Flight deep-link from company dossier lands cleanly on studio.html with expected flight arena active
                    open_page(f"http://127.0.0.1:{port}/site/{updated_flight_href.lstrip('./')}")
                    page.wait_for_selector("#epistemic-summary", timeout=10000)
                    assert page.locator("#flight-simulator-bar").is_visible()
                    assert page.locator("#flight-sim-dock").is_visible()
                    assert not page.evaluate("document.documentElement.scrollWidth > window.innerWidth + 1"), (
                        f"Horizontal overflow on flight deep-link {updated_flight_href} at width={width}"
                    )

                    # Malformed query param prototype safety (?company=toString) produces 0 page errors and falls back cleanly
                    page_errors_before_co_proto = len(page_errors)
                    open_page(f"http://127.0.0.1:{port}/site/companies.html?company=toString")
                    page.wait_for_selector("#company-selector-grid .co-company-btn", timeout=10000)
                    assert len(page_errors) == page_errors_before_co_proto, (
                        f"Expected 0 page errors on companies.html?company=toString, got {page_errors[page_errors_before_co_proto:]}"
                    )
                    assert page.locator("#dossier-ticker").inner_text().strip() == atlas_companies[0]["ticker"], (
                        f"Expected ?company=toString fallback to {atlas_companies[0]['ticker']}, got {page.locator('#dossier-ticker').inner_text().strip()}"
                    )
                    assert not page.evaluate("document.documentElement.scrollWidth > window.innerWidth + 1"), (
                        f"Horizontal overflow on companies.html?company=toString at width={width}"
                    )
                finally:
                    if page is not None and not page.is_closed():
                        page.close()
                    context.close()
                    browser.close()
    finally:
        server.shutdown()

    assert not console_errors, f"Console errors: {console_errors}"
    assert not page_errors, f"Page errors: {page_errors}"
    print("PASS: Speaking Practice Studio full smoke test (390px & 1280px, Index + 8 Quick-Launch + 5-Engine SVG + Domains Page 14 Rooms & 8 SVGs + Companies Atlas 12 Companies & 2 SVGs + Roleplay Mode + Studio Schema 2.6 + 14-Arena Flight Simulator + 13-Persona Sparring + 15 Deep-Link Routes + Teleprompter Coach + Next-Beat Recommender + Offline Field Workbook 63 Cards & Sections 2E/2F + Curriculum & Units 1-6 Deep-Why/SVGs + Readable Course Book + Rehearsal + Rhetoric + Track B Proofs + Track C Voice Sparring + Adaptive Gauntlet & Delta Replay + Archetype Explorer + Acoustic Mirror + PWA SW v18 + Listener Check + Track D Pilot Kit, 0 errors)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
