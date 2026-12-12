# 09. Duplicate-Content Reduction Exploration

- **Date:** 2026-12-12
- **Session ID:** `d07af063-9c1b-4be1-9bc0-4b815e538f7c`
- **Transcript Steps:** 224–233

---

## User Prompt (2026-12-11T19:21:28Z)

Explore duplicate-content reduction in the current query-expanded TF-IDF retrieval. Identify overlapping information among the top 3 retrieved KB entries and test removing only genuinely redundant content. Preserve every unique fact, especially medical safety, order policies and product conditions. Compare context tokens and required-fact coverage across all 15 questions. Do not modify optimized.py or existing result files yet. No Gemini API calls. Update ai-logs with findings.

## Findings & Token Comparison

- **Method:** Sentence-level TF-IDF cosine deduplication (`sim_threshold = 0.55`) across the top-3 retrieved KB entries.
- **Genuine Redundancies Removed (4 of 15 questions):**
  - **Q3 (Pregnancy):** `kb-015` (all 3 sentences, `sim=0.58–0.95` vs. `kb-003`) removed → `-56` est. tokens (`228 -> 172`).
  - **Q11 (Heart/Medication):** `kb-003` (all 3 sentences, `sim=0.58–0.95` vs. `kb-015`) removed → `-52` est. tokens (`247 -> 195`).
  - **Q4 (Cold Brew Caffeine):** `kb-012` (`sim=0.72` vs. `kb-005` instant coffee sentence) removed → `-31` est. tokens (`195 -> 164`).
  - **Q15 (Hinglish Instant Coffee):** `kb-005` sentence 2 (`sim=0.72` vs. `kb-012`) removed while keeping `kb-005` sentence 1 → `-10` est. tokens (`191 -> 181`).
- **Preserved Facts:** **15 / 15** required facts preserved (medical safety, order policies `kb-004`/`kb-009`/`kb-014`, and product conditions untouched).
- **Average Context Tokens:** `193.5` → `184.5` (with header reformat) / `183.6` (with original header format), ~5% overall reduction and 21–25% reduction on overlapping medical/caffeine queries.
