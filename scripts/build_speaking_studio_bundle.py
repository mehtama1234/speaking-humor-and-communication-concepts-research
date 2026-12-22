#!/usr/bin/env python3
"""Build the unified Speaking Studio data bundle joining both repositories.

Combines:
- speaking-humor-and-communication-concepts-research:
  * 27 authored speaking approaches (writeups/speaking-practice/01..27)
  * 11 structured curricula (writeups/speaking-curricula/01..11)
  * 7 prompt families (analysis/speaking-sample-prompt-bank.md)
  * 5 pre-flight checklists + 60-second reset (analysis/speaking-preflight-checklists.md)
  * 10 live field missions (analysis/live-field-missions.md)
  * 4-week 30-day sprint structure (analysis/30-day-speaking-challenge.md)
- best-speech-analysis:
  * 18 canonical communication-job cards (research/shared-lesson-cards.json)
    with exact transcript excerpts, timestamps, non-fit limits, and claim boundaries.

Outputs:
- site/studio-data.json
- site/studio-data.js (window.SPEAKING_STUDIO_DATA = ...)
"""

from __future__ import annotations

import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
ANALYSIS_REPO = Path(
    os.environ.get(
        "SPEAKING_ANALYSIS_REPO",
        str(ROOT.parent / "best-speech-analysis"),
    )
)

# Explicit mapping from the 27 concrete speaking approaches to canonical communication jobs
APPROACH_TO_JOBS: dict[int, list[str]] = {
    1: ["transition_or_structure", "opening"],
    2: ["repair_or_self_correction", "answer_or_response"],
    3: ["answer_or_response", "transition_or_structure"],
    4: ["opening", "transition_or_structure"],
    5: ["opening", "qualification_or_boundary"],
    6: ["definition_or_explanation", "transition_or_structure"],
    7: ["persuasion_or_advocacy", "call_to_action_or_audience_role"],
    8: ["question", "credit_or_acknowledgment"],
    9: ["repair_or_self_correction", "humor_or_rapport"],
    10: ["callback_or_repetition", "reflection_or_value_frame"],
    11: ["humor_or_rapport", "credit_or_acknowledgment"],
    12: ["answer_or_response", "qualification_or_boundary"],
    13: ["contrast_or_disagreement", "qualification_or_boundary"],
    14: ["definition_or_explanation", "example_or_case"],
    15: ["repair_or_self_correction", "correction_or_reframe"],
    16: ["opening", "credit_or_acknowledgment"],
    17: ["humor_or_rapport", "callback_or_repetition"],
    18: ["story_or_personal_experience", "example_or_case"],
    19: ["contrast_or_disagreement", "question"],
    20: ["credit_or_acknowledgment", "humor_or_rapport"],
    21: ["reflection_or_value_frame", "closing"],
    22: ["call_to_action_or_audience_role", "closing"],
    23: ["definition_or_explanation", "repair_or_self_correction"],
    24: ["reflection_or_value_frame", "correction_or_reframe"],
    25: ["credit_or_acknowledgment", "answer_or_response"],
    26: ["opening", "persuasion_or_advocacy"],
    27: ["transition_or_structure", "answer_or_response"],
}

# Room diagnostic profiles for the 60-second intake router
DIAGNOSTIC_ROOMS: list[dict[str, Any]] = [
    {
        "id": "starter",
        "label": "Everyday Clarity & First Win",
        "tagline": "Start simple: make one explanation clear, calm, and structured.",
        "curriculum_slug": "01-starter",
        "primary_approaches": [1, 2, 4, 6],
        "primary_jobs": ["opening", "definition_or_explanation", "transition_or_structure"],
        "prompt_family_ids": ["prompt-family-2"],
        "checklist_id": "checklist-1",
    },
    {
        "id": "business",
        "label": "Meetings & Work Updates",
        "tagline": "Give crisp status updates, lead with the recommendation, and avoid rambling.",
        "curriculum_slug": "02-business",
        "primary_approaches": [4, 6, 7, 22],
        "primary_jobs": ["opening", "persuasion_or_advocacy", "call_to_action_or_audience_role"],
        "prompt_family_ids": ["prompt-family-3"],
        "checklist_id": "checklist-1",
    },
    {
        "id": "interviews",
        "label": "Interviews & Hard Questions",
        "tagline": "Pause before answering, frame your point cleanly, and handle pushback under pressure.",
        "curriculum_slug": "06-interviews",
        "primary_approaches": [2, 3, 12, 15, 27],
        "primary_jobs": ["answer_or_response", "repair_or_self_correction", "qualification_or_boundary"],
        "prompt_family_ids": ["prompt-family-1"],
        "checklist_id": "checklist-2",
    },
    {
        "id": "presentations",
        "label": "Presentations & Talks",
        "tagline": "Open with orientation, navigate by talking points, and land a clear close.",
        "curriculum_slug": "08-presentations",
        "primary_approaches": [1, 4, 14, 18, 22],
        "primary_jobs": ["opening", "transition_or_structure", "story_or_personal_experience", "closing"],
        "prompt_family_ids": ["prompt-family-2", "prompt-family-4"],
        "checklist_id": "checklist-3",
    },
    {
        "id": "skeptical-rooms",
        "label": "Skeptical & Executive Rooms",
        "tagline": "Anticipate objections, disagree without dominating, and hold your boundary calmly.",
        "curriculum_slug": "09-skeptical-rooms",
        "primary_approaches": [5, 13, 19, 25],
        "primary_jobs": ["contrast_or_disagreement", "qualification_or_boundary", "correction_or_reframe"],
        "prompt_family_ids": ["prompt-family-7"],
        "checklist_id": "checklist-2",
    },
    {
        "id": "clarity",
        "label": "Explaining Complex Ideas",
        "tagline": "Compress before expanding and layer technical details for mixed audiences.",
        "curriculum_slug": "03-clarity",
        "primary_approaches": [6, 14, 23, 26],
        "primary_jobs": ["definition_or_explanation", "example_or_case", "transition_or_structure"],
        "prompt_family_ids": ["prompt-family-2"],
        "checklist_id": "checklist-1",
    },
    {
        "id": "confidence",
        "label": "Steadiness Under Pressure",
        "tagline": "Replace perfectionism with visible steadiness, deliberate silence, and fast recovery.",
        "curriculum_slug": "04-confidence",
        "primary_approaches": [2, 9, 12, 15, 21],
        "primary_jobs": ["repair_or_self_correction", "reflection_or_value_frame", "answer_or_response"],
        "prompt_family_ids": ["prompt-family-1"],
        "checklist_id": "checklist-2",
    },
    {
        "id": "delivery",
        "label": "Voice, Pace & Musicality",
        "tagline": "Use unhurried pacing, vocal contrast, and pauses so key ideas actually land.",
        "curriculum_slug": "05-delivery",
        "primary_approaches": [2, 10, 20, 21],
        "primary_jobs": ["callback_or_repetition", "reflection_or_value_frame", "closing"],
        "prompt_family_ids": ["prompt-family-4", "prompt-family-2"],
        "checklist_id": "checklist-3",
    },
    {
        "id": "multilingual",
        "label": "Multilingual Clarity & Pace",
        "tagline": "Optimize intelligibility, deliberate pace, and simple recovery without accent shame.",
        "curriculum_slug": "07-multilingual",
        "primary_approaches": [2, 6, 21, 23],
        "primary_jobs": ["definition_or_explanation", "repair_or_self_correction", "qualification_or_boundary"],
        "prompt_family_ids": ["prompt-family-2", "prompt-family-3"],
        "checklist_id": "checklist-1",
    },
    {
        "id": "social-humor",
        "label": "Social Connection & Humor",
        "tagline": "Build warmth, ask better follow-ups, repair awkwardness, and use shared reality.",
        "curriculum_slug": "10-social-humor",
        "primary_approaches": [8, 9, 11, 16, 17, 20],
        "primary_jobs": ["humor_or_rapport", "question", "credit_or_acknowledgment"],
        "prompt_family_ids": ["prompt-family-5", "prompt-family-6"],
        "checklist_id": "checklist-4",
    },
    {
        "id": "storytelling",
        "label": "Storytelling & Memorability",
        "tagline": "Anchor ideas in one concrete lived moment instead of abstract summaries.",
        "curriculum_slug": "11-storytelling",
        "primary_approaches": [10, 16, 18, 24],
        "primary_jobs": ["story_or_personal_experience", "example_or_case", "reflection_or_value_frame"],
        "prompt_family_ids": ["prompt-family-4"],
        "checklist_id": "checklist-3",
    },
]

DIAGNOSTIC_FRICTIONS: list[dict[str, Any]] = [
    {
        "id": "freezing",
        "label": "Freezing or panicking on the first sentence",
        "approaches": [2, 3, 12, 15, 27],
        "jobs": ["answer_or_response", "repair_or_self_correction"],
    },
    {
        "id": "rambling",
        "label": "Rambling or losing the thread mid-explanation",
        "approaches": [1, 4, 6, 7, 22],
        "jobs": ["transition_or_structure", "definition_or_explanation", "closing"],
    },
    {
        "id": "pushback",
        "label": "Skeptical questions, pushback, or disagreement",
        "approaches": [3, 13, 19, 25],
        "jobs": ["contrast_or_disagreement", "qualification_or_boundary", "correction_or_reframe"],
    },
    {
        "id": "flat-delivery",
        "label": "Flat delivery, rushing, or ideas not landing",
        "approaches": [2, 10, 18, 21],
        "jobs": ["callback_or_repetition", "story_or_personal_experience", "reflection_or_value_frame"],
    },
    {
        "id": "awkwardness",
        "label": "Awkward moments, stiff rooms, or forced humor",
        "approaches": [8, 9, 11, 16, 17, 20],
        "jobs": ["repair_or_self_correction", "humor_or_rapport", "credit_or_acknowledgment"],
    },
    {
        "id": "unclear-close",
        "label": "Weak openings or endings with no clear next step",
        "approaches": [4, 5, 7, 22, 26],
        "jobs": ["opening", "call_to_action_or_audience_role", "persuasion_or_advocacy"],
    },
]


def clean_inline(text: str) -> str:
    """Strip markdown emphasis/links lightly for clean plain summaries."""
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    text = re.sub(r"`([^`]+)`", r"\1", text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"\1", text)
    text = re.sub(r"\*([^*]+)\*", r"\1", text)
    return re.sub(r"\s+", " ", text).strip()


def split_h2_sections(md: str) -> tuple[str, str, list[dict[str, str]]]:
    """Return (title, intro, sections[{heading, body}]) from markdown."""
    lines = md.splitlines()
    title = ""
    intro_lines: list[str] = []
    sections: list[dict[str, str]] = []
    current_heading: str | None = None
    current_lines: list[str] = []

    for line in lines:
        if line.startswith("# ") and not title:
            title = line[2:].strip()
            continue
        if line.startswith("## "):
            if current_heading is not None:
                sections.append({"heading": current_heading, "body": "\n".join(current_lines).strip()})
            current_heading = line[3:].strip()
            current_lines = []
        else:
            if current_heading is None:
                intro_lines.append(line)
            else:
                current_lines.append(line)

    if current_heading is not None:
        sections.append({"heading": current_heading, "body": "\n".join(current_lines).strip()})

    return title, "\n".join(intro_lines).strip(), sections


def first_paragraph(text: str) -> str:
    for block in text.split("\n\n"):
        b = block.strip()
        if b and not b.startswith(("#", "-", "*", "1.", ">")):
            return clean_inline(b)
    return clean_inline(text[:260])


def parse_approaches() -> list[dict[str, Any]]:
    approaches: list[dict[str, Any]] = []
    files = sorted((ROOT / "writeups/speaking-practice").glob("[0-9][0-9]-*.md"))
    for path in files:
        num = int(path.name[:2])
        md = path.read_text(encoding="utf-8")
        title, intro, sections = split_h2_sections(md)
        clean_title = re.sub(r"^\d+\s*[—-]\s*", "", title).strip()

        def find_section(keywords: tuple[str, ...]) -> dict[str, str] | None:
            for s in sections:
                h = s["heading"].lower()
                if any(k in h for k in keywords):
                    return s
            return None

        principle_sec = find_section(("principle",)) or (sections[0] if sections else None)
        worked_sec = find_section(("worked", "application", "example"))
        wrong_sec = find_section(("goes wrong", "limit", "fail", "backfire", "non-fit"))
        practice_sec = find_section(("practice", "drill", "rehearse"))
        source_sec = find_section(("source trail", "connections"))

        approaches.append(
            {
                "number": num,
                "slug": path.stem,
                "file": str(path.relative_to(ROOT)),
                "reader_anchor": f"speaking-practice.html#{path.stem}",
                "title": clean_title,
                "full_title": title,
                "summary": first_paragraph(intro),
                "word_count": len(md.split()),
                "linked_jobs": APPROACH_TO_JOBS.get(num, []),
                "principle": {
                    "heading": principle_sec["heading"] if principle_sec else "Core principle",
                    "excerpt": first_paragraph(principle_sec["body"]) if principle_sec else "",
                    "body": principle_sec["body"] if principle_sec else "",
                },
                "worked_application": {
                    "heading": worked_sec["heading"] if worked_sec else "",
                    "excerpt": first_paragraph(worked_sec["body"]) if worked_sec else "",
                    "body": worked_sec["body"] if worked_sec else "",
                },
                "when_it_goes_wrong": {
                    "heading": wrong_sec["heading"] if wrong_sec else "When this goes wrong",
                    "excerpt": first_paragraph(wrong_sec["body"]) if wrong_sec else "",
                    "body": wrong_sec["body"] if wrong_sec else "",
                },
                "practice_drill": {
                    "heading": practice_sec["heading"] if practice_sec else "Practice drill",
                    "excerpt": first_paragraph(practice_sec["body"]) if practice_sec else "",
                    "body": practice_sec["body"] if practice_sec else "",
                },
                "source_trail": source_sec["body"] if source_sec else "",
                "sections": sections,
            }
        )
    return approaches


def parse_curricula() -> list[dict[str, Any]]:
    curricula: list[dict[str, Any]] = []
    files = sorted((ROOT / "writeups/speaking-curricula").glob("[0-9][0-9]-*.md"))
    for path in files:
        num = int(path.name[:2])
        md = path.read_text(encoding="utf-8")
        title, intro, sections = split_h2_sections(md)
        sessions = []
        linked_nums: list[int] = []
        for s in sections:
            if s["heading"].lower().startswith("session "):
                refs = [int(m) for m in re.findall(r"speaking-practice/(\d{2})-", s["body"])]
                for r in refs:
                    if r not in linked_nums:
                        linked_nums.append(r)
                sessions.append(
                    {
                        "heading": s["heading"],
                        "summary": first_paragraph(s["body"]),
                        "body": s["body"],
                        "approach_numbers": refs,
                    }
                )
        # Also catch any approach links in the full curriculum
        for m in re.findall(r"speaking-practice/(\d{2})-", md):
            r = int(m)
            if r not in linked_nums:
                linked_nums.append(r)

        curricula.append(
            {
                "number": num,
                "slug": path.stem,
                "file": str(path.relative_to(ROOT)),
                "reader_anchor": f"speaking-practice.html#path-{path.stem}",
                "title": title,
                "summary": first_paragraph(intro),
                "session_count": len(sessions),
                "sessions": sessions,
                "approach_numbers": linked_nums,
            }
        )
    return curricula


def parse_prompt_bank() -> list[dict[str, Any]]:
    md = (ROOT / "analysis/speaking-sample-prompt-bank.md").read_text(encoding="utf-8")
    _, _, sections = split_h2_sections(md)
    families: list[dict[str, Any]] = []
    for idx, s in enumerate(sections, 1):
        if not s["heading"].startswith("Prompt Family "):
            continue
        body = s["body"]
        prompts = [
            clean_inline(m.group(1))
            for m in re.finditer(r"^\d+\.\s+(.+)$", body, flags=re.MULTILINE)
        ]
        approaches = sorted({int(m) for m in re.findall(r"Approach\s+(\d+)", body)})
        # Extract "Best for:" and "What to observe:" bullet lists
        best_for: list[str] = []
        observe: list[str] = []
        mode = None
        for line in body.splitlines():
            low = line.strip().lower()
            if low.startswith("best for:"):
                mode = "best_for"
            elif low.startswith("what to observe:"):
                mode = "observe"
            elif low.startswith(("use these", "best exact", "prompts:")):
                mode = None
            elif line.strip().startswith("- ") and mode == "best_for":
                best_for.append(clean_inline(line.strip()[2:]))
            elif line.strip().startswith("- ") and mode == "observe":
                observe.append(clean_inline(line.strip()[2:]))

        fid = f"prompt-family-{len(families) + 1}"
        families.append(
            {
                "id": fid,
                "title": s["heading"],
                "best_for": best_for,
                "approach_numbers": approaches,
                "prompts": prompts,
                "observe": observe,
            }
        )
    return families


def parse_preflight_checklists() -> tuple[list[dict[str, Any]], list[str]]:
    md = (ROOT / "analysis/speaking-preflight-checklists.md").read_text(encoding="utf-8")
    _, _, sections = split_h2_sections(md)
    checklists: list[dict[str, Any]] = []
    reset_steps: list[str] = []
    for s in sections:
        if s["heading"].startswith("Checklist "):
            items = [
                clean_inline(m.group(1))
                for m in re.finditer(r"^(?:-|\d+\.)\s+(.+)$", s["body"], flags=re.MULTILINE)
            ]
            # Keep concise checklist items (skip long "Best linked" lines)
            cid = f"checklist-{len(checklists) + 1}"
            checklists.append(
                {
                    "id": cid,
                    "title": s["heading"],
                    "items": items[:10],
                }
            )
        elif "60-second reset" in s["heading"].lower():
            reset_steps = [
                clean_inline(m.group(1))
                for m in re.finditer(r"^(?:-|\d+\.)\s+(.+)$", s["body"], flags=re.MULTILINE)
            ]
    return checklists, reset_steps


def parse_live_missions() -> list[dict[str, Any]]:
    md = (ROOT / "analysis/live-field-missions.md").read_text(encoding="utf-8")
    _, _, sections = split_h2_sections(md)
    missions: list[dict[str, Any]] = []
    for s in sections:
        if not s["heading"].startswith("Mission "):
            continue
        bullets = [
            clean_inline(m.group(1))
            for m in re.finditer(r"^(?:-|\d+\.)\s+(.+)$", s["body"], flags=re.MULTILINE)
        ]
        approaches = sorted({int(m) for m in re.findall(r"Approach\s+(\d+)", s["body"])})
        missions.append(
            {
                "id": f"mission-{len(missions) + 1}",
                "title": s["heading"],
                "summary": first_paragraph(s["body"]),
                "steps": bullets[:8],
                "approach_numbers": approaches,
            }
        )
    return missions


def parse_30_day_sprint() -> list[dict[str, Any]]:
    md = (ROOT / "analysis/30-day-speaking-challenge.md").read_text(encoding="utf-8")
    _, _, sections = split_h2_sections(md)
    weeks: list[dict[str, Any]] = []
    for s in sections:
        if not s["heading"].startswith("Week "):
            continue
        goal_match = re.search(r"### Goal\s+(.*?)(?=\n### |\Z)", s["body"], flags=re.S)
        do_match = re.search(r"### Do\s+(.*?)(?=\n### |\Z)", s["body"], flags=re.S)
        win_match = re.search(r"### Success by Sunday\s+(.*?)(?=\n### |\Z)", s["body"], flags=re.S)
        do_items = [
            clean_inline(m.group(1))
            for m in re.finditer(r"^(?:-|\d+\.)\s+(.+)$", do_match.group(1) if do_match else "", flags=re.M)
        ]
        weeks.append(
            {
                "week": len(weeks) + 1,
                "title": s["heading"],
                "goal": first_paragraph(goal_match.group(1)) if goal_match else "",
                "actions": do_items,
                "success_by_sunday": first_paragraph(win_match.group(1)) if win_match else "",
            }
        )
    return weeks


def parse_communication_jobs() -> tuple[list[dict[str, Any]], dict[str, Any]]:
    cards_path = ANALYSIS_REPO / "research/shared-lesson-cards.json"
    if not cards_path.is_file():
        raise SystemExit(
            f"Missing {cards_path}. Set SPEAKING_ANALYSIS_REPO or clone best-speech-analysis as a sibling directory."
        )
    raw = json.loads(cards_path.read_text(encoding="utf-8"))
    jobs: list[dict[str, Any]] = []
    for card in raw["cards"]:
        canonical = card["canonical_job"]
        linked_approaches = [num for num, jlist in APPROACH_TO_JOBS.items() if canonical in jlist]
        examples = []
        for ex in card.get("examples", [])[:4]:
            segs = ex.get("exact_segments", [])
            quote = " ".join(seg.get("text", "").strip() for seg in segs if seg.get("text"))
            start_s = segs[0].get("start_seconds") if segs else None
            examples.append(
                {
                    "video_id": ex.get("video_id"),
                    "title": ex.get("title"),
                    "function_label": ex.get("raw_function_label"),
                    "source_url": ex.get("source_url"),
                    "start_seconds": start_s,
                    "quote": quote.strip(),
                    "evidence_ids": [seg.get("evidence_id") for seg in segs if seg.get("evidence_id")],
                }
            )
        jobs.append(
            {
                "card_id": card["card_id"],
                "canonical_job": canonical,
                "label": canonical.replace("_", " ").title(),
                "status": card["status"],
                "evidence_level": card["evidence_level"],
                "claim_boundary": card["claim_boundary"],
                "communication_problem": card["communication_problem"],
                "mechanism_hypothesis": card["mechanism_hypothesis"],
                "repeatable_form": card["repeatable_form"],
                "self_check": card.get("practice", {}).get("self_check", ""),
                "non_fit": card.get("practice", {}).get("non_fit", ""),
                "do_not_claim": card.get("limits", {}).get("do_not_claim", []),
                "counterexample_slot_count": card.get("limits", {}).get("counterexample_slot_count", 0),
                "delivery_boundary": card.get("delivery_evidence", {}).get("boundary", ""),
                "validation": card.get("validation", {}),
                "linked_approaches": linked_approaches,
                "examples": examples,
            }
        )
    meta = {
        "source_repo": "best-speech-analysis",
        "source_file": "research/shared-lesson-cards.json",
        "status": raw.get("status", "provisional_not_validated"),
        "claim_boundary": raw.get(
            "claim_boundary",
            "Provisional practice hypotheses backed by exact transcript evidence; independent review, learner transfer, and listener outcomes remain open.",
        ),
    }
    return jobs, meta


def parse_presentation_patterns() -> list[dict[str, Any]]:
    path = ANALYSIS_REPO / "research/presentation-pattern-playbook.json"
    if not path.is_file():
        raise SystemExit(f"Missing {path}")
    raw = json.loads(path.read_text(encoding="utf-8"))
    patterns: list[dict[str, Any]] = []
    for c in raw.get("cards", []):
        pid = c["pattern_id"]
        patterns.append(
            {
                "pattern_id": pid,
                "label": pid.replace("_", " ").title(),
                "category": c.get("category", "core_theme"),
                "candidate_form": c.get("candidate_form", ""),
                "move_sequence": c.get("move_sequence", []),
                "use_when": c.get("use_when", ""),
                "draft_prompt": c.get("draft_prompt", ""),
                "practice_check": c.get("practice_check", ""),
                "safety_boundary": c.get("safety_boundary", ""),
                "canonical_video_count": c.get("canonical_video_count", 0),
                "example_label": c.get("example_label", ""),
                "status": c.get("status", "provisional_not_validated"),
            }
        )
    return patterns


def parse_compound_triads() -> list[dict[str, Any]]:
    path = ANALYSIS_REPO / "research/compound-pattern-triads.json"
    if not path.is_file():
        raise SystemExit(f"Missing {path}")
    raw = json.loads(path.read_text(encoding="utf-8"))
    triads: list[dict[str, Any]] = []
    for t in raw.get("triads", []):
        triads.append(
            {
                "triad_id": t["triad_id"],
                "pattern_names": t.get("pattern_names", []),
                "candidate_form": t.get("candidate_form", ""),
                "cooccurrence_review_count": t.get("cooccurrence_review_count", 0),
                "practice_prompt": t.get("practice_prompt", ""),
                "self_check": t.get("self_check", ""),
                "non_fit_warning": t.get("non_fit_warning", ""),
                "status": t.get("status", "provisional_not_validated"),
            }
        )
    return triads


def parse_style_concepts() -> list[dict[str, Any]]:
    concepts: list[dict[str, Any]] = []
    files = sorted(p for p in (ROOT / "concepts").glob("*.md") if p.name != "README.md")
    for path in files:
        md = path.read_text(encoding="utf-8")
        title, intro, sections = split_h2_sections(md)

        def get_sec(keywords: tuple[str, ...]) -> str:
            for s in sections:
                if any(k in s["heading"].lower() for k in keywords):
                    return first_paragraph(s["body"])
            return ""

        concepts.append(
            {
                "slug": path.stem,
                "title": title or path.stem.replace("-", " ").title(),
                "detail_url": f"detail.html?type=concept&slug={path.stem}",
                "moment_it_matters": get_sec(("moment", "matters")) or first_paragraph(intro),
                "definition": get_sec(("definition",)),
                "why_it_matters": get_sec(("why it matters",)),
                "word_count": len(md.split()),
                "section_headings": [s["heading"] for s in sections[:6]],
            }
        )
    return concepts


def load_promotion_status() -> dict[str, Any]:
    path = ROOT / "analysis/promotion-status.json"
    if path.is_file():
        return json.loads(path.read_text(encoding="utf-8"))
    return {"status": "no_human_records_received", "summary": {"total_jobs": 18, "promoted_jobs": 0}, "jobs": []}


def load_novel_candidates() -> dict[str, Any]:
    path = ROOT / "analysis/novel-pattern-candidates.json"
    if path.is_file():
        return json.loads(path.read_text(encoding="utf-8"))
    return {"status": "candidate_novel_themes_unreviewed", "totals": {"novel_themes_tracked": 0}, "candidates": []}


def load_rhetoric_pack() -> dict[str, Any]:
    path = ROOT / "analysis/rhetoric-framing-persuasion-pack.json"
    if path.is_file():
        return json.loads(path.read_text(encoding="utf-8"))
    return {"status": "provisional_rhetorical_framework", "families": [], "cards": []}


def load_arena_pack() -> dict[str, Any]:
    path = ROOT / "analysis/arena-deconstruction-pack.json"
    if path.is_file():
        return json.loads(path.read_text(encoding="utf-8"))
    return {"status": "provisional_deconstruction_framework", "arenas": [], "deconstructions": []}


def load_deep_synthesis() -> dict[str, Any]:
    path = ROOT / "analysis/deep-cross-corpus-synthesis.json"
    if path.is_file():
        return json.loads(path.read_text(encoding="utf-8"))
    return {"status": "provisional_cross_corpus_structural_analysis", "totals": {}, "concept_tensions": []}


def load_master_architecture() -> dict[str, Any]:
    path = ROOT / "analysis/master-speaking-architecture.json"
    if path.is_file():
        return json.loads(path.read_text(encoding="utf-8"))
    return {"epistemic_status": "provisional", "summary": {}, "arenas": [], "engines": [], "subthemes": [], "playbooks": []}


def load_adversarial_analysis() -> dict[str, Any]:
    path = ROOT / "analysis/adversarial-turn-analysis.json"
    if path.is_file():
        return json.loads(path.read_text(encoding="utf-8"))
    return {"epistemic_status": "provisional", "totals": {}, "transcript_metrics": [], "featured_exchanges": []}


def load_speaker_archetypes() -> dict[str, Any]:
    path = ROOT / "analysis/speaker-archetypes.json"
    if path.is_file():
        return json.loads(path.read_text(encoding="utf-8"))
    return {
        "epistemic_status": "provisional",
        "promoted_jobs": 0,
        "total_jobs": 18,
        "totals": {},
        "arena_signatures": [],
        "role_signatures": [],
        "archetypes": [],
    }


def load_evidence_search_index() -> dict[str, Any]:
    path = ROOT / "analysis/evidence-search-index.json"
    if not path.is_file():
        raise FileNotFoundError(
            f"Missing required evidence search index: {path}. "
            "Run scripts/build_evidence_search_index.py first."
        )
    return json.loads(path.read_text(encoding="utf-8"))


def load_masterclass_case_studies() -> dict[str, Any]:
    path = ROOT / "analysis/masterclass-case-studies.json"
    if not path.is_file():
        raise FileNotFoundError(
            f"Missing required masterclass case studies: {path}. "
            "Run scripts/build_masterclass_case_studies.py first."
        )
    return json.loads(path.read_text(encoding="utf-8"))


def load_prosody_timing_atlas() -> dict[str, Any]:
    path = ROOT / "analysis/prosody-timing-atlas.json"
    if not path.is_file():
        raise FileNotFoundError(
            f"Missing required prosody timing atlas: {path}. "
            "Run scripts/build_prosody_timing_atlas.py first."
        )
    return json.loads(path.read_text(encoding="utf-8"))


def load_transition_escalation_atlas() -> dict[str, Any]:
    path = ROOT / "analysis/transition-escalation-atlas.json"
    if not path.is_file():
        raise FileNotFoundError(
            f"Missing required transition escalation atlas: {path}. "
            "Run scripts/build_transition_escalation_atlas.py first."
        )
    return json.loads(path.read_text(encoding="utf-8"))


def load_everyday_domains_pack() -> dict[str, Any]:
    path = ROOT / "analysis/everyday-domains-pack.json"
    if not path.is_file():
        raise FileNotFoundError(
            f"Missing required everyday domains pack: {path}. "
            "Run scripts/build_everyday_domains_pack.py first."
        )
    return json.loads(path.read_text(encoding="utf-8"))


def load_applied_domains_pack() -> dict[str, Any]:
    path = ROOT / "analysis/applied-domains-pack.json"
    if not path.is_file():
        raise FileNotFoundError(
            f"Missing required applied domains pack: {path}. "
            "Run scripts/build_applied_domains_pack.py first."
        )
    return json.loads(path.read_text(encoding="utf-8"))


def load_company_communication_atlas() -> dict[str, Any]:
    path = ROOT / "analysis/company-communication-atlas.json"
    if not path.is_file():
        raise FileNotFoundError(
            f"Missing required company communication atlas: {path}. "
            "Run scripts/build_company_communication_atlas.py first."
        )
    return json.loads(path.read_text(encoding="utf-8"))


FORBIDDEN_PROSODY_KEYS = {
    "confidence_score",
    "charisma_score",
    "persuasion_score",
    "authority_score",
    "warmth_score",
}


def assert_no_forbidden_keys(obj: Any, forbidden: set[str], path: str = "root") -> None:
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in forbidden:
                raise AssertionError(f"Forbidden pseudo-acoustic key {k!r} found at {path}")
            assert_no_forbidden_keys(v, forbidden, f"{path}.{k}")
    elif isinstance(obj, list):
        for idx, item in enumerate(obj):
            assert_no_forbidden_keys(item, forbidden, f"{path}[{idx}]")


def main() -> int:
    approaches = parse_approaches()
    curricula = parse_curricula()
    prompt_families = parse_prompt_bank()
    checklists, reset_steps = parse_preflight_checklists()
    missions = parse_live_missions()
    sprint_weeks = parse_30_day_sprint()
    jobs, jobs_meta = parse_communication_jobs()
    presentation_patterns = parse_presentation_patterns()
    compound_triads = parse_compound_triads()
    style_concepts = parse_style_concepts()
    promotion_status = load_promotion_status()
    novel_candidates = load_novel_candidates()
    rhetoric_pack = load_rhetoric_pack()
    arena_pack = load_arena_pack()
    deep_synthesis = load_deep_synthesis()
    master_architecture = load_master_architecture()
    adversarial_analysis = load_adversarial_analysis()
    speaker_archetypes = load_speaker_archetypes()
    evidence_raw = load_evidence_search_index()
    masterclasses_raw = load_masterclass_case_studies()
    prosody_raw = load_prosody_timing_atlas()
    transition_raw = load_transition_escalation_atlas()
    everyday_domains_pack = load_everyday_domains_pack()
    applied_domains_pack = load_applied_domains_pack()
    company_communication_atlas = load_company_communication_atlas()

    promo_by_job = {row["canonical_job"]: row for row in promotion_status.get("jobs", [])}
    for j in jobs:
        promo = promo_by_job.get(j["canonical_job"], {})
        j["promotion_tier"] = promo.get("promotion_tier", "provisional")
        j["next_gate"] = promo.get("next_gate", "Complete 2 independent reviewer confirmations")

    # Validate completeness and epistemic guardrails
    assert len(approaches) == 27, f"Expected 27 approaches, found {len(approaches)}"
    assert len(curricula) == 11, f"Expected 11 curricula, found {len(curricula)}"
    assert len(jobs) == 18, f"Expected 18 communication jobs, found {len(jobs)}"
    assert len(presentation_patterns) == 55, f"Expected 55 presentation patterns, found {len(presentation_patterns)}"
    assert len(compound_triads) == 24, f"Expected 24 compound triads, found {len(compound_triads)}"
    assert len(style_concepts) == 23, f"Expected 23 style concepts, found {len(style_concepts)}"
    assert len(novel_candidates.get("candidates", [])) == 15, "Expected 15 novel pattern candidates"
    assert len(rhetoric_pack.get("cards", [])) == 16, "Expected 16 rhetoric/framing/propaganda defense cards"
    assert len(arena_pack.get("deconstructions", [])) == 12, "Expected 12 high-stakes arena deconstructions"
    assert len(deep_synthesis.get("concept_tensions", [])) == 8, "Expected 8 concept tension rules"
    assert len(master_architecture.get("engines", [])) == 5, "Expected 5 master speaking engines"
    assert len(master_architecture.get("subthemes", [])) == 20, "Expected 20 master subthemes"
    assert len(master_architecture.get("playbooks", [])) == 15, "Expected 15 master playbooks"
    assert (
        master_architecture.get("summary", {}).get("primary_source_proofs_wired", 0) == 16
    ), "Expected 16 primary-source proofs wired in master architecture"
    assert adversarial_analysis["totals"]["primary_transcripts"] >= 100, "Expected >=100 primary adversarial transcripts"
    assert len(adversarial_analysis.get("featured_exchanges", [])) >= 16, "Expected >=16 featured adversarial exchanges"
    assert len(speaker_archetypes.get("archetypes", [])) == 8, "Expected 8 master speaker archetypes"
    assert speaker_archetypes.get("epistemic_status") == "provisional", "Expected provisional speaker_archetypes"
    assert all(
        a.get("status") == "provisional" for a in speaker_archetypes.get("archetypes", [])
    ), "Expected all speaker archetypes to have status == 'provisional'"
    assert promotion_status["summary"]["promoted_jobs"] == 0, "Expected 0 promoted jobs until human pilot gates close"
    assert len(prompt_families) >= 7, f"Expected >=7 prompt families, found {len(prompt_families)}"
    assert len(checklists) >= 5, f"Expected >=5 checklists, found {len(checklists)}"
    assert len(missions) >= 10, f"Expected >=10 missions, found {len(missions)}"
    assert len(sprint_weeks) == 4, f"Expected 4 sprint weeks, found {len(sprint_weeks)}"
    for j in jobs:
        assert j["status"] == "provisional_not_validated", f"Unexpected job status: {j['card_id']}"

    # Validate Track 2 300+ Verbatim Evidence Search Index
    evidence_excerpts = evidence_raw.get("excerpts", [])
    evidence_totals = evidence_raw.get("totals", {})
    assert evidence_raw.get("epistemic_status") == "provisional", (
        f"Expected evidence_search_index epistemic_status == 'provisional', found {evidence_raw.get('epistemic_status')!r}"
    )
    assert evidence_raw.get("promoted_jobs") == 0, (
        f"Expected evidence_search_index promoted_jobs == 0, found {evidence_raw.get('promoted_jobs')!r}"
    )
    assert len(evidence_excerpts) >= 300, (
        f"Expected >=300 verbatim evidence excerpts, found {len(evidence_excerpts)}"
    )
    assert evidence_totals.get("corpora_covered") == 18, (
        f"Expected 18 corpora covered in evidence index, found {evidence_totals.get('corpora_covered')!r}"
    )
    assert evidence_totals.get("disk_verified_count") == len(evidence_excerpts), (
        f"Expected disk_verified_count ({evidence_totals.get('disk_verified_count')}) == len(excerpts) ({len(evidence_excerpts)})"
    )
    assert evidence_totals.get("disk_verified_ratio") == 1.0, (
        f"Expected disk_verified_ratio == 1.0, found {evidence_totals.get('disk_verified_ratio')!r}"
    )
    assert all(
        ex.get("epistemic_status") == "provisional" for ex in evidence_excerpts
    ), "Expected every evidence excerpt to have epistemic_status == 'provisional'"

    # Validate Campaign 4 Track 1: 8 Primary-Source Masterclasses
    mc_list = masterclasses_raw.get("masterclasses", [])
    mc_totals = masterclasses_raw.get("totals", {})
    assert masterclasses_raw.get("epistemic_status") == "provisional", (
        f"Expected masterclass_case_studies epistemic_status == 'provisional', found {masterclasses_raw.get('epistemic_status')!r}"
    )
    assert masterclasses_raw.get("promoted_jobs") == 0, (
        f"Expected masterclass_case_studies promoted_jobs == 0, found {masterclasses_raw.get('promoted_jobs')!r}"
    )
    assert len(mc_list) == 8, f"Expected 8 masterclass case studies, found {len(mc_list)}"
    assert mc_totals.get("disk_verified_ratio") == 1.0, (
        f"Expected masterclass disk_verified_ratio == 1.0, found {mc_totals.get('disk_verified_ratio')!r}"
    )
    mc_total_beats = sum(len(mc.get("beats", [])) for mc in mc_list)
    assert mc_total_beats >= 48, f"Expected >=48 masterclass beats, found {mc_total_beats}"
    assert mc_totals.get("disk_verified_beats") == mc_total_beats, (
        f"Expected disk_verified_beats ({mc_totals.get('disk_verified_beats')}) == total beats ({mc_total_beats})"
    )
    assert all(
        mc.get("epistemic_status") == "provisional" and mc.get("promoted_jobs") == 0
        for mc in mc_list
    ), "Expected every masterclass to remain provisional with promoted_jobs == 0"

    # Validate Campaign 5 Track 2: Prosody & Turn-Timing Atlas (505 timestamped transcripts, 4 arenas)
    prosody_totals = prosody_raw.get("totals", {})
    prosody_bands = prosody_raw.get("arena_target_bands", [])
    assert prosody_raw.get("epistemic_status") == "provisional", (
        f"Expected prosody_timing_atlas epistemic_status == 'provisional', found {prosody_raw.get('epistemic_status')!r}"
    )
    assert type(prosody_raw.get("promoted_jobs")) is int and prosody_raw.get("promoted_jobs") == 0, (
        f"Expected prosody_timing_atlas promoted_jobs == 0 (int), found {prosody_raw.get('promoted_jobs')!r}"
    )
    assert prosody_totals.get("timestamped_transcripts") == 505, (
        f"Expected prosody timestamped_transcripts == 505, found {prosody_totals.get('timestamped_transcripts')!r}"
    )
    assert len(prosody_bands) == 4, (
        f"Expected 4 prosody arena_target_bands, found {len(prosody_bands)}"
    )
    assert all(
        b.get("epistemic_status") == "provisional" for b in prosody_bands
    ), "Expected every prosody arena target band to have epistemic_status == 'provisional'"
    assert_no_forbidden_keys(prosody_raw, FORBIDDEN_PROSODY_KEYS, "prosody_timing_atlas")

    # Validate Campaign 6 Track 2: Cross-Arena Move-Transition Escalation Atlas (585 transcripts, 6 arenas, 18 corpora)
    trans_totals = transition_raw.get("totals", {})
    trans_examples = transition_raw.get("verified_examples", [])
    assert transition_raw.get("epistemic_status") == "provisional", (
        f"Expected transition_escalation_atlas epistemic_status == 'provisional', found {transition_raw.get('epistemic_status')!r}"
    )
    assert type(transition_raw.get("promoted_jobs")) is int and transition_raw.get("promoted_jobs") == 0, (
        f"Expected transition_escalation_atlas promoted_jobs == 0 (int), found {transition_raw.get('promoted_jobs')!r}"
    )
    assert transition_raw.get("total_jobs") == 18, (
        f"Expected transition_escalation_atlas total_jobs == 18, found {transition_raw.get('total_jobs')!r}"
    )
    assert trans_totals.get("transcripts_scanned") == 585, (
        f"Expected transition_escalation_atlas transcripts_scanned == 585, found {trans_totals.get('transcripts_scanned')!r}"
    )
    assert trans_totals.get("arenas_covered") == 6, (
        f"Expected transition_escalation_atlas arenas_covered == 6, found {trans_totals.get('arenas_covered')!r}"
    )
    assert trans_totals.get("corpora_covered") == 18, (
        f"Expected transition_escalation_atlas corpora_covered == 18, found {trans_totals.get('corpora_covered')!r}"
    )
    assert trans_totals.get("disk_verified_ratio") == 1.0, (
        f"Expected transition_escalation_atlas disk_verified_ratio == 1.0, found {trans_totals.get('disk_verified_ratio')!r}"
    )
    assert len(trans_examples) >= 48 and trans_totals.get("disk_verified_count") == len(trans_examples), (
        f"Expected >=48 disk-verified transition examples matching disk_verified_count, found {len(trans_examples)}/{trans_totals.get('disk_verified_count')!r}"
    )
    assert all(
        ex.get("disk_verified") is True and ex.get("epistemic_status") == "provisional"
        for ex in trans_examples
    ), "Expected every transition verified_example to be disk_verified == True and epistemic_status == 'provisional'"

    # Validate Campaign 8 Track 1: 4 Everyday High-Stakes Domains Pack
    ed_domains = everyday_domains_pack.get("domains", [])
    ed_totals = everyday_domains_pack.get("totals", {})
    assert everyday_domains_pack.get("epistemic_status") == "provisional", (
        f"Expected everyday_domains_pack epistemic_status == 'provisional', found {everyday_domains_pack.get('epistemic_status')!r}"
    )
    assert (
        type(everyday_domains_pack.get("promoted_jobs")) is int
        and everyday_domains_pack.get("promoted_jobs") == 0
    ), f"Expected everyday_domains_pack promoted_jobs == 0 (int), found {everyday_domains_pack.get('promoted_jobs')!r}"
    assert everyday_domains_pack.get("total_jobs") == 18, (
        f"Expected everyday_domains_pack total_jobs == 18, found {everyday_domains_pack.get('total_jobs')!r}"
    )
    assert len(ed_domains) == 4, (
        f"Expected 4 everyday domains, found {len(ed_domains)}"
    )
    assert ed_totals.get("disk_verified_ratio") == 1.0, (
        f"Expected everyday_domains_pack disk_verified_ratio == 1.0, found {ed_totals.get('disk_verified_ratio')!r}"
    )
    assert ed_totals.get("techniques") == 16, (
        f"Expected everyday_domains_pack techniques == 16, found {ed_totals.get('techniques')!r}"
    )
    assert ed_totals.get("verified_transcript_links") == 16 and ed_totals.get("disk_verified_count") == 16, (
        f"Expected 16/16 disk-verified everyday domain links, found {ed_totals.get('disk_verified_count')!r}/{ed_totals.get('verified_transcript_links')!r}"
    )
    for dom in ed_domains:
        assert dom.get("epistemic_status") == "provisional" and dom.get("promoted_jobs") == 0, (
            f"Expected provisional everyday domain with promoted_jobs == 0: {dom.get('id')!r}"
        )
        assert len(dom.get("techniques", [])) == 4, (
            f"Expected 4 techniques in domain {dom.get('id')!r}, found {len(dom.get('techniques', []))}"
        )
        assert all(
            lk.get("disk_verified") is True and lk.get("epistemic_status") == "provisional"
            for lk in dom.get("verified_transcript_links", [])
        ), f"Expected all transcript links disk_verified and provisional in {dom.get('id')!r}"
    assert_no_forbidden_keys(everyday_domains_pack, FORBIDDEN_PROSODY_KEYS, "everyday_domains_pack")

    # Validate Campaign 9 Track 1: 4 Applied High-Stakes Domains Pack
    ad_domains = applied_domains_pack.get("domains", [])
    ad_totals = applied_domains_pack.get("totals", {})
    assert applied_domains_pack.get("epistemic_status") == "provisional", (
        f"Expected applied_domains_pack epistemic_status == 'provisional', found {applied_domains_pack.get('epistemic_status')!r}"
    )
    assert (
        type(applied_domains_pack.get("promoted_jobs")) is int
        and applied_domains_pack.get("promoted_jobs") == 0
    ), f"Expected applied_domains_pack promoted_jobs == 0 (int), found {applied_domains_pack.get('promoted_jobs')!r}"
    assert applied_domains_pack.get("total_jobs") == 18, (
        f"Expected applied_domains_pack total_jobs == 18, found {applied_domains_pack.get('total_jobs')!r}"
    )
    assert len(ad_domains) == 4, (
        f"Expected 4 applied domains, found {len(ad_domains)}"
    )
    assert ad_totals.get("disk_verified_ratio") == 1.0, (
        f"Expected applied_domains_pack disk_verified_ratio == 1.0, found {ad_totals.get('disk_verified_ratio')!r}"
    )
    assert ad_totals.get("techniques") == 16, (
        f"Expected applied_domains_pack techniques == 16, found {ad_totals.get('techniques')!r}"
    )
    assert ad_totals.get("verified_transcript_links") == 16 and ad_totals.get("disk_verified_count") == 16, (
        f"Expected 16/16 disk-verified applied domain links, found {ad_totals.get('disk_verified_count')!r}/{ad_totals.get('verified_transcript_links')!r}"
    )
    for dom in ad_domains:
        assert dom.get("epistemic_status") == "provisional" and dom.get("promoted_jobs") == 0, (
            f"Expected provisional applied domain with promoted_jobs == 0: {dom.get('id')!r}"
        )
        assert len(dom.get("techniques", [])) == 4, (
            f"Expected 4 techniques in applied domain {dom.get('id')!r}, found {len(dom.get('techniques', []))}"
        )
        assert all(
            lk.get("disk_verified") is True and lk.get("epistemic_status") == "provisional"
            for lk in dom.get("verified_transcript_links", [])
        ), f"Expected all transcript links disk_verified and provisional in {dom.get('id')!r}"
    assert_no_forbidden_keys(applied_domains_pack, FORBIDDEN_PROSODY_KEYS, "applied_domains_pack")

    # Validate Campaign 10 Track 2: Cross-Company & Per-Company Executive Communication Atlas
    ca_companies = company_communication_atlas.get("companies", [])
    ca_themes = company_communication_atlas.get("themes", [])
    ca_totals = company_communication_atlas.get("totals", {})
    assert company_communication_atlas.get("epistemic_status") == "provisional", (
        f"Expected company_communication_atlas epistemic_status == 'provisional', found {company_communication_atlas.get('epistemic_status')!r}"
    )
    assert (
        type(company_communication_atlas.get("promoted_jobs")) is int
        and company_communication_atlas.get("promoted_jobs") == 0
    ), f"Expected company_communication_atlas promoted_jobs == 0 (int), found {company_communication_atlas.get('promoted_jobs')!r}"
    assert company_communication_atlas.get("total_jobs") == 18, (
        f"Expected company_communication_atlas total_jobs == 18, found {company_communication_atlas.get('total_jobs')!r}"
    )
    assert len(ca_companies) >= 10, (
        f"Expected >=10 companies in company_communication_atlas, found {len(ca_companies)}"
    )
    assert ca_totals.get("disk_verified_ratio") == 1.0, (
        f"Expected company_communication_atlas disk_verified_ratio == 1.0, found {ca_totals.get('disk_verified_ratio')!r}"
    )
    ca_excerpts_total = 0
    for comp in ca_companies:
        assert comp.get("epistemic_status") == "provisional" and type(comp.get("promoted_jobs")) is int and comp.get("promoted_jobs") == 0, (
            f"Expected provisional company dossier with promoted_jobs == 0: {comp.get('ticker')!r}"
        )
        excerpts = comp.get("verified_excerpts", [])
        assert len(excerpts) >= 2, (
            f"Expected >=2 verified excerpts for {comp.get('ticker')!r}, found {len(excerpts)}"
        )
        assert all(
            ex.get("disk_verified") is True and ex.get("epistemic_status") == "provisional"
            for ex in excerpts
        ), f"Expected all excerpts disk_verified == True and provisional in {comp.get('ticker')!r}"
        ca_excerpts_total += len(excerpts)
    assert ca_totals.get("verified_excerpts") == ca_excerpts_total and ca_totals.get("disk_verified_count") == ca_excerpts_total, (
        f"Expected company_communication_atlas verified_excerpts/disk_verified_count == {ca_excerpts_total}, found {ca_totals.get('verified_excerpts')!r}/{ca_totals.get('disk_verified_count')!r}"
    )
    assert_no_forbidden_keys(company_communication_atlas, FORBIDDEN_PROSODY_KEYS, "company_communication_atlas")

    compact_excerpt_keys = (
        "id",
        "corpus",
        "source_type",
        "source_id",
        "source_title",
        "source_url",
        "source_file",
        "start_seconds",
        "arena",
        "arena_label",
        "role",
        "archetype_id",
        "move_family",
        "move_label",
        "turning_point_tag",
        "speaker",
        "quote",
        "epistemic_status",
    )
    evidence_search_index = {
        "epistemic_status": evidence_raw["epistemic_status"],
        "promoted_jobs": evidence_raw["promoted_jobs"],
        "total_jobs": evidence_raw.get("total_jobs", 18),
        "claim_boundary": evidence_raw.get("claim_boundary", ""),
        "totals": evidence_totals,
        "by_corpus": evidence_raw.get("by_corpus", {}),
        "by_arena": evidence_raw.get("by_arena", {}),
        "by_move_family": evidence_raw.get("by_move_family", {}),
        "excerpts": [
            {k: ex.get(k) for k in compact_excerpt_keys}
            for ex in evidence_excerpts
        ],
    }

    war_room_briefs_meta = {
        "epistemic_status": "provisional",
        "promoted_jobs": 0,
        "total_jobs": 18,
        "event_profiles": 14,
        "everyday_domain_profiles": 4,
        "applied_domain_profiles": 4,
        "claim_boundary": (
            "Provisional 1-page pre-event War-Room Brief generator across 14 arenas (6 core + 4 everyday + 4 applied high-stakes domains; 0/18 communication jobs promoted). "
            "Synthesizes local 585-transcript arena signatures and structural playbooks for self-practice only."
        ),
    }

    red_team_coach_meta = {
        "epistemic_status": "provisional",
        "promoted_jobs": 0,
        "total_jobs": 18,
        "personas": 13,
        "everyday_domain_profiles": 4,
        "applied_domain_profiles": 4,
        "vulnerability_categories": ["absolutes", "missing_denominators", "hidden_premises"],
        "claim_boundary": (
            "Provisional 100% client-side Red-Team My Talk scanner (0/18 communication jobs promoted). "
            "Flags absolutes, missing denominators, and hidden premises to generate 13-persona Two-Track sparring drills across 14 arenas only."
        ),
    }

    roleplay_mode_meta = {
        "epistemic_status": "provisional",
        "promoted_jobs": 0,
        "total_jobs": 18,
        "page": "roleplay.html",
        "arenas": 14,
        "observer_gates": 4,
        "export_record_type": "partner_roleplay_observer_scorecard",
        "claim_boundary": (
            "Provisional zero-backend Live 2-Person Partner Roleplay & Coach Room across 14 arenas (0/18 communication jobs promoted). "
            "Consented local peer practice only — never validated effectiveness proof and never fake confidence, charisma, persuasion, authority, or warmth scores."
        ),
    }
    assert_no_forbidden_keys(roleplay_mode_meta, FORBIDDEN_PROSODY_KEYS, "roleplay_mode")

    mastery_tracker_meta = {
        "epistemic_status": "provisional",
        "promoted_jobs": 0,
        "total_jobs": 18,
        "engines": 5,
        "plan_days": 14,
        "claim_boundary": (
            "Provisional local 5-Engine Skill Radar & 14-Day Adaptive Mastery Plan (0/18 communication jobs promoted). "
            "Computes self-practice readiness strictly from browser-local Studio logs — never validated effectiveness proof."
        ),
    }

    teleprompter_coach_meta = {
        "epistemic_status": "provisional",
        "promoted_jobs": 0,
        "total_jobs": 18,
        "supported_sources": ["talk_outline", "war_room_brief", "pasted_text", "sample"],
        "cue_tokens": ["[PAUSE]", "[DROP VOLUME]", "[SLOW DOWN]", "[HOLD EYE CONTACT]"],
        "arena_wpm_presets": [
            {
                "arena_id": b["arena_id"],
                "label": b["label"],
                "wpm_band": b["wpm_band"],
                "default_wpm": round(float(b["wpm_band"]["p50"])),
                "epistemic_status": "provisional",
            }
            for b in prosody_bands
        ],
        "claim_boundary": (
            "Provisional 100% client-side Live Teleprompter & Stage Coach (0/18 communication jobs promoted). "
            "Calibrates scroll pace strictly to descriptive Prosody & Turn-Timing Atlas WPM IQR bands — never fake charisma or confidence scores."
        ),
    }
    assert_no_forbidden_keys(teleprompter_coach_meta, FORBIDDEN_PROSODY_KEYS, "teleprompter_coach")

    workbook_flashcards: list[dict[str, Any]] = []
    for idx, card in enumerate(rhetoric_pack.get("cards", []), start=1):
        workbook_flashcards.append(
            {
                "id": f"wb-rh-{idx:02d}",
                "source_kind": "rhetoric_defense",
                "category": card.get("family", "rhetorical_devices"),
                "arena": "cross_arena",
                "title": card.get("title", ""),
                "trap_prompt": card.get("propaganda_mirror", ""),
                "structural_formula": card.get("structural_formula", ""),
                "counter_move": card.get("counter_move", ""),
                "ethical_use": card.get("ethical_use", ""),
                "practice_drill": card.get("practice_drill", ""),
                "non_fit_warning": card.get("non_fit_warning", ""),
                "epistemic_status": "provisional",
                "promoted_jobs": 0,
            }
        )
    for idx, pb in enumerate(master_architecture.get("playbooks", []), start=1):
        arenas = pb.get("target_arenas") or ["cross_arena"]
        beat_summary = " -> ".join(
            str(b.get("beat_label", "")).strip() for b in (pb.get("beats") or []) if b.get("beat_label")
        )
        workbook_flashcards.append(
            {
                "id": f"wb-pb-{idx:02d}",
                "source_kind": "master_playbook",
                "category": pb.get("engine_id", "master_playbook"),
                "arena": arenas[0],
                "title": pb.get("name", ""),
                "trap_prompt": f"When to deploy: {pb.get('when_to_deploy', '')} Escape valves closed: {pb.get('escape_valves_closed', '')}".strip(),
                "structural_formula": beat_summary,
                "counter_move": pb.get("counter_strategy", ""),
                "ethical_use": pb.get("live_room_signals", ""),
                "practice_drill": pb.get("drill_90s", ""),
                "non_fit_warning": "Provisional playbook — verify fit against live room stakes before deploying.",
                "epistemic_status": "provisional",
                "promoted_jobs": 0,
            }
        )
    ed_fc_idx = 0
    for dom in ed_domains:
        drill = dom.get("drill_90s", {})
        drill_text = (
            f"{drill.get('title', '')}: {drill.get('setup', '')}".strip(": ")
            if isinstance(drill, dict)
            else str(drill)
        )
        for tech in dom.get("techniques", []):
            ed_fc_idx += 1
            workbook_flashcards.append(
                {
                    "id": f"wb-ed-{ed_fc_idx:02d}",
                    "source_kind": "everyday_domain",
                    "category": dom["id"],
                    "arena": dom["id"],
                    "title": f"{dom.get('short_label', dom.get('title', ''))}: {tech.get('name', '')}",
                    "trap_prompt": f"{tech.get('trigger_trap', '')} Failure mode: {tech.get('failure_mode', '')}".strip(),
                    "structural_formula": tech.get("fill_in_blank", ""),
                    "counter_move": tech.get("counter_move", ""),
                    "ethical_use": tech.get("prosody_cue", ""),
                    "practice_drill": drill_text,
                    "non_fit_warning": dom.get("non_fit_warning", ""),
                    "epistemic_status": "provisional",
                    "promoted_jobs": 0,
                }
            )
    assert ed_fc_idx == 16, f"Expected 16 everyday-domain flashcards, found {ed_fc_idx}"

    ad_fc_idx = 0
    for dom in ad_domains:
        drill = dom.get("drill_90s", {})
        drill_text = (
            f"{drill.get('title', '')}: {drill.get('setup', '')}".strip(": ")
            if isinstance(drill, dict)
            else str(drill)
        )
        for tech in dom.get("techniques", []):
            ad_fc_idx += 1
            workbook_flashcards.append(
                {
                    "id": f"wb-ad-{ad_fc_idx:02d}",
                    "source_kind": "applied_domain",
                    "category": dom["id"],
                    "arena": dom["id"],
                    "title": f"{dom.get('short_label', dom.get('title', ''))}: {tech.get('name', '')}",
                    "trap_prompt": f"{tech.get('trigger_trap', '')} Failure mode: {tech.get('failure_mode', '')}".strip(),
                    "structural_formula": tech.get("fill_in_blank", ""),
                    "counter_move": tech.get("counter_move", ""),
                    "ethical_use": tech.get("prosody_cue", ""),
                    "practice_drill": drill_text,
                    "non_fit_warning": dom.get("non_fit_warning", ""),
                    "epistemic_status": "provisional",
                    "promoted_jobs": 0,
                }
            )
    assert ad_fc_idx == 16, f"Expected 16 applied-domain flashcards, found {ad_fc_idx}"
    assert len(workbook_flashcards) == 63, f"Expected 63 workbook flashcards, found {len(workbook_flashcards)}"

    field_workbook_bundle = {
        "epistemic_status": "provisional",
        "promoted_jobs": 0,
        "total_jobs": 18,
        "page": "workbook.html",
        "storage_key": "speaking_workbook_flashcards_v1",
        "flashcards_count": len(workbook_flashcards),
        "claim_boundary": (
            "Provisional standalone Offline Field Workbook & Trap-to-Counter Active-Recall Flashcards "
            "(63 cards across rhetoric defense, 15 master playbooks, 4 everyday high-stakes domains, and 4 applied high-stakes domains; 0/18 communication jobs promoted). "
            "Local-only study & print companion — never validated effectiveness proof."
        ),
        "flashcards": workbook_flashcards,
    }

    bundle = {
        "schema_version": "2.6",
        "product": "Speaking Practice Studio",
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
        "epistemic_boundary": (
            "All 18 communication-job cards (0/18 promoted), 55 presentation themes/subthemes, 24 compound triads, "
            "16 rhetoric/framing/propaganda-defense moves, 12 high-stakes arena deconstructions, "
            "5 master engines / 20 subthemes / 60 micro-techniques / 15 playbooks, "
            "4 Everyday High-Stakes Domains (16 techniques, 16 disk-verified transcript links), "
            "4 Applied High-Stakes Domains (16 techniques, 16 disk-verified transcript links), "
            f"Company & Executive Communication Atlas (companies.html; {len(ca_companies)} companies, {ca_totals.get('documents', 24)} primary SEC filings, {len(ca_themes)} themes, {ca_excerpts_total} 100% disk-verified verbatim excerpts), "
            "14-Arena Flight Simulator launcher, 13-persona / 39-round Live Adversarial Sparring Arena, "
            "Live 2-Person Partner Roleplay & Coach Room (roleplay.html), "
            "8 speaker archetypes & arena signatures, personal speech diagnostics, 1-page war-room briefs across 14 arenas, "
            "Red-Team My Talk adversarial drills, 505-transcript Prosody & Turn-Timing Arena IQR bands, "
            "5-Engine Skill Radar & 14-Day Mastery Plan self-tracking, "
            f"585-transcript Cross-Arena Move-Transition Escalation Atlas ({len(trans_examples)} 100% disk-verified examples across 6 arenas), "
            "Live Teleprompter & Stage Coach pacing bands, "
            f"Standalone Offline Field Workbook & Active-Recall Flashcards ({len(workbook_flashcards)} trap-to-counter cards), "
            f"8 primary-source masterclasses ({mc_total_beats} 100% disk-verified verbatim beats across 4 portals), "
            f"{len(evidence_excerpts)} disk-verified verbatim evidence excerpts across 18 corpora, "
            "primary-source SCOTUS, Senate, Debate & Keynote turn analyses, 15 novel multi-genre candidate themes, "
            "and 27 approaches remain provisional (0/18 promoted) until independent review, learner pilot, and blinded listener outcome gates close."
        ),
        "counts": {
            "approaches": len(approaches),
            "curricula": len(curricula),
            "communication_jobs": len(jobs),
            "presentation_patterns": len(presentation_patterns),
            "compound_triads": len(compound_triads),
            "style_concepts": len(style_concepts),
            "rhetoric_cards": len(rhetoric_pack.get("cards", [])),
            "arena_deconstructions": len(arena_pack.get("deconstructions", [])),
            "concept_tensions": len(deep_synthesis.get("concept_tensions", [])),
            "master_engines": len(master_architecture.get("engines", [])),
            "master_subthemes": len(master_architecture.get("subthemes", [])),
            "master_micro_techniques": master_architecture.get("summary", {}).get("micro_techniques", 60),
            "master_playbooks": len(master_architecture.get("playbooks", [])),
            "primary_source_proofs_wired": master_architecture.get("summary", {}).get("primary_source_proofs_wired", 0),
            "primary_adversarial_transcripts": adversarial_analysis.get("totals", {}).get("primary_transcripts", 0),
            "primary_adversarial_exchanges": len(adversarial_analysis.get("featured_exchanges", [])),
            "speaker_archetypes": len(speaker_archetypes["archetypes"]),
            "archetype_arenas": len(speaker_archetypes["arena_signatures"]),
            "evidence_search_excerpts": len(evidence_excerpts),
            "evidence_search_corpora": 18,
            "evidence_verified_pct": 100.0,
            "masterclasses": len(mc_list),
            "masterclass_case_studies": len(mc_list),
            "masterclass_beats": mc_total_beats,
            "masterclass_verified_pct": 100.0,
            "prosody_timestamped_transcripts": prosody_totals.get("timestamped_transcripts", 505),
            "prosody_arena_bands": len(prosody_bands),
            "prosody_pause_events": prosody_totals.get("total_pause_events", 0),
            "transition_atlas_transcripts": trans_totals.get("transcripts_scanned", 585),
            "transition_atlas_transitions": trans_totals.get("total_transitions", 0),
            "transition_atlas_verified_examples": len(trans_examples),
            "transition_atlas_verified_pct": 100.0,
            "everyday_domains": len(ed_domains),
            "everyday_domain_techniques": ed_totals.get("techniques", 16),
            "everyday_domain_verified_links": ed_totals.get("verified_transcript_links", 16),
            "applied_domains": len(ad_domains),
            "applied_domain_techniques": ad_totals.get("techniques", 16),
            "applied_domain_verified_links": ad_totals.get("verified_transcript_links", 16),
            "company_atlas_companies": len(ca_companies),
            "company_atlas_documents": ca_totals.get("documents", 24),
            "company_atlas_themes": ca_totals.get("themes", len(ca_themes)),
            "company_atlas_subthemes": ca_totals.get("subthemes", 0),
            "company_atlas_verified_excerpts": ca_excerpts_total,
            "company_atlas_verified_pct": 100.0,
            "sparring_personas": 13,
            "sparring_rounds": 39,
            "flight_simulator_arenas": 14,
            "workbook_flashcards": len(workbook_flashcards),
            "novel_candidates": len(novel_candidates.get("candidates", [])),
            "promoted_jobs": promotion_status.get("summary", {}).get("promoted_jobs", 0),
            "prompt_families": len(prompt_families),
            "prompts": sum(len(f["prompts"]) for f in prompt_families),
            "preflight_checklists": len(checklists),
            "live_missions": len(missions),
            "sprint_weeks": len(sprint_weeks),
        },
        "jobs_meta": jobs_meta,
        "promotion_status": promotion_status,
        "novel_pattern_candidates": novel_candidates,
        "rhetoric_persuasion_pack": rhetoric_pack,
        "arena_deconstruction_pack": arena_pack,
        "deep_synthesis": deep_synthesis,
        "master_architecture": master_architecture,
        "adversarial_analysis": adversarial_analysis,
        "speaker_archetypes": speaker_archetypes,
        "evidence_search_index": evidence_search_index,
        "masterclass_case_studies": masterclasses_raw,
        "prosody_timing_atlas": prosody_raw,
        "transition_escalation_atlas": transition_raw,
        "everyday_domains_pack": everyday_domains_pack,
        "applied_domains_pack": applied_domains_pack,
        "company_communication_atlas": company_communication_atlas,
        "roleplay_mode": roleplay_mode_meta,
        "teleprompter_coach": teleprompter_coach_meta,
        "field_workbook": field_workbook_bundle,
        "war_room_briefs": war_room_briefs_meta,
        "red_team_coach": red_team_coach_meta,
        "mastery_tracker": mastery_tracker_meta,
        "diagnostic": {
            "rooms": DIAGNOSTIC_ROOMS,
            "frictions": DIAGNOSTIC_FRICTIONS,
        },
        "approaches": approaches,
        "curricula": curricula,
        "communication_jobs": jobs,
        "presentation_patterns": presentation_patterns,
        "compound_triads": compound_triads,
        "style_concepts": style_concepts,
        "prompt_families": prompt_families,
        "preflight_checklists": checklists,
        "sixty_second_reset": reset_steps,
        "live_missions": missions,
        "sprint_weeks": sprint_weeks,
    }

    json_out = ROOT / "site/studio-data.json"
    js_out = ROOT / "site/studio-data.js"
    payload = json.dumps(bundle, indent=2, ensure_ascii=False)
    json_out.write_text(payload + "\n", encoding="utf-8")
    js_out.write_text(
        "// Auto-generated by scripts/build_speaking_studio_bundle.py — do not edit by hand.\n"
        f"window.SPEAKING_STUDIO_DATA = {payload};\n",
        encoding="utf-8",
    )
    print(
        f"Built Speaking Studio bundle (schema {bundle['schema_version']}): {bundle['counts']['approaches']} approaches, "
        f"{bundle['counts']['curricula']} curricula, {bundle['counts']['communication_jobs']} jobs "
        f"({bundle['counts']['promoted_jobs']}/18 promoted), "
        f"{bundle['counts']['presentation_patterns']} themes/subthemes, "
        f"{bundle['counts']['compound_triads']} triads, "
        f"{bundle['counts']['style_concepts']} style concepts, "
        f"{bundle['counts']['rhetoric_cards']} rhetoric/framing cards, "
        f"{bundle['counts']['arena_deconstructions']} arena deconstructions, "
        f"{bundle['counts']['concept_tensions']} concept tensions, "
        f"{bundle['counts']['master_engines']} master engines / {bundle['counts']['master_playbooks']} playbooks, "
        f"{bundle['counts']['everyday_domains']} everyday domains ({bundle['counts']['everyday_domain_techniques']} techniques, {bundle['counts']['everyday_domain_verified_links']} verified links), "
        f"{bundle['counts']['applied_domains']} applied domains ({bundle['counts']['applied_domain_techniques']} techniques, {bundle['counts']['applied_domain_verified_links']} verified links), "
        f"{bundle['counts']['flight_simulator_arenas']} flight-simulator arenas / {bundle['counts']['sparring_personas']} sparring personas ({bundle['counts']['sparring_rounds']} rounds), "
        f"{bundle['counts']['primary_adversarial_transcripts']} primary adversarial transcripts, "
        f"{bundle['counts']['speaker_archetypes']} speaker archetypes across {bundle['counts']['archetype_arenas']} arenas, "
        f"{bundle['counts']['masterclasses']} masterclasses ({bundle['counts']['masterclass_beats']} verified beats), "
        f"{bundle['counts']['transition_atlas_transitions']} transitions across {bundle['counts']['transition_atlas_transcripts']} transcripts "
        f"({bundle['counts']['transition_atlas_verified_examples']} verified examples), "
        f"{bundle['counts']['workbook_flashcards']} workbook flashcards, "
        f"{bundle['counts']['evidence_search_excerpts']} disk-verified verbatim evidence excerpts across {bundle['counts']['evidence_search_corpora']} corpora."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
