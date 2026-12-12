# 07. Lightweight Query Expansion for TF-IDF Retrieval

- **Date:** 2026-12-12
- **Session ID:** `d07af063-9c1b-4be1-9bc0-4b815e538f7c`
- **Transcript Steps:** 179–194

---

## User Prompt (2026-12-11T19:13:02Z)

Improve TF-IDF retrieval using lightweight query expansion. Keep the current unigram model as the baseline.

Focus on Q3 (pregnancy), Q13 (delayed order), and Q14 (Hinglish shelf-life). Add relevant domain synonyms without modifying the original KB files.

Compare retrieval before and after expansion for all 15 questions. Check whether irrelevant entries like kb-011 are being selected unnecessarily. Do not change the Gemini integration or run API evaluations yet.

Preserve existing results and update ai-logs with actual changes and findings.

### Tool Interactions (2026-12-11T19:13:02Z)

- `update_focus`
- `run_command`

### Tool Interactions (2026-12-11T19:13:23Z)

- `update_focus`
- `edit_file`

### Tool Interactions (2026-12-11T19:13:34Z)

- `run_command`

## Assistant Response (2026-12-11T19:13:48Z)

I have launched a verification run of `TfidfKBRetriever` in `part-b/optimized.py` across all 15 questions and am waiting for it to finish.

### Tool Interactions (2026-12-11T19:13:53Z)

- `update_focus`
- `run_command`

### Tool Interactions (2026-12-11T19:14:03Z)

- `write_file`
- `run_command`
- `edit_file`

## Changes & Before/After Retrieval Comparison

- **Implementation (`part-b/optimized.py`):** Added `QUERY_SYNONYMS` and `expand_query()` while keeping the unigram `TfidfVectorizer(stop_words="english")` model and `MIN_SIMILARITY = 0.05`.
- **Q3 (Pregnancy):** `kb-005, kb-001, kb-003 (0.260)` -> `kb-003 (0.558), kb-015 (0.548), kb-005 (0.182)`.
- **Q6 (Discount/Shipping):** `kb-006, kb-007, kb-011 (0.075)` -> `kb-007 (0.571), kb-006 (0.412)` (unnecessary `kb-011` match eliminated).
- **Q11 (Heart/Medication):** `kb-003, kb-008, kb-015` -> `kb-015 (0.569), kb-003 (0.558), kb-008 (0.077)`.
- **Q13 (Delayed Order):** `kb-014, kb-009, kb-012` -> `kb-014 (0.508), kb-004 (0.448), kb-009 (0.311)` (`kb-004` added, `kb-012` removed).
- **Q14 (Hinglish Shelf-life):** `kb-002 (0.403), kb-005, kb-001 (0.174)` -> `kb-001 (0.539), kb-004 (0.152)`.
- **Preserved:** `part-b/baseline.py`, `part-b/kb/*`, and `part-b/results/*` were not modified; no Gemini API calls were run.
