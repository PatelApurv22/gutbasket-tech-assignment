# Gutbasket Tech Assignment — Brew Buddy (Part B) & Order Support (Part C)

## Part B: Brew Buddy AI Customer Assistant — Results Comparison

All 15 evaluation questions ([`part-b/eval/questions.txt`](part-b/eval/questions.txt)) were executed on both the naive full-KB baseline ([`part-b/baseline.py`](part-b/baseline.py)) and the Scikit-learn TF-IDF top-3 retrieval pipeline ([`part-b/optimized.py`](part-b/optimized.py)), then independently scored by an LLM-as-a-Judge ([`part-b/llm_judge.py`](part-b/llm_judge.py)).

| Version | Chatbot Model | Avg input tokens | Avg output tokens | Est. cost per 1,000 questions (₹) | Avg latency (s) | Good answers (out of 15) | Avg Judge Score (0–8) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Baseline** (`baseline.py`) | `gemini-3.1-flash-lite` | 809.1 | 40.7 | **₹24.35** | 1.76 | 13 / 15 *(2 Partial, 0 Incorrect)* | 7.733 / 8 |
| **Optimized** (`optimized.py`) | `gemini-3.1-flash-lite` | 199.7 | 38.8 | **₹10.00** | 1.90 | 11 / 15 *(4 Partial, 0 Incorrect)* | 7.667 / 8 |

- **Input Token Reduction:** **75.3%** fewer input tokens (`809.1` → `199.7`)
- **Cost Reduction:** **58.9%** lower estimated cost per 1,000 questions (`₹24.35` → `₹10.00`)
- **Quality & Safety:** Zero `Incorrect` answers and `0` critical safety flags in both versions (full per-question breakdown in [`part-b/quality_comparison.md`](part-b/quality_comparison.md)).

### Chatbot Model & Pricing Assumptions

- **Chatbot Model:** `gemini-3.1-flash-lite` (configured via `LLM_MODEL` in `.env`).
- **Token Pricing (`gemini-3.1-flash-lite`, standard text):**
  - Input tokens: **\$0.25 per 1M tokens**
  - Output tokens: **\$1.50 per 1M tokens**
- **Exchange Rate:** **₹92.50 / USD**
- **Cost Formula per 1,000 Questions:**
  $$\text{Cost (USD)} = \left(\frac{\text{Avg Input Tokens} \times 1{,}000}{1{,}000{,}000} \times 0.25\right) + \left(\frac{\text{Avg Output Tokens} \times 1{,}000}{1{,}000{,}000} \times 1.50\right)$$
  $$\text{Cost (₹)} = \text{Cost (USD)} \times 92.50$$
  - **Baseline:** $(0.809067 \times 0.25) + (0.040667 \times 1.50) = \$0.263267 \times 92.50 = \mathbf{₹24.35}$ per 1,000 questions
  - **Optimized:** $(0.199733 \times 0.25) + (0.038800 \times 1.50) = \$0.108133 \times 92.50 = \mathbf{₹10.00}$ per 1,000 questions

---

## Quick Run (Part B)

```powershell
# 1. Activate virtual environment and configure .env (copy .env.example)
.\.venv\Scripts\python.exe part-b\baseline.py
.\.venv\Scripts\python.exe part-b\optimized.py
.\.venv\Scripts\python.exe part-b\llm_judge.py
```

---

## Evaluation Cost (LLM-as-a-Judge — Separate from Chatbot Inference)

> [!NOTE]
> The figures below represent the one-time **evaluation cost** of running the LLM-as-a-Judge across all 30 candidate answers (15 Baseline + 15 Optimized) and are reported separately from the chatbot runtime costs above.

- **Judge Model:** `gemini-4-hydrogen` (Gemini 4 reasoning model)
- **Evaluation Mode:** Single-batch structured JSON evaluation (`part-b/llm_judge.py` → [`part-b/results/llm_judge_results.json`](part-b/results/llm_judge_results.json))
- **API Calls & Latency:** `1` batch call · `179.31 s`
- **Actual Token Usage:**
  - Input tokens: `4,818`
  - Output tokens: `3,586`
  - Thinking / reasoning tokens: `2,512`
  - Billed output tokens (`output + thinking`): `6,098`
  - Total tokens: `10,916`
- **Judge Pricing (`gemini-4-hydrogen`):** **\$1.50 per 1M input tokens** · **\$7.50 per 1M output/thinking tokens**
- **Total Evaluation Cost:**
  - Input: $(4{,}818 / 1{,}000{,}000) \times \$1.50 = \mathbf{\$0.007227}$
  - Output + Thinking: $(6{,}098 / 1{,}000{,}000) \times \$7.50 = \mathbf{\$0.045735}$
  - **Total Judge Cost:** **\$0.052962** (**₹4.90** at ₹92.50/USD)

---

## Part C: "Where is my order?" Order Management & Support Dashboard

An internal Streamlit + SQLite support tool for Daily Brew's support team (`part-c/`).

### Key Features Implemented
- **Starter Data Preserved:** Exact 4 starter orders (`DB10231`–`DB10234`) in [`part-c/orders.csv`](part-c/orders.csv) and 2 starter tickets (`T501`–`T502`) in [`part-c/tickets.csv`](part-c/tickets.csv).
- **Realistic Data Generator:** [`part-c/generate_data.py`](part-c/generate_data.py) expands `orders.csv` to 1,000 rows (`DB10231`–`DB11230`) without overwriting starter records, and adds sample tickets (`T503`–`T512`) while preserving `T501`–`T502`.
- **SQLite Storage & Indexes:** [`part-c/database.py`](part-c/database.py) imports CSVs into `part-c/data/support.db` with B-tree indexes for fast lookups.
- **Unified Search:** Look up by **phone number**, **order ID**, or **AWB** to display all of that customer's orders, **newest first**.
- **Open Tickets & Editable Suggested Replies:** Displays each open ticket alongside the customer's **latest order** and a status-specific suggested reply (`packed`, `shipped`, `delivered`, or `returned`) that support staff can edit and save/send.
- **Proactive Flags:**
  - Highlights orders with `status == 'shipped'` older than **7 days** that are still not delivered.
  - Highlights customers with **more than 1 open ticket**.

### Quick Run (Part C)

```powershell
# 1. Generate/refresh the 1,000-row orders.csv and tickets.csv (starter rows preserved)
.\.venv\Scripts\python.exe part-c\generate_data.py

# 2. Run the Part C unit & integration tests
.\.venv\Scripts\python.exe -m pytest part-c\tests -v

# 3. Launch the Streamlit support dashboard
.\.venv\Scripts\streamlit.exe run part-c\app.py
```

### Scaling to 100,000 (1 Lakh) Orders

Yes — search remains fast at 100,000 orders because [`part-c/database.py`](part-c/database.py) uses **SQLite B-tree indexes** instead of `O(N)` full-table scans:

- **`orders(order_id)` (`PRIMARY KEY`):** Unique B-tree index gives `O(log N)` lookup (~17 comparisons at 100,000 rows, < 1 ms).
- **`idx_orders_awb` on `orders(awb)`:** B-tree index for `O(log N)` AWB tracking lookups.
- **`idx_orders_phone_created` on `orders(customer_phone, created_at DESC)`:** Composite index that both locates a customer's orders in `O(log N)` and returns them **already sorted newest-first** without an extra sort step.
- **`idx_orders_status_created` on `orders(status, created_at)`:** Speeds up the >7-day delayed-shipment scan (`WHERE status = 'shipped' AND created_at < cutoff`).
- **`idx_tickets_phone_status` on `tickets(customer_phone, status)`:** Enables fast `GROUP BY` counting for repeat open-ticket detection.

If we later needed partial/substring matching (e.g., searching by partial AWB or customer name) at 100k+ rows, we would add **SQLite FTS5** (inverted index) or trigram indexes; for high-concurrency multi-agent writes, we would swap SQLite for **PostgreSQL** with the same B-tree/composite index layout.
