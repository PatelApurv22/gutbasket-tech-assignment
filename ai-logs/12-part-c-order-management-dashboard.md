# 12 — Part C: Order Management & Support Dashboard

- **Date:** `2026-12-12`
- **Conversation ID:** `a7a2d60d-0ad2-4e93-a22e-f8b4278b3e73`
- **Raw Transcript:** [antigravity/session-a7a2d60d-transcript.jsonl](file:///c:/Users/DELL/Desktop/College/Gutbasket/gutbasket-tech-assignment/ai-logs/antigravity/session-a7a2d60d-transcript.jsonl)

## Session Prompts & Responses Summary

1. **Initial Part C Implementation:**
   - *Prompt:* Implement Part C following `docs/Software_Engineer_Take_home_assign_.pdf` — preserve starter rows (`DB10231`–`DB10234`, `T501`–`T502`), expand `orders.csv` to ~1,000 rows, build Streamlit + SQLite dashboard with search, status-based editable suggested replies, >7-day delay flags, >1 open ticket flags, tests, 100k-order scaling notes in `README.md`, and export AI session logs.
   - *Response:* Created `part-c/orders.csv`, `part-c/tickets.csv`, `part-c/generate_data.py` (`1,000` orders, `12` tickets), `part-c/database.py` (SQLite + B-tree/composite indexes), `part-c/app.py`, `part-c/tests/test_part_c.py` (`7 passed`), updated `README.md`, and exported the transcript.
2. **Matched Shipment / Order Highlighting:**
   - *Prompt:* Highlight the exact order matching the searched AWB or Order ID while still showing all customer orders newest-first.
   - *Response:* Added `resolve_customer_match()` and `search_customer_orders_with_match()` in `part-c/database.py`, added matched-row highlighting (`#cfe2ff` / `#d1e7dd`) and banner in `part-c/app.py`, and added unit tests.
3. **Remove `Match` Column:**
   - *Prompt:* Remove the `Match` column and just highlight the row.
   - *Response:* Removed the `Match` column from `_format_orders_df()` and updated `_style_order_row()` to match directly on `Order ID == matched_order_id`.
4. **Show Open Tickets in Search Results:**
   - *Prompt:* Display the customer's open support tickets and editable suggested replies below the order table when searching, reusing existing logic without duplicating code or changing the Open Tickets tab.
   - *Response:* Added `customer_phone` filter to `get_open_tickets_with_context()` and extracted `_render_ticket_card()` in `part-c/app.py`.
5. **Group Open Tickets by Customer & Add OR-Logic Filters:**
   - *Prompt:* Group open tickets by `customer_phone` in Open Tickets, keep individual ticket resolution, and add Delayed Shipments (`>7d`) and Multiple Open Tickets (`>1`) filters with OR logic.
   - *Response:* Added `group_open_tickets_by_customer()` and `filter_orders()` in `part-c/database.py`, updated `part-c/app.py`, and expanded `part-c/tests/test_part_c.py` to `9 passed`.
6. **Single-Page Dashboard Redesign:**
   - *Prompt:* Remove the three tabs and put Dashboard Summary, Search, Filters (OR logic), and Grouped Open Support Tickets on one page without unnecessary duplication.
   - *Response:* Rewrote `part-c/app.py` into a single-page layout (`0` tabs), replaced deprecated `use_container_width=True` with `width="stretch"`, and verified with `pytest` (`9 passed in 0.87s`) and Streamlit `AppTest`.

## Important Implementation Decisions

1. **Deterministic Data Generation (`part-c/generate_data.py`):**
   - Preserved `DB10231`–`DB10234` and `T501`–`T502` verbatim as `STARTER_ORDERS` and `STARTER_TICKETS` at the top of `orders.csv` and `tickets.csv`.
   - Used `random.Random(42)` with a 350-customer pool so customers have realistic multi-order histories (`1,000` total rows), and `packed` orders leave `courier` and `awb` empty like `DB10233`.
2. **SQLite Schema & Composite Indexing (`part-c/database.py`):**
   - Stored SQLite database at `part-c/data/support.db`.
   - Created B-tree indexes: `order_id` (`PRIMARY KEY`), `idx_orders_awb` on `orders(awb)`, composite `idx_orders_phone_created` on `orders(customer_phone, created_at DESC)`, `idx_orders_status_created` on `orders(status, created_at)`, and `idx_tickets_phone_status` on `tickets(customer_phone, status)`.
   - Parameterized `reference_date` in delay and reply functions for deterministic unit testing.
3. **Single-Page UI & Shared Helpers (`part-c/app.py`):**
   - Consolidated ticket rendering into `_render_ticket_card()` and avoided rendering duplicate open-ticket sections on the single page.
   - Used `group_open_tickets_by_customer()` and `filter_orders()` so SQLite handles filtering and grouping cleanly.

## Errors Encountered & Fixes

1. **PowerShell `Get-ChildItem -Recurse -Exclude .venv`:**
   - *Error:* `-Exclude` did not prevent `Get-ChildItem` from recursing into `.venv\Lib\site-packages`.
   - *Fix:* Cancelled the background task and used targeted `Get-ChildItem -Path part-c -Recurse`.
2. **PowerShell `Invoke-WebRequest` in Non-Interactive Sandbox:**
   - *Error:* `Invoke-WebRequest` failed with `Win32 internal error "Access is denied" 0x5` (`ReadConsoleOutput`).
   - *Fix:* Probed `http://127.0.0.1:8501/_stcore/health` via Python `urllib.request.urlopen` (`Health: 200 ok`).
3. **Streamlit `AppTest` Default 3s Timeout & `ConnectionRefusedError` on Port 8502:**
   - *Error:* `AppTest.from_file('part-c/app.py').run()` timed out at the 3s default during cold pandas/sqlite import; a background server probe on port 8502 hit `WinError 10061` before binding completed.
   - *Fix:* Passed `timeout=15` to `AppTest.run(timeout=15)` to verify full UI interactions, filters, and ticket resolution cleanly.
4. **Streamlit `use_container_width` Deprecation Warning:**
   - *Error:* Streamlit 1.68.0 emitted deprecation warnings for `use_container_width=True`.
   - *Fix:* Replaced `use_container_width=True` with `width="stretch"` across `st.dataframe` and `st.button` calls.
