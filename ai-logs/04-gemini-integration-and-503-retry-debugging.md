# 04. Gemini API Integration & 503/429 Retry Debugging

- **Date:** 2026-12-11
- **Session ID:** `d07af063-9c1b-4be1-9bc0-4b815e538f7c`
- **Transcript Steps:** 75–104

---

## User Prompt (2026-12-11T15:26:59Z)

Connect the existing `call_llm()` function in `part-b/baseline.py` to the Google Gemini API using the `google-genai` Python SDK.

Read `LLM_MODEL` and `LLM_API_KEY` from `.env`. Return the generated answer and actual input/output token counts from the API response.

Keep the existing baseline logic unchanged. Add proper error handling and don't expose the API key. Do not implement TF-IDF yet.

### Tool Interactions (2026-12-11T15:26:59Z)

- `update_focus`
- `run_command`

### Tool Interactions (2026-12-11T15:27:11Z)

- `edit_file`
- `run_command`

### Tool Interactions (2026-12-11T15:27:25Z)

- `run_command`

### Tool Interactions (2026-12-11T15:27:44Z)

- `edit_file`
- `edit_file`

### Tool Interactions (2026-12-11T15:27:57Z)

- `run_command`
- `write_file`

### Tool Interactions (2026-12-11T15:28:34Z)

- `run_command`

### Tool Interactions (2026-12-11T15:28:51Z)

- `run_command`

## Assistant Response (2026-12-11T15:29:03Z)

I have connected `call_llm(system, user)` in [baseline.py](file:///c:/Users/DELL/Desktop/College/Gutbasket/gutbasket-tech-assignment/part-b/baseline.py) to the Google Gemini API using the `google-genai` SDK.

### Changes Made
- [baseline.py](file:///c:/Users/DELL/Desktop/College/Gutbasket/gutbasket-tech-assignment/part-b/baseline.py):
  - Imported `genai`, `types`, and `APIError` from `google.genai`.
  - Updated `call_llm(system, user)` to read `LLM_API_KEY` and `LLM_MODEL` from `.env` (via `python-dotenv`), validate both are present without exposing `LLM_API_KEY`, call `client.models.generate_content(...)` with `system_instruction=system`, handle `APIError` and empty responses/missing `usage_metadata`, and return `(answer_text, input_tokens, output_tokens)` from `response.usage_metadata` (`prompt_token_count` and `candidates_token_count`).
  - Kept `load_kb()`, `SYSTEM_PROMPT`, `answer()`, `load_questions()`, and `main()` unchanged, and did not implement TF-IDF or touch Part C.
- [requirements.txt](file:///c:/Users/DELL/Desktop/College/Gutbasket/gutbasket-tech-assignment/requirements.txt): Added `google-genai`.
- [.env.example](file:///c:/Users/DELL/Desktop/College/Gutbasket/gutbasket-tech-assignment/.env.example): Added `LLM_MODEL` and `LLM_API_KEY` template variables.

### Verification
- Confirmed `google-genai` is installed in `.venv`.
- Ran `.venv\Scripts\python.exe -m py_compile part-b/baseline.py` and verified `baseline.load_kb()` (15 KB entries) and `baseline.load_questions()` (15 questions) — passed.

### To Run
1. Ensure `.env` at the repo root has your `LLM_MODEL` (e.g., `gemini-2.5-flash`) and `LLM_API_KEY`.
2. Run:
   ```powershell
   .venv\Scripts\python.exe part-b/baseline.py
   ```
   This will generate `part-b/results/baseline_results.json`.

## User Prompt (2026-12-11T15:31:32Z)

Update `call_llm()` in `part-b/baseline.py` to handle Gemini HTTP 503 and 429 errors.

Add up to 4 retry attempts with exponential backoff (2, 4, 8 seconds). Keep the existing API integration and baseline logic unchanged.

Also update `main()` to save results after each successfully answered question, so a failed request doesn't lose previous results.

Do not fabricate answers or token counts. Keep the code simple.

### Tool Interactions (2026-12-11T15:31:32Z)

- `read_file`

### Tool Interactions (2026-12-11T15:31:37Z)

- `update_focus`
- `edit_file`

### Tool Interactions (2026-12-11T15:31:46Z)

- `run_command`

## Assistant Response (2026-12-11T15:31:58Z)

Updated [baseline.py](file:///c:/Users/DELL/Desktop/College/Gutbasket/gutbasket-tech-assignment/part-b/baseline.py) with retry handling and incremental result saving:

### Changes Made
- **`call_llm()`:** Added up to 4 attempts for Gemini `APIError` responses with status codes `429` and `503`, sleeping with exponential backoff (`2`, `4`, `8` seconds) between retries. Non-retryable errors and exhausted retries raise `RuntimeError` without exposing `LLM_API_KEY`.
- **`main()`:** Creates `part-b/results/` upfront and writes `part-b/results/baseline_results.json` after each successfully answered question so earlier results are preserved if a later request fails.

### Verification
- `py_compile` passed on [baseline.py](file:///c:/Users/DELL/Desktop/College/Gutbasket/gutbasket-tech-assignment/part-b/baseline.py).
- Mocked `APIError(503)` / `APIError(429)` sequence verified 4 attempts with `[2, 4, 8]` second backoff delays.
