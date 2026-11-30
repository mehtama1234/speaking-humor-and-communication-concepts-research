# Multi-Portal Expansion Plan (Waves 3–4)

For learner-facing speaking moves and drills, pair this note with
`analysis/transcript-backed-concrete-speaking-approaches.md`.

## Purpose

Expand the speaking research system beyond Wave 1 coaching channels and Wave 2
comedy/TED talks into five underrepresented real-world speaking genres, while
keeping repository size bounded (`slim_v1` metadata, 20–40 items per wave) and
preserving strict provisional claim boundaries.

## Target Genres & Planned Waves

The machine-readable registry lives in
`analysis/multi-portal-expansion-plan.json` and covers:

1. **Adversarial Q&A & Debates:** Oxford Union (`oxford-union-wave-3`), Stanford GSB Founder Q&A (`stanford-gsb-qa-wave-3`).
2. **Complex & Technical Explanations:** 3Blue1Brown (`3blue1brown-wave-3`), Veritasium (`veritasium-wave-3`).
3. **Executive & Investor Rooms:** Y Combinator (`yc-founder-talks-wave-4`), Public Earnings Call Q&A (`public-earnings-qa-wave-4`, non-YouTube portal).
4. **Live Storytelling & Timing:** The Moth (`the-moth-wave-4`, podcast/web portal).
5. **Multilingual & Global Clarity:** International TEDx / Global Keynotes (`global-keynotes-wave-4`).

## Execution Command

Preview any planned wave without network calls:

```bash
python3 scripts/run_source_wave.py --slug oxford-union-wave-3 --dry-run
```

Run a YouTube wave end-to-end (manifest → stratified starter selection → slim
transcript capture → Studio bundle rebuild → validators):

```bash
python3 scripts/run_source_wave.py --slug oxford-union-wave-3
```

Import a non-YouTube portal wave (podcasts, earnings calls, debate transcripts):

```bash
python3 scripts/import_portal_transcripts.py \
  --portal earnings \
  --slug public-earnings-qa-wave-4 \
  --input-dir /path/to/transcripts \
  --title "Public Earnings Call Analyst Q&A Transcripts"
```

## Epistemic Boundary

Every newly ingested wave enters the system as `provisional` candidate material
for pattern discovery and contextual review. No wave automatically promotes a
theme, subtheme, or speaking move to `reviewed` or `outcome_tested`.
