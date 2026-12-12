# 01. Project Planning, Technology Selection & Requirements Extraction

- **Date:** 2026-12-11
- **Session ID:** `d07af063-9c1b-4be1-9bc0-4b815e538f7c`
- **Transcript Steps:** 0–18

---

## User Prompt (2026-12-11T15:00:51Z)

Read the complete assignment PDF at docs/assignment.pdf.

Treat this PDF as the authoritative source of requirements.

I have selected:

Mandatory Part B: Brew Buddy AI assistant.

Part C: Order lookup tool.

Our technology decisions:

Python

Streamlit

SQLite

Scikit-learn TF-IDF

LLM provider to be decided later.

Your tasks:

Extract all requirements for Part B and Part C.

Identify every mandatory deliverable and evaluation criterion.

Identify the supplied starter code and sample datasets that must be preserved.

Create a requirements checklist in docs/REQUIREMENTS.md.

Compare the checklist against the existing repository.

Report missing items and potential risks.

Do not implement anything yet.
Do not modify the original PDF or starter files.
Do not invent requirements that are not in the PDF.@[c:\Users\DELL\Desktop\College\Gutbasket\gutbasket-tech-assignment\docs\Software_Engineer_Take_home_assign_.pdf]

### Tool Interactions (2026-12-11T15:00:51Z)

- `update_focus`
- `run_command`

### Tool Interactions (2026-12-11T15:01:10Z)

- `run_command`

## Assistant Response (2026-12-11T15:01:24Z)

I have launched a file listing of the repository (excluding `.venv` and `.git`) and am waiting for it to finish.

### Tool Interactions (2026-12-11T15:01:29Z)

- `run_command`
- `read_file`
- `read_file`

### Tool Interactions (2026-12-11T15:01:38Z)

- `run_command`

### Tool Interactions (2026-12-11T15:01:55Z)

- `update_focus`
- `write_file`

## Assistant Response (2026-12-11T15:02:29Z)

I have read [Software_Engineer_Take_home_assign_.pdf](file:///c:/Users/DELL/Desktop/College/Gutbasket/gutbasket-tech-assignment/docs/Software_Engineer_Take_home_assign_.pdf), compared it against the current repository, and created the requirements checklist in [REQUIREMENTS.md](file:///c:/Users/DELL/Desktop/College/Gutbasket/gutbasket-tech-assignment/docs/REQUIREMENTS.md). No starter files or the PDF were modified, and nothing has been implemented yet.

---

### 1. Mandatory Deliverables & Evaluation Criteria

**Deliverables:**
- Public or shared **GitHub repository**
- **`CLAUDE.md` or `AGENTS.md`** at the repo root (already present: [AGENTS.md](file:///c:/Users/DELL/Desktop/College/Gutbasket/gutbasket-tech-assignment/AGENTS.md))
- **`/ai-logs` folder** with exported AI session transcripts/logs
- **`AI_NOTES.md`** with 3 places where the AI got something wrong/sub-optimal and how you caught/fixed it, plus 1 decision made against the AI's suggestion and why
- **`README.md`** covering: how to run in under 5 minutes, Part B results table + cost formula, Part C 1 lakh orders scaling answer, and what you'd do next with another week
- **`.env.example`** (no API keys committed; total API spend well under ₹200)
- **5-minute max Loom/screen recording**: demo of what you built, Part B results table, and walkthrough of 1 AI mistake you caught

**Evaluation Criteria:**
1. Does it run, and does it do what it says?
2. Are your numbers honest and clearly measured?
3. Do you understand your own code and the choices behind it?
4. How well did you use and check your AI tools?
5. Did you build on the starter code and given data, and add your own good ideas?

---

### 2. Extracted Requirements: Part B & Part C

#### Part B (Mandatory): "Brew Buddy" AI Assistant
- **Knowledge Base (`/kb`)**: Include the 5 supplied entries (`kb-001` to `kb-005`) plus **10–15 additional realistic entries** covering `brewing`, `storage`, `caffeine`, `products`, `offers`, and `orders`.
- **Baseline (`baseline.py`)**: Use and preserve the supplied st
<truncated 2848 bytes>
nnel,message,status`.

---

### 4. Repository Gap Analysis & Potential Risks

- **What exists:** [AGENTS.md](file:///c:/Users/DELL/Desktop/College/Gutbasket/gutbasket-tech-assignment/AGENTS.md), [.gitignore](file:///c:/Users/DELL/Desktop/College/Gutbasket/gutbasket-tech-assignment/.gitignore), [requirements.txt](file:///c:/Users/DELL/Desktop/College/Gutbasket/gutbasket-tech-assignment/requirements.txt) (`streamlit`, `pandas`, `python-dotenv`, `scikit-learn`, `pytest`), the PDF, and the scaffolded folder layout.
- **What is missing / 0-byte placeholders:**
  - Root: `.env.example`, `README.md`, `AI_NOTES.md`, and `ai-logs/` contents.
  - Part B: `part-b/kb/` entries, `part-b/baseline.py`, `part-b/optimized.py`, `part-b/eval/questions.txt`, `part-b/eval/expected.md`, and `part-b/results/` outputs.
  - Part C: `part-c/orders.csv`, `part-c/tickets.csv`, `part-c/generate_data.py`, `part-c/database.py`, `part-c/app.py`, and `part-c/tests/` test suite.
- **Key Risks:**
  1. **LLM provider undecided**: Part B baseline and optimization benchmarks cannot run until an LLM provider/SDK is selected and configured in `requirements.txt` and `.env.example`.
  2. **Relative paths in starter `baseline.py`**: `load_kb()` and `eval/questions.txt` assume execution from `part-b/`; running from repo root without path handling will fail.
  3. **`part-c/` vs `part-c/data/`**: Both empty `part-c/orders.csv`/`tickets.csv` and an empty `part-c/data/` folder exist—one canonical location should be chosen before coding.
  4. **Multi-ticket flag coverage**: The 2 supplied starter tickets have only 1 open ticket per customer, so generated/augmented ticket data must include customers with >1 open ticket to test that flag.
  5. **Date handling for >7-day shipped flag**: Starter `orders.csv` timestamps are in November 2026; data generation and flag logic must handle relative/current dates cleanly.

When you are ready to proceed, let me know which LLM provider you'd like to use (or if you'd like to start with Part C or Part B KB/eval setup first).
