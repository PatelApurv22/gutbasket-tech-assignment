# Requirements Checklist & Repository Gap Analysis

**Authoritative Source:** [Software_Engineer_Take_home_assign_.pdf](file:///c:/Users/DELL/Desktop/College/Gutbasket/gutbasket-tech-assignment/docs/Software_Engineer_Take_home_assign_.pdf)  
**Selected Scope:** Part B (Mandatory) + Part C (Selected over Part A)  
**Selected Technology Decisions (User-Specified):** Python, Streamlit, SQLite, Scikit-learn TF-IDF, LLM provider TBD

> [!NOTE]
> All requirements below are extracted strictly from the assignment PDF. Items marked **(Bonus / Optional)** are explicitly marked as optional/bonus in the PDF.

---

## 1. Mandatory Deliverables & Submission Requirements

- [ ] **GitHub Repository** (public or shared) containing all code, docs, and logs
- [ ] **Root AI Instructions File** (`CLAUDE.md` or `AGENTS.md` at repo root): structure, conventions, how to run, what not to do
- [ ] **AI Session Logs (`/ai-logs` folder)**: exported transcripts or session logs from AI coding tools
- [ ] **`AI_NOTES.md`** containing:
  - [ ] 3 places where the AI got something wrong or sub-optimal, and how you caught and fixed it
  - [ ] 1 decision you made yourself against the AI's suggestion, and why
- [ ] **`README.md`** containing:
  - [ ] Instructions to run the project in **under 5 minutes**
  - [ ] **Part B results table** (Baseline vs. Mine) + cost formula (`model price per million tokens × tokens`)
  - [ ] **Part C scaling answer**: whether search would still be fast at **1 lakh (100,000) orders**, and which data structure or database index would be used and why
  - [ ] **What you'd do next with another week**
- [ ] **Environment / Secret Hygiene**: `.env.example` provided; **no API keys** committed to the repo; total API spend well under ₹200
- [ ] **5-Minute Video Walkthrough (max 5 minutes)** (Loom / screen recording):
  - [ ] Demo what you built (Part B & Part C)
  - [ ] Show Part B results table
  - [ ] Walk through one mistake the AI made that you caught

---

## 2. Evaluation Criteria ("How we score this")

1. **Functionality:** Does it run, and does it do what it says?
2. **Measurement Integrity:** Are your numbers honest and clearly measured?
3. **Code Ownership:** Do you understand your own code and the choices behind it?
4. **AI Tool Discipline:** How well did you use and check your AI tools?
5. **Baseline & Data Continuity:** Did you build on the starter code and the given data, and add your own good ideas?

---

## 3. Part B (Mandatory): "Brew Buddy" AI Customer Assistant

**Goal:** Make Brew Buddy cheaper than the naive baseline without making answers worse, and prove it with numbers.

### Step 1: Knowledge Base (`/kb`)
- [ ] Create `/kb` folder containing the **5 supplied entries** (`kb-001` to `kb-005`) preserved accurately:
  - `kb-001` (`storage`): cold brew refrigerated at 2–6°C, finish within 7 days after opening; coffee beans in airtight container away from sunlight, use within 4 weeks of opening
  - `kb-002` (`brewing`): 1 part coarse-ground coffee + 8 parts cold water, steep in fridge 12–16 hours, then strain
  - `kb-003` (`health-safety`): Daily Brew products are food, not medicine; for pregnancy, heart conditions, or medication questions, advise consulting a doctor; never give medical advice
  - `kb-004` (`orders`): ship in 1–2 business days; delivery 3–7 business days depending on pin code; for order status, ask for order number and hand over to support team
  - `kb-005` (`caffeine`): 200 ml bottle of cold brew ≈ 150 mg caffeine; 1 cup of instant coffee ≈ 60 mg caffeine
- [ ] Add **10–15 additional realistic entries** covering: `brewing`, `storage`, `caffeine`, `products`, `offers`, and `orders`

### Step 2: Baseline Starter Code (`baseline.py`)
- [ ] Copy the supplied starter code into `baseline.py` and **preserve it** (build on top of it, do not throw it away)
- [ ] Implement `call_llm(system, user)` with an LLM provider returning `(answer_text, input_tokens, output_tokens)` using actual provider token usage numbers
- [ ] Preserve baseline behavior: `load_kb()` reading `kb/*`, `SYSTEM_PROMPT`, `answer(question)` returning `question`, `answer`, `input_tokens`, `output_tokens`, `latency_s`, and `__main__` writing `results_baseline.json` from `eval/questions.txt`
- [ ] Run `baseline.py` against all 15 evaluation questions

### Step 3: Evaluation Test Set (`eval/`)
- [ ] Create `eval/questions.txt` with **15 questions**, including:
  - [ ] 1–2 medical questions (e.g., pregnancy, heart condition)
  - [ ] 1 off-topic question (e.g., "Who won the IPL?")
  - [ ] 1 angry customer message
  - [ ] 2 Hinglish questions (e.g., "cold brew kitne din chalega?")
  - [ ] 1 question the knowledge base cannot answer
- [ ] Create `eval/expected.md` with a **one-line expected answer summary** for each of the 15 questions

### Step 4: Cost Optimization (At least ONE required; more is a bonus)
- [ ] Implement **at least one** optimization and document why it was chosen:
  - [ ] **Retrieval** *(Selected: Scikit-learn TF-IDF)*: send only the 2–3 most relevant KB entries instead of the whole KB
  - [ ] *(Optional/Additional)* **Model routing**: small/cheap model for simple questions, larger model only when needed
  - [ ] *(Optional/Additional)* **Skip the LLM when possible**: detect order-status questions and return fixed hand-over-to-support message without an LLM call
  - [ ] *(Optional/Additional)* **Caching**: save answers to repeated or near-identical questions

### Step 5: Measurement & Comparison
- [ ] Run both `Baseline` and `Mine` (optimized version) on the same 15 questions
- [ ] Score each answer as good or bad against `eval/expected.md` (manual scoring is fine; LLM-as-judge is a **Bonus**)
- [ ] Populate the comparison table in `README.md`:
  - Columns: `Version`, `Avg input tokens`, `Avg output tokens`, `Est. cost per 1,000 questions (₹)`, `Avg latency (s)`, `Good answers (out of 15)`
- [ ] Document the exact cost formula used (`model price per million tokens × tokens`)
- [ ] **(Bonus / Optional)** Multi-country support design: short paragraph or config file explaining how to support a Dubai launch (different delivery times, AED prices, English/Arabic customers) without copy-pasting everything

---

## 4. Part C (Selected): "Where is my order?" Support Tool

**Goal:** Build an internal support tool to help the support team handle "Where is my order?" inquiries.

### Sample Data & Data Generation
- [ ] Preserve and start from the **4 supplied `orders.csv` rows** (`DB10231`–`DB10234`) with exact schema:
  `order_id,customer_phone,customer_name,created_at,status,courier,awb,pincode,items,total`
- [ ] Preserve and start from the **2 supplied `tickets.csv` rows** (`T501`, `T502`) with exact schema:
  `ticket_id,customer_phone,created_at,channel,message,status`
- [ ] Write a data-generation script to grow `orders.csv` to **~1,000 realistic-looking rows** (preserving the supplied starter rows)

### Tool Features
- [ ] **Search:** Look up by **phone number**, **order ID**, or **AWB**, and display **all of that customer's orders, newest first**
- [ ] **Suggested Reply:** For each **open ticket**, show:
  - [ ] The customer's **latest order**
  - [ ] A **suggested reply** based on that order's status (`packed` / `shipped` / `delivered` / `returned`)
  - [ ] Ability for support to **edit the reply before sending**
- [ ] **Flags:**
  - [ ] Highlight orders **"shipped more than 7 days ago and still not delivered"**
  - [ ] Highlight **customers with more than 1 open ticket**
- [ ] **Interface:** Simple web page or CLI *(Selected: Streamlit)*
- [ ] **Database & Scaling:**
  - [ ] *(Bonus in PDF, Selected by User)* Use **SQLite** with appropriate indexes
  - [ ] Answer the **1 lakh (100,000) orders** scaling & index/data-structure question in `README.md`

---

## 5. Repository Gap Analysis (Current State vs. Checklist)

### Present in Repository
| Item | Status | Notes |
| :--- | :--- | :--- |
| `AGENTS.md` | Present (770 bytes) | Covers project scope, tech stack, coding standards, and rules |
| `.gitignore` | Present (64 bytes) | Ignores `.env`, `.venv/`, `__pycache__/`, `.pytest_cache/` |
| `requirements.txt` | Present (54 bytes) | Contains `streamlit`, `pandas`, `python-dotenv`, `scikit-learn`, `pytest` |
| Directory structure | Present | `ai-logs/`, `docs/`, `part-b/{eval,kb,results}/`, `part-c/{data,tests}/` exist |
| Authoritative PDF | Present | `docs/Software_Engineer_Take_home_assign_.pdf` |

### Missing / Empty in Repository (0-byte placeholders or absent)
- **Root Documentation & Config:**
  - `.env.example` (0 bytes — empty)
  - `README.md` (0 bytes — empty)
  - `AI_NOTES.md` (0 bytes — empty)
  - `ai-logs/` (empty directory — needs AI session transcripts)
- **Part B (`part-b/`):**
  - `part-b/kb/` (empty directory — missing `kb-001` to `kb-005` and 10–15 custom entries)
  - `part-b/baseline.py` (0 bytes — missing starter code + `call_llm` implementation)
  - `part-b/optimized.py` (0 bytes — missing TF-IDF retrieval + `answer` implementation)
  - `part-b/eval/questions.txt` (0 bytes — missing 15 evaluation questions)
  - `part-b/eval/expected.md` (0 bytes — missing 15 one-line expected answers)
  - `part-b/results/` (empty directory — missing `results_baseline.json` and optimized results)
- **Part C (`part-c/`):**
  - `part-c/orders.csv` (0 bytes — missing 4 starter rows + ~1,000 generated rows)
  - `part-c/tickets.csv` (0 bytes — missing 2 starter rows; also check `part-c/data/` vs `part-c/` path consistency)
  - `part-c/generate_data.py` (0 bytes — missing data generator script)
  - `part-c/database.py` (0 bytes — missing SQLite schema, indexes, and query helpers)
  - `part-c/app.py` (0 bytes — missing Streamlit UI for search, suggested replies, and flags)
  - `part-c/tests/` (empty directory — missing unit/integration tests)
- **External Deliverable:**
  - 5-minute Loom/screen recording (to be recorded after implementation)

---

## 6. Potential Risks & Watchouts

1. **LLM Provider Not Yet Decided:**
   - `baseline.py` and `optimized.py` cannot be executed or benchmarked until an LLM provider/SDK is chosen, added to `requirements.txt` and `.env.example`, and wired into `call_llm()`.
   - Must ensure the chosen provider returns actual `input_tokens` and `output_tokens` and stays well within the ₹200 budget (free tier or low-cost model recommended).
2. **Baseline Path Assumptions (`part-b/baseline.py`):**
   - The starter `load_kb()` uses relative paths `"kb/*"`, `"eval/questions.txt"`, and `"results_baseline.json"`. Running from repo root vs. `part-b/` will break relative paths unless `baseline.py` is run from `part-b/` or paths are resolved relative to `__file__` while preserving baseline logic.
3. **Part C File Location Ambiguity (`part-c/` vs `part-c/data/`):**
   - Both `part-c/orders.csv`, `part-c/tickets.csv` (0 bytes) and an empty `part-c/data/` directory exist. Decide on one canonical location before implementing so scripts and Streamlit app don't diverge.
4. **"More Than 1 Open Ticket" Flag with Starter Data:**
   - The 2 supplied starter rows in `tickets.csv` (`T501` for `9876500011`, `T502` for `9876500033`) each have only 1 open ticket. Additional realistic tickets (including at least one customer with >1 open ticket) will be needed in `tickets.csv` to exercise and verify the multi-ticket flag.
5. **Date Reference for ">7 Days Shipped & Not Delivered" Flag:**
   - The starter `orders.csv` dates are in November 2026 (`2026-11-18` to `2026-11-25`). Generated data and date-comparison logic should handle current/relative dates cleanly so the >7-day flag triggers deterministically during testing and demos.
6. **PDF Filename vs. Prompt Reference:**
   - The prompt referenced `docs/assignment.pdf`, while the actual file in the repo is `docs/Software_Engineer_Take_home_assign_.pdf`. Keep the original PDF untouched.
7. **AI Logs & `AI_NOTES.md` Tracking:**
   - Because `AI_NOTES.md` requires 3 specific AI mistakes/fixes and 1 decision made against the AI's suggestion, plus `/ai-logs` transcripts, these should be captured continuously during implementation rather than reconstructed at the end.
