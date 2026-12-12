# 05. TF-IDF Optimized Brew Buddy Implementation & Run

- **Date:** 2026-12-11
- **Session ID:** `d07af063-9c1b-4be1-9bc0-4b815e538f7c`
- **Transcript Steps:** 128–162

---

## User Prompt (2026-12-11T15:41:58Z)

Now implement the optimized Brew Buddy version in `part-b/optimized.py` using Scikit-learn TF-IDF.

- Retrieve the top 3 most relevant KB entries for each question.
- Send only the retrieved entries to Gemini instead of the complete KB.
- Use the same Gemini model, system instructions, evaluation questions, and output format as the baseline.
- Record actual input tokens, output tokens, and latency for all 15 questions.
- Save results to `part-b/results/optimized_results.json`.
- Handle questions with no relevant KB match safely by saying the information is unavailable and offering support.
- Keep the implementation simple.
- Do not modify `baseline.py` or Part C.

**AI Logs:** After completing this task, update the `ai-logs/` folder with the actual Antigravity conversation, prompts, responses, and relevant implementation decisions. Do not fabricate missing history.

After implementation, run the optimized version if the API is available. Show me the files changed, execution results, and any remaining issues.

### Tool Interactions (2026-12-11T15:41:58Z)

- `update_focus`
- `run_command`

## Assistant Response (2026-12-11T15:42:18Z)

I have launched a TF-IDF similarity check across the 15 evaluation questions and am waiting for it to finish.

### Tool Interactions (2026-12-11T15:42:36Z)

- `update_focus`
- `write_file`

### Tool Interactions (2026-12-11T15:42:52Z)

- `update_focus`
- `run_command`

### Tool Interactions (2026-12-11T15:43:11Z)

- `run_command`

## Assistant Response (2026-12-11T15:43:43Z)

I have launched `part-b/optimized.py` to evaluate all 15 questions and am waiting for it to finish.

### Tool Interactions (2026-12-11T15:44:43Z)

- `manage_task`
- `run_command`

## Assistant Response (2026-12-11T15:44:59Z)

`part-b/optimized.py` is currently in progress (10 of 15 questions completed and saved). Waiting for the remaining 5 questions to finish.

### Tool Interactions (2026-12-11T15:47:54Z)

- `update_focus`
- `run_command`

### Tool Interactions (2026-12-11T15:48:08Z)

- `run_command`

### Tool Interactions (2026-12-11T15:48:24Z)

- `edit_file`
- `run_command`
- `edit_file`
- `edit_file`

### Tool Interactions (2026-12-11T15:48:41Z)

- `write_file`
- `run_command`

## Assistant Response (2026-12-11T15:48:56Z)

I have implemented the Scikit-learn TF-IDF optimized version in [optimized.py](file:///c:/Users/DELL/Desktop/College/Gutbasket/gutbasket-tech-assignment/part-b/optimized.py), run it on all 15 evaluation questions, and updated `ai-logs/`. Neither [baseline.py](file:///c:/Users/DELL/Desktop/College/Gutbasket/gutbasket-tech-assignment/part-b/baseline.py) nor Part C was modified.

### Files Changed
- [optimized.py](file:///c:/Users/DELL/Desktop/College/Gutbasket/gutbasket-tech-assignment/part-b/optimized.py):
  - `load_kb_entries()` loads each KB file (`kb-001.txt`–`kb-015.txt`) as an individual entry.
  - `TfidfKBRetriever` fits `TfidfVectorizer(stop_words="english")` on the 15 KB entries, strips leading question numbering (`^\d+\.\s*`) from the query so numbers like `12.` do not spuriously match numbers in KB text (e.g., `12–16 hours`), and retrieves up to the top 3 entries with cosine similarity `>= 0.05`.
  - When no KB entry meets the similarity threshold (`0.05`), `answer()` safely returns `NO_MATCH_RESPONSE` (stating the information is unavailable and offering support) without calling the LLM.
  - Reuses `SYSTEM_PROMPT`, `call_llm`, and `load_questions` from [baseline.py](file:///c:/Users/DELL/Desktop/College/Gutbasket/gutbasket-tech-assignment/part-b/baseline.py) and saves results incrementally to [optimized_results.json](file:///c:/Users/DELL/Desktop/College/Gutbasket/gutbasket-tech-assignment/part-b/results/optimized_results.json).
- [optimized_results.json](file:///c:/Users/DELL/Desktop/College/Gutbasket/gutbasket-tech-assignment/part-b/results/optimized_results.json) — Output for all 15 questions.
- **AI Logs updated:**
  - [05-tfidf-optimized-implementation.md](file:///c:/Users/DELL/Desktop/College/Gutbasket/gutbasket-tech-assignment/ai-logs/05-tfidf-optimized-implementation.md)
  - [README.md](file:///c:/Users/DELL/Desktop/College/Gutbasket/gutbasket-tech-assignment/ai-logs/README.md)
  - [antigravity/README.md](file:///c:/Users/DELL/Desktop/College/Gutbasket/gutbasket-tech-assignment/ai-logs/antigravity/README.md)
  - [session-d07af063-transcript.jsonl](file:///c:/Users/DELL/Desktop/College/Gutbasket/gutbasket-tech-assignment/ai-logs/antigravity/session-d07af063-transcript.jsonl)

### Execution Results (15 Questions)

| Version | Avg Input Tokens | Avg Output Tokens | Avg Latency (s) |
| :--- | :---: | :---: | :---: |
| Baseline ([baseline_results.json](file:///c:/Users/DELL/Desktop/College/Gutbasket/gutbasket-tech-assignment/part-b/results/baseline_results.json)) | 809.07 | 38.93 | 5.81 |
| Optimized ([optimized_results.json](file:///c:/Users/DELL/Desktop/College/Gutbasket/gutbasket-tech-assignment/part-b/results/optimized_results.json)) | 205.47 | 37.60 | 17.03 |

- **Input token reduction:** ~74.6% fewer input tokens on average (`809.07` → `205.47`).
- **Off-topic handling:** Question 12 (`"12. Who won the IPL?"`) matched no KB entries above threshold and returned the fallback support message with `0` input and `0` output tokens (vs. `799` input / `19` output tokens in Baseline).

### Remaining Issues / Notes
- **Higher average latency on this run (`17.03s` vs. `5.81s`):** Total wall-clock time for `optimized.py` was `4m21s` because Gemini returned transient `503`/`429` errors on some requests, triggering the exponential-backoff retries in `call_llm()`.
- **Manual answer-quality scoring:** Both result files still need to be scored against [expected.md](file:///c:/Users/DELL/Desktop/College/Gutbasket/gutbasket-tech-assignment/part-b/eval/expected.md) (`Good answers (out of 15)`) and added to `README.md` with the cost formula.
- **Sandbox network restriction:** Live Gemini API calls require running outside the terminal sandbox (`BypassSandbox: true` or directly in your local terminal).
