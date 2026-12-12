# 03. Part B Baseline Implementation

- **Date:** 2026-12-11
- **Session ID:** `d07af063-9c1b-4be1-9bc0-4b815e538f7c`
- **Transcript Steps:** 68–74

---

## User Prompt (2026-12-11T15:21:33Z)

Implement `part-b/baseline.py` now using the original assignment starter code. Load all KB files in sorted order and include the complete KB in every LLM prompt. Read all 15 evaluation questions, call the LLM through a configurable `call_llm(system, user)` function, and save answers, actual token counts, and latency to `part-b/results/baseline_results.json`.

Keep the provider configurable for now. Don't hardcode API keys or fabricate results. Use reliable relative paths. Keep the code simple and don't modify Part C or implement TF-IDF yet.

Write the code directly into the repository, then show me what you implemented and what is still needed to run it.

### Tool Interactions (2026-12-11T15:21:33Z)

- `update_focus`
- `write_file`

### Tool Interactions (2026-12-11T15:21:48Z)

- `run_command`

## Assistant Response (2026-12-11T15:21:57Z)

I have implemented [baseline.py](file:///c:/Users/DELL/Desktop/College/Gutbasket/gutbasket-tech-assignment/part-b/baseline.py) based on the assignment starter code, without modifying Part C or implementing TF-IDF retrieval.

### What Was Implemented ([baseline.py](file:///c:/Users/DELL/Desktop/College/Gutbasket/gutbasket-tech-assignment/part-b/baseline.py))
- **Reliable Relative Paths:** Uses `Path(__file__).resolve().parent` to locate `part-b/kb/`, `part-b/eval/questions.txt`, and `part-b/results/baseline_results.json`, so the script works regardless of the working directory it is invoked from.
- **`load_kb()`:** Reads and concatenates all files in `part-b/kb/` in sorted order (`kb-001.txt` through `kb-015.txt`).
- **`SYSTEM_PROMPT`:** Preserves the exact starter prompt instructing Brew Buddy to answer only from the KB, escalate to support when unsure, and never give medical advice.
- **`call_llm(system, user)`:** Loads `.env` via `python-dotenv`, reads `LLM_PROVIDER`, `LLM_MODEL`, and `LLM_API_KEY` from environment variables (no hardcoded keys), and raises `NotImplementedError` until a provider SDK is wired in.
- **`answer(question, kb=None)`:** Formats `SYSTEM_PROMPT` with the full KB, times `call_llm()`, and returns `{question, answer, input_tokens, output_tokens, latency_s}`.
- **`main()`:** Loads all 15 questions from [questions.txt](file:///c:/Users/DELL/Desktop/College/Gutbasket/gutbasket-tech-assignment/part-b/eval/questions.txt), runs `answer()` for each, and writes the output JSON to `part-b/results/baseline_results.json`.

### Verification
- `python -m py_compile part-b/baseline.py` passed.
- Dry-run import check confirmed `load_kb()` loads all **15** KB entries (`2751` characters) and `load_questions()` loads all **15** questions.

### What Is Still Needed to Run It
1. **Choose an LLM provider** (e.g., Gemini, Groq, OpenAI, or Anthropic) and install its Python SDK in `requirements.txt` / `.venv`.
2. **Configure environment variables** in `.env` (and document them in `.env.example`): `LLM_PROVIDER`, `LLM_MODEL`, and `LLM_API_KEY`.
3. **Wire the provider SDK call into `call_llm(system, user)`** in [baseline.py](file:///c:/Users/DELL/Desktop/College/Gutbasket/gutbasket-tech-assignment/part-b/baseline.py) so it returns `(answer_text, input_tokens, output_tokens)` using the provider's actual token usage fields.
4. **Execute `python part-b/baseline.py`** to generate `part-b/results/baseline_results.json`.
