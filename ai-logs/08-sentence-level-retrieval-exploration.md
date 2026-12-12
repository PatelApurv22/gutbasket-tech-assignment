# 08. TOP_K Ablation & Sentence-Level KB Retrieval Exploration

- **Date:** 2026-12-12
- **Session ID:** `d07af063-9c1b-4be1-9bc0-4b815e538f7c`
- **Transcript Steps:** 200–220

---

## User Prompt (2026-12-11T19:16:14Z)

Now test TOP_K = 1, 2 and 3 using the improved query expansion. For all 15 questions, compare retrieved KB entries, relevance and estimated context tokens. Identify the smallest TOP_K that preserves all necessary information. Do not run Gemini API calls or modify existing result files. Keep TOP_K=3 as the current control

## Assistant Response (2026-12-11T19:16:40Z)

I have launched the `TOP_K = 1, 2, 3` retrieval and token-estimate comparison across all 15 questions and am waiting for it to finish.

## Assistant Response (2026-12-11T19:16:45Z)

I tested `TOP_K = 1, 2, 3` using the query-expanded `TfidfKBRetriever` in [optimized.py](file:///c:/Users/DELL/Desktop/College/Gutbasket/gutbasket-tech-assignment/part-b/optimized.py) across all 15 questions. No Gemini API calls were made, no existing result files were modified, and `TOP_K = 3` remains unchanged in [optimized.py](file:///c:/Users/DELL/Desktop/College/Gutbasket/gutbasket-tech-assignment/part-b/optimized.py).

---

### Summary Comparison (`TOP_K = 1` vs `2` vs `3`)

| `TOP_K` | Avg KB Chars | Avg Est. Context Tokens (`ceil(chars / 4)`) | Complete Info Preserved | Missing Required KB Entries |
| :---: | :---: | :---: | :---: | :--- |
| **1** | 183.2 | 124.0 | 11 / 15 | **Q5** (`kb-004`), **Q6** (`kb-006`), **Q9** (`kb-009`), **Q15** (`kb-013`) |
| **2** | 338.6 | 162.7 | 13 / 15 | **Q9** (`kb-009`), **Q15** (`kb-013`) |
| **3** | 461.7 | 193.5 | **15 / 15** | None |

---

### Per-Question Breakdown

| # | `TOP_K = 1` (Est. Tok) | `TOP_K = 2` (Est. Tok) | `TOP_K = 3` (Est. Tok) | Relevance Notes |
| :-: | :--- | :--- | :--- | :--- |
| 1 | `kb-002` (120) | `kb-002, kb-005` (158) | `kb-002, kb-005, kb-001` (211) | `kb-002` covers home cold brew at `k=1`. |
| 2 | `kb-001` (136) | `kb-001, kb-002` (176) | `kb-001, kb-002, kb-005` (214) | `kb-001` covers 7-day fridge life at `k=1`. |
| 3 | `kb-003` (133) | `kb-003, kb-015` (191) | `kb-003, kb-015, kb-005` (228) | `kb-003` covers pregnancy safety at `k=1`; `k>=2` adds `kb-015`. |
| 4 | `kb-005` (120) | `kb-005, kb-008` (163) | `kb-005, kb-008, kb-012` (195) | `kb-005` covers 150 mg caffeine at `k=1`. |
| 5 | `kb-014` (139) | `kb-014, kb-004` (189) | `kb-014, kb-004, kb-009` (231) | **`k=1` misses `kb-004`** (1–2 day ship / 3–7 day delivery). |
| 6 | `kb-007` (118) | `kb-007, kb-006` (152) | `kb-007, kb-006` (152) | **`k=1` misses `kb-006`** (`BREW15` discount code). |
| 7 | `kb-008` (132) | `kb-008, kb-005` (169) | `kb-008, kb-005, kb-001` (222) | `kb-008` covers ₹540 / ₹600 / zero sugar at `k=1`. |
| 8 | `kb-001` (133) | `kb-001, kb-012` (165) | `kb-001, kb-012, kb-008` (208) | `kb-001` covers bean storage at `k=1`. |
| 9 | `kb-010` (133) | `kb-010, kb-014` (192) | `kb-010, kb-014, kb-009` (234) | **`k=1` & `k=2` miss `kb-009`** (order cancellation before packing). |
| 10 | `kb-011` (144) | `kb-011` (144) | `kb-011` (144) | Only `kb-011` exceeds threshold across all `k`. |
| 11 | `kb-015` (151) | `kb-015, kb-003` (204) | `kb-015, kb-003, kb-008` (247) | `kb-015` covers heart/medication safety at `k=1`; `k>=2` adds `kb-003`. |
| 12 | `[]` (0) | `[]` (0) | `[]` (0) | Off-topic IPL query; safely skipped at `0` tokens. |
| 13 | `kb-014` (150) | `kb-014, kb-004` (200) | `kb-014, kb-004, kb-009` (242) | `kb-014` handles escalation at `k=1`; `k>=2` adds `kb-004`. |
| 14 | `kb-001` (133) | `kb-001, kb-004` (183) | `kb-001, kb-004` (183) | `kb-001` covers Hinglish shelf-life at `k=1`. |
| 15 | `kb-012` (118) | `kb-012, kb-005` (155) | `kb-012, kb-005, kb-013` (191) | **`k=1` & `k=2` miss `kb-013`** (instant coffee prep instructions). |

### Conclusion
**`TOP_K = 3` is the smallest `TOP_K` that preserves all necessary information** across all 15 questions. Lowering to `TOP_K = 2` saves ~31 estimated tokens/query (`193.5` → `162.7`) but drops essential information for **Q9** (`kb-009` cancellation policy) and **Q15** (`kb-013` instant coffee preparation). Keeping `TOP_K = 3` is recommended.

## User Prompt (2026-12-11T19:18:53Z)

Explore sentence-level KB retrieval to reduce context tokens. For each retrieved KB entry, test selecting only relevant sentences while preserving all required facts. Compare it against the current full-entry TOP_K=3 approach across all 15 questions. Pay special attention to medical safety, cancellation/refund policies and instant coffee preparation. Do not run Gemini API calls or overwrite existing results. Keep the current implementation as a fallback and update ai-logs.

## Sentence-Level Retrieval Findings

- **Baseline (`full-entry TOP_K = 3`):** `193.5` avg est. context tokens, **15/15** complete policy facts preserved.
- **`max_sents = 1`:** `145.1` avg est. tokens (`-25.0%`), but **drops critical facts**:
  - Medical safety (Q3, Q11): drops `"consult their doctor"` and `"food, not medicine"`, keeping only `"Never give medical advice."`
  - Cancellation/refund (Q9): drops `"within 48 hours of delivery"`, `"photo required"`, and `"before they enter the packing stage"`.
  - Also drops 7-day shelf life (Q2), shipping/delivery days (Q5), and ₹540/₹600 pricing (Q7).
  - Instant coffee prep (Q15): preserved (`kb-012` and `kb-013` are 1-sentence entries).
- **`max_sents = 2`:** `171.9` avg est. tokens (`-11.1%`), still drops `"consult their doctor"` in Q3, `"48 hours"` in Q9, `"finish within 7 days"` in Q2, `"1–2 business days"` in Q5, and `₹540/₹600` in Q7.
- **Decision:** Keep the **full-entry `TOP_K = 3`** implementation in `part-b/optimized.py`; sentence-level truncation is unsafe for multi-sentence policy entries.
