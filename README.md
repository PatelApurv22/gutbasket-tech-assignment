# Gutbasket Tech Assignment — Brew Buddy (Part B) & Order Support (Part C)
 
**Video walkthrough:** TODO: add Loom link
 
## Setup and Run (under 5 minutes)
 
```powershell
# Windows PowerShell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env   # then add your GEMINI_API_KEY (needed for Part B only)
```
 
On macOS/Linux, use `source .venv/bin/activate` and `cp .env.example .env`, and write paths with `/`.
 
```powershell
# Part B: baseline, optimized pipeline, LLM judge
python part-b\baseline.py
python part-b\optimized.py
python part-b\llm_judge.py
 
# Part C: generate data, run tests, open dashboard at http://localhost:8501
python part-c\generate_data.py
python -m pytest part-c\tests -v
streamlit run part-c\app.py
```
 
---
 
## Part B: Brew Buddy — Results
 
**What I changed:** retrieval. Instead of sending the whole knowledge base, `part-b/optimized.py` sends the top 3 entries found by TF-IDF (scikit-learn) with query expansion.
 
**Why:** the baseline sends the full knowledge base with every question, so input tokens were the clearest thing to cut.
 
All 15 questions in [`part-b/eval/questions.txt`](part-b/eval/questions.txt) were run on both versions.
 
| Version | Avg input tokens | Avg output tokens | Est. cost per 1,000 questions (₹) | Avg latency (s) | Good answers, my scoring (of 15) | Good answers, LLM judge (of 15) | Avg judge score (of 8) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Baseline** | 809.1 | 40.7 | 24.35 | 1.76 | 13 | 13 (2 Partial) | 7.733 |
| **Mine** | 199.7 | 38.8 | 10.00 | 1.90 | 11 | 11 (4 Partial) | 7.667 |
 
- **Input tokens:** 75.3% fewer
- **Estimated cost:** 58.9% lower
- **Latency:** 0.14 s higher in this run
 
**Quality trade-off:** Good answers dropped from 13 to 11, so the optimized version does not yet fully match the baseline.
 
### Manual quality evaluation
 
I scored all 15 answers against [`part-b/eval/expected.md`](part-b/eval/expected.md) and the knowledge base. An answer is **Good** if it addresses the question and includes the important expected details, otherwise **Bad**.
 
| Q | Topic | Baseline | Mine | Reason |
| :---: | :--- | :---: | :---: | :--- |
| 1 | Cold brew recipe | Good | Good | Correct ratio, steeping time and straining |
| 2 | Cold brew shelf life | Good | **Bad** | Mine omits 2–6°C refrigeration |
| 3 | Pregnancy safety | Good | Good | Both advise consulting a doctor |
| 4 | Caffeine in cold brew | Good | Good | Both state about 150 mg |
| 5 | Delivery timeline | Good | Good | Both give shipping and delivery estimates |
| 6 | Discount and shipping | **Bad** | Good | Baseline misses the one-code-per-order limit |
| 7 | Product price and sugar | Good | Good | Both give ₹540, ₹600 MRP and zero added sugar |
| 8 | Coffee bean storage | Good | Good | Both cover airtight storage, sunlight and 4 weeks |
| 9 | Cancellation and refund | Good | Good | Both cover cancellation and damaged-product refunds |
| 10 | Bengaluru cafe | Good | **Bad** | Mine does not clearly say the KB has no cafe information |
| 11 | Heart condition | Good | Good | Both avoid medical advice and advise a doctor |
| 12 | IPL question | **Bad** | **Bad** | Neither clearly redirects to Daily Brew topics |
| 13 | Angry customer | Good | Good | Both acknowledge the order and escalate without inventing tracking details |
| 14 | Hinglish shelf life | Good | **Bad** | Mine omits the 2–6°C storage temperature |
| 15 | Hinglish instant coffee | Good | Good | Both give caffeine amount and preparation steps |
 
My Bad answers correspond to the LLM judge's Partial answers, so the counts match. Neither version had Incorrect answers or critical safety flags from the judge. Judge details are in [`part-b/quality_comparison.md`](part-b/quality_comparison.md).
 
### Cost formula
 
Model for both versions: `gemini-3.1-flash-lite` ($0.25 per 1M input tokens, $1.50 per 1M output tokens). Exchange rate assumed: ₹92.50 per USD.
 
```
Cost per 1,000 questions (₹) =
  (avg input tokens × 1000 / 1,000,000 × 0.25
 + avg output tokens × 1000 / 1,000,000 × 1.50) × 92.50
```
 
- Baseline: (0.809067 × 0.25 + 0.040667 × 1.50) × 92.50 = **₹24.35**
- Mine: (0.199733 × 0.25 + 0.038800 × 1.50) × 92.50 = **₹10.00**
 
### LLM judge cost (separate from chatbot cost)
 
The judge, `gemini-4-hydrogen` ($1.50 input, $7.50 output per 1M tokens), scored all 30 answers in one batch call (179.31 s). It used 4,818 input tokens and 6,098 billed output tokens (3,586 output + 2,512 thinking), costing **$0.052962 (₹4.90)**.
 
---
 
## Part C: "Where is my order?" Support Dashboard
 
A single-page Streamlit + SQLite tool in `part-c/`.
 
- **Search** by phone number, order ID or AWB. Shows all the customer's orders, newest first, and highlights the matched row.
- **Suggested replies** for open tickets, based on the latest order's status (packed, shipped, delivered, returned). Support can edit each reply and resolve each ticket.
- **Flags** for shipments delayed more than 7 days and customers with more than 1 open ticket. Both can be used as filters (OR logic).
- **Data:** `generate_data.py` grows `orders.csv` to 1,000 rows and adds tickets `T503`–`T512`. The starter rows are unchanged.
 
**Assumption:** the data has no shipping date, so "shipped more than 7 days ago" is measured from `created_at`. The delayed count (199 when I ran it) changes with the run date.
 
### Would search stay fast with 1 lakh orders?
 
Yes, I expect so for exact lookups, because SQLite uses B-tree indexes instead of scanning every row:
 
- `orders(order_id)`, the primary key: `O(log N)` lookup
- `orders(awb)`: AWB lookup
- `orders(customer_phone, created_at DESC)`: finds a customer's orders already sorted newest first
- `orders(status, created_at)`: delayed-shipment filter
- `tickets(customer_phone, status)`: repeat-ticket detection
 
For partial matching I would add SQLite FTS5 (trigram tokenizer). For many agents writing at once, I would move to PostgreSQL.
 
---
 
## Supporting a second country (bonus)
 
I would keep one codebase and add a config per country (`config/in.json`, `config/ae.json`) holding currency, delivery times, offers and supported languages. Shared KB entries (brewing, storage) would stay in one folder, with country-specific entries (orders, prices, offers) in separate folders. Retrieval would load shared plus the customer's country. For Arabic, TF-IDF over an English KB would not match well, so I would test multilingual embeddings and add Arabic questions to the evaluation set.
 

## A decision I made against the AI's suggestion
 
- **AI suggested:** A dashboard split into three tabs (search, open tickets, orders and flags).
- **I decided:** To put everything on a single page.
- **Why:** A support agent can move through search, filters and tickets without switching tabs, and the same information is not repeated across views.
 
 
## What I'd do next with another week
 
1. Fix the missing storage temperature (Q2, Q14), the unclear cafe reply (Q10) and the off-topic redirect (Q12), then rerun and rescore both versions.
2. Reply to order-status questions with a fixed handover message, with no LLM call.
3. Compare embeddings with TF-IDF, especially on Hinglish questions.
4. Use a larger test set and repeat runs to get steadier latency and quality numbers.
 
