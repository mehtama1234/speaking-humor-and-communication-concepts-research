#!/usr/bin/env python3
"""Headless Playwright smoke test for Speaking Practice Studio (site/studio.html)."""

from __future__ import annotations

import functools
import http.server
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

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
            browser = p.chromium.launch()
            for width in (390, 1280):
                page = browser.new_page(viewport={"width": width, "height": 900})
                page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)
                page.on("pageerror", lambda exc: page_errors.append(str(exc)))
                page.goto(f"http://127.0.0.1:{port}/site/studio.html", wait_until="networkidle")

                # Check no horizontal overflow
                overflow = page.evaluate("document.documentElement.scrollWidth > window.innerWidth + 1")
                assert not overflow, f"Horizontal overflow detected at width={width}"

                # Diagnose view renders 11 rooms and a matched plan
                assert page.locator("#room-options .choice-btn").count() == 11
                assert page.locator("#plan-launch-lab").is_visible()

                if width == 1280:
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

                    page.locator('[data-subtab="master"]').click()
                    assert page.locator("#master-engine-bar").is_visible()
                    assert page.locator("#master-arena-bar").is_visible()
                    assert page.locator("#library-grid .item-card").count() == 36  # 1 overview + 15 playbooks + 20 subthemes
                    page.locator('[data-marena="courtroom_cross_exam"]').click()
                    assert "In Courtroom Cross-Exam:" in page.locator("#library-grid").inner_text()
                    page.locator('[data-study-playbook="four-beat-cross-exam-ladder"]').click()
                    assert "step-by-step beat execution" in page.locator("#study-drawer").inner_text().lower()
                    page.locator("#close-drawer").click()
                    page.locator('[data-study-subtheme="funnel-box-in-sequence"]').click()
                    assert "6-arena cross-transfer matrix" in page.locator("#study-drawer").inner_text().lower()
                    page.locator("#close-drawer").click()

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

                    # Log practice record and verify acoustic_observation is attached
                    page.fill("#log-worked", "Paused 1.5 seconds before stating my recommendation.")
                    page.fill("#log-friction", "Spoke slightly fast during the example.")
                    page.fill("#log-revision", "Slow down on the final sentence.")
                    page.locator('#practice-log-form button[type="submit"]').click()
                    has_acoustic = page.evaluate(
                        "Boolean(JSON.parse(localStorage.getItem('speaking_practice_studio_state_v1')).practiceRecords[0]?.acoustic_observation)"
                    )
                    assert has_acoustic, "Expected acoustic_observation attached to practice record"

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

                    # 7. Check Validation Workbench tab renders review links, 18-job matrix, and 15 novel candidates
                    page.locator("#tab-validation").click()
                    assert page.locator("#view-validation.is-active").is_visible()
                    assert page.locator('a[href="./pattern-review-wave-2.html"]').is_visible()
                    assert page.locator("#promotion-matrix-list .plan-item").count() == 18
                    assert page.locator("#novel-candidates-grid .item-card").count() == 15

                    # 8. Check PWA manifest and service worker availability
                    manifest_ok = page.evaluate(
                        "fetch('./manifest.webmanifest').then(r => r.json()).then(m => m.name === 'Speaking Practice Studio')"
                    )
                    assert manifest_ok, "PWA manifest failed validation"
                    sw_ok = page.evaluate(
                        "'serviceWorker' in navigator ? navigator.serviceWorker.ready.then(reg => Boolean(reg.active)) : false"
                    )
                    assert sw_ok, "PWA service worker failed to activate"

                # 9. Verify standalone shareable 2-minute listener check page
                page.goto(
                    f"http://127.0.0.1:{port}/site/listener-check.html?move=3&job=answer_or_response&room=Meetings&speaker=Alex",
                    wait_until="networkidle",
                )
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

                # 10. Verify Human Pilot & Reviewer Launch Kit (site/pilot-kit.html)
                page.goto(f"http://127.0.0.1:{port}/site/pilot-kit.html", wait_until="networkidle")
                overflow_pk = page.evaluate("document.documentElement.scrollWidth > window.innerWidth + 1")
                assert not overflow_pk, f"Horizontal overflow on pilot-kit.html at width={width}"
                assert page.locator("#rev-job option").count() == 18
                if width == 1280:
                    page.fill("#rev-id", "rev-smoke-01")
                    page.fill("#rev-notes", "Examples and non-fit boundaries hold clearly.")
                    page.locator('#reviewer-export-form button[type="submit"]').click()
                    assert page.locator("#pilot-preview-panel").is_visible()
                    assert "independent_review_record" in page.locator("#pilot-preview-json").inner_text()

                page.close()
            browser.close()
    finally:
        server.shutdown()

    assert not console_errors, f"Console errors: {console_errors}"
    assert not page_errors, f"Page errors: {page_errors}"
    print("PASS: Speaking Practice Studio full smoke test (390px & 1280px, Studio + Rehearsal + Rhetoric + Acoustic Mirror + PWA + Listener Check + Pilot Kit, 0 errors)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
