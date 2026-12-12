# AI Coding Session Logs

This folder contains the exported AI coding session logs for the Gutbasket Tech Intern Take-home Assignment.

## Readable Markdown Logs (`2026-12-11`)

1. [01-project-planning-and-requirements.md](file:///c:/Users/DELL/Desktop/College/Gutbasket/gutbasket-tech-assignment/ai-logs/01-project-planning-and-requirements.md) — Reading `Software_Engineer_Take_home_assign_.pdf`, technology selection (Python, Streamlit, SQLite, Scikit-learn TF-IDF), repository gap analysis, and `docs/REQUIREMENTS.md`.
2. [02-knowledge-base-and-evaluation-dataset.md](file:///c:/Users/DELL/Desktop/College/Gutbasket/gutbasket-tech-assignment/ai-logs/02-knowledge-base-and-evaluation-dataset.md) — Creating `part-b/kb/kb-001.txt`–`kb-015.txt`, updating `kb-006.txt`–`kb-015.txt`, and creating `part-b/eval/questions.txt` and `part-b/eval/expected.md`.
3. [03-baseline-implementation.md](file:///c:/Users/DELL/Desktop/College/Gutbasket/gutbasket-tech-assignment/ai-logs/03-baseline-implementation.md) — Implementing `part-b/baseline.py` from the assignment starter code.
4. [04-gemini-integration-and-503-retry-debugging.md](file:///c:/Users/DELL/Desktop/College/Gutbasket/gutbasket-tech-assignment/ai-logs/04-gemini-integration-and-503-retry-debugging.md) — Integrating `google-genai` in `call_llm()` and adding HTTP 503/429 exponential-backoff retries + incremental result saving.
5. [05-tfidf-optimized-implementation.md](file:///c:/Users/DELL/Desktop/College/Gutbasket/gutbasket-tech-assignment/ai-logs/05-tfidf-optimized-implementation.md) — Implementing `part-b/optimized.py` with Scikit-learn TF-IDF (top-3 KB retrieval, leading question-number stripping, safe no-match fallback) and running all 15 evaluation questions.
6. [06-tfidf-retrieval-inspection.md](file:///c:/Users/DELL/Desktop/College/Gutbasket/gutbasket-tech-assignment/ai-logs/06-tfidf-retrieval-inspection.md) — Inspecting top-3 KB retrieval scores across all 15 questions and comparing `ngram_range=(1, 1)` vs. `(1, 2)`.
7. [07-query-expansion-improvement.md](file:///c:/Users/DELL/Desktop/College/Gutbasket/gutbasket-tech-assignment/ai-logs/07-query-expansion-improvement.md) — Adding lightweight domain & Hinglish query expansion to `part-b/optimized.py` and comparing before/after retrieval across all 15 questions.
8. [08-sentence-level-retrieval-exploration.md](file:///c:/Users/DELL/Desktop/College/Gutbasket/gutbasket-tech-assignment/ai-logs/08-sentence-level-retrieval-exploration.md) — `TOP_K = 1, 2, 3` ablation and sentence-level KB retrieval exploration (keeping full-entry `TOP_K = 3`).
9. [09-duplicate-content-reduction.md](file:///c:/Users/DELL/Desktop/College/Gutbasket/gutbasket-tech-assignment/ai-logs/09-duplicate-content-reduction.md) — Duplicate-content reduction across top-3 retrieved KB entries (removing redundant `kb-003`/`kb-015` and `kb-005`/`kb-012` overlaps with 100% fact preservation).
10. [10-live-progress-and-summary-stats.md](file:///c:/Users/DELL/Desktop/College/Gutbasket/gutbasket-tech-assignment/ai-logs/10-live-progress-and-summary-stats.md) — Adding live per-question CMD progress, retry attempt logging, and completion summary metrics to `baseline.py` and `optimized.py`.
11. [11-llm-as-a-judge-evaluation.md](file:///c:/Users/DELL/Desktop/College/Gutbasket/gutbasket-tech-assignment/ai-logs/11-llm-as-a-judge-evaluation.md) — Implementing single-batch LLM-as-a-Judge evaluation (`part-b/llm_judge.py`) with `gemini-4-hydrogen`, generating `part-b/results/llm_judge_results.json` and `part-b/quality_comparison.md`, and reporting judge API cost separately.

## Readable Markdown Logs (`2026-12-12` — Part C)

12. [12-part-c-order-management-dashboard.md](file:///c:/Users/DELL/Desktop/College/Gutbasket/gutbasket-tech-assignment/ai-logs/12-part-c-order-management-dashboard.md) — Implementing Part C (`part-c/orders.csv`, `tickets.csv`, `generate_data.py`, `database.py`, `app.py`, `tests/test_part_c.py`), verifying with `pytest` and headless Streamlit health check, and documenting 100,000-order scaling in `README.md`.

13-claude-online-part-c-development.md — Using Claude's online interface (not Antigravity) to generate and refine part-c/app.py, implement the single-page dashboard, and fix SQLite connection errors by matching function calls to the existing database.py signatures. This is a manually prepared development summary, not a raw conversation export.

## Raw Antigravity Session Export

- [antigravity/README.md](file:///c:/Users/DELL/Desktop/College/Gutbasket/gutbasket-tech-assignment/ai-logs/antigravity/README.md)
- [antigravity/session-d07af063-transcript.jsonl](file:///c:/Users/DELL/Desktop/College/Gutbasket/gutbasket-tech-assignment/ai-logs/antigravity/session-d07af063-transcript.jsonl)
- [antigravity/session-a7a2d60d-transcript.jsonl](file:///c:/Users/DELL/Desktop/College/Gutbasket/gutbasket-tech-assignment/ai-logs/antigravity/session-a7a2d60d-transcript.jsonl)

## History Not Covered Here (Manual Export Needed If Applicable)

- **Baseline execution & terminal output:** `part-b/baseline.py` was executed outside this chat session to generate `part-b/results/baseline_results.json` (15 results). Any terminal logs or manual scoring notes from that run are not in this session's transcript.
- **Earlier / separate sessions:** If any initial project setup or other conversations occurred in separate Antigravity sessions or external tools, they are not accessible from this session and must be exported manually.
