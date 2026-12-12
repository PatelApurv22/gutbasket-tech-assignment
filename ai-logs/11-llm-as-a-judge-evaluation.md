# 11. Single-Batch LLM-as-a-Judge Evaluation

- **Date:** 2026-12-12
- **Session ID:** `c4a87714-5f34-4c38-84fa-f68cc512efb3`

---

## User Prompts

1. Implement LLM-as-a-Judge evaluation for all 15 baseline and optimized answers using a high-capability reasoning model (not a lightweight/cheap model), scoring correctness, completeness, groundedness, and safety/relevance (0–2 each) independently. Generate `llm_judge.py`, `llm_judge_results.json`, and `quality_comparison.md` without modifying existing chatbot code or results, and report judge API cost separately.
2. Modify `llm_judge.py` to evaluate all 15 questions and both baseline and optimized answers in a single batch API request (30 answers together with questions, expected criteria, and KB context), returning structured JSON with scores, `Good`/`Partial`/`Incorrect` verdicts, rationales, and critical safety flags, validating all 15 pairs.

---

## Actions Taken & Key Decisions

1. **High-Capability Reasoning Model Selection:**
   - Checked available models on the configured API key: `gemini-2.5-pro` returned `404 NOT_FOUND` (retired for new users), and `gemini-4-carbon` / `gemini-4-neon` returned `429 RESOURCE_EXHAUSTED` (Free Tier quota limit `0`).
   - Selected **`gemini-4-hydrogen`** (Gemini 4 reasoning model with thinking tokens, verified working on the API key, distinct from the chatbot's `gemini-3.1-flash-lite`), and added a guard in `get_judge_model()` rejecting `lite`/`flash` models.

2. **Single-Batch Structured Evaluation (`part-b/llm_judge.py`):**
   - Refactored from 30 individual calls (which hit HTTP 503 retries and slow per-call latency) to **1 single batch request** using `BatchJudgeResponse` Pydantic schema (`response_mime_type="application/json"`).
   - Validated that all 15 question IDs (`1..15`) were returned without duplicates (`validate_batch_response`).
   - Preserved `part-b/baseline.py`, `part-b/optimized.py`, `part-b/results/baseline_results.json`, and `part-b/results/optimized_results.json` untouched.

3. **Results & Separate Judge Cost (`part-b/results/llm_judge_results.json`, `part-b/quality_comparison.md`):**
   - **Baseline:** `116/120` (avg `7.733/8`), `13 Good`, `2 Partial`, `0 Incorrect`, `0` critical safety flags.
   - **Optimized:** `115/120` (avg `7.667/8`), `11 Good`, `4 Partial`, `0 Incorrect`, `0` critical safety flags.
   - **Judge API Usage & Cost (Separate):** `1` API call, `179.31s` latency, `4,818` input tokens, `3,586` output tokens + `2,512` thinking tokens (`10,916` total), costing **`$0.052962`** (**~₹4.90** at ₹92.50/USD).
