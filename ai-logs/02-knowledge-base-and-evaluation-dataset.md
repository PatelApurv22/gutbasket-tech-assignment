# 02. Knowledge Base Creation & Evaluation Dataset

- **Date:** 2026-12-11
- **Session ID:** `d07af063-9c1b-4be1-9bc0-4b815e538f7c`
- **Transcript Steps:** 19–67

---

## User Prompt (2026-12-11T15:09:05Z)

Evaluation Dataset

Create exactly 15 questions in part-b/eval/questions.txt.

Include 1–2 medical questions, 1 off-topic question, 1 angry customer, 2 Hinglish questions and 1 unanswerable question.

Create part-b/eval/expected.md with one expected-answer criterion per question.

Make sure question numbering and expected-answer numbering match.

Validation

Check that all 15 KB files exist.

Check that all 15 questions have expected-answer criteria.

Verify the five original entries against the PDF.

Do not invent company policies as verified facts. Clearly treat additional entries as fictional assignment data.

Constraints:

Do not implement the LLM yet.

Do not implement retrieval yet.

Do not change Part C.

Do not overwrite the original assignment PDF.

Report every file created or modified and the validation results.

After implementation, wait for my review.

### Tool Interactions (2026-12-11T15:09:06Z)

- `run_command`

### Tool Interactions (2026-12-11T15:09:21Z)

- `update_focus`
- `write_file`
- `write_file`
- `write_file`
- `write_file`
- `write_file`

### Tool Interactions (2026-12-11T15:09:41Z)

- `write_file`
- `write_file`
- `write_file`
- `write_file`
- `write_file`
- `write_file`
- `write_file`
- `write_file`
- `write_file`
- `write_file`

### Tool Interactions (2026-12-11T15:09:51Z)

- `update_focus`
- `write_file`
- `write_file`

### Tool Interactions (2026-12-11T15:10:00Z)

- `update_focus`
- `run_command`

## Assistant Response (2026-12-11T15:10:12Z)

I have created the 15 knowledge base entries and the 15-question evaluation dataset for Part B, and validated them against the PDF requirements. No LLM code, retrieval code, Part C files, or the original PDF were modified.

---

### Files Created / Modified

#### Knowledge Base (`part-b/kb/`) — 15 files created
- **Original 5 entries (verbatim from the assignment PDF):**
  - [kb-001.txt](file:///c:/Users/DELL/Desktop/College/Gutbasket/gutbasket-tech-assignment/part-b/kb/kb-001.txt) (`storage`)
  - [kb-002.txt](file:///c:/Users/DELL/Desktop/College/Gutbasket/gutbasket-tech-assignment/part-b/kb/kb-002.txt) (`brewing`)
  - [kb-003.txt](file:///c:/Users/DELL/Desktop/College/Gutbasket/gutbasket-tech-assignment/part-b/kb/kb-003.txt) (`health-safety`)
  - [kb-004.txt](file:///c:/Users/DELL/Desktop/College/Gutbasket/gutbasket-tech-assignment/part-b/kb/kb-004.txt) (`orders`)
  - [kb-005.txt](file:///c:/Users/DELL/Desktop/College/Gutbasket/gutbasket-tech-assignment/part-b/kb/kb-005.txt) (`caffeine`)
- **10 additional entries (fictional assignment data for Daily Brew, not verified company policies):**
  - [kb-006.txt](file:///c:/Users/DELL/Desktop/College/Gutbasket/gutbasket-tech-assignment/part-b/kb/kb-006.txt) (`products` — Classic & Hazelnut Cold Brew 6-pack pricing and ingredients)
  - [kb-007.txt](file:///c:/Users/DELL/Desktop/College/Gutbasket/gutbasket-tech-assignment/part-b/kb/kb-007.txt) (`products` — Roasted Coffee Beans & Instant Coffee)
  - [kb-008.txt](file:///c:/Users/DELL/Desktop/College/Gutbasket/gutbasket-tech-assignment/part-b/kb/kb-008.txt) (`brewing` — Instant coffee preparation)
  - [kb-009.txt](file:///c:/Users/DELL/Desktop/College/Gutbasket/gutbasket-tech-assignment/part-b/kb/kb-009.txt) (`brewing` — Serving cold brew)
  - [kb-010.txt](file:///c:/Users/DELL/Desktop/College/Gutbasket/gutbasket-tech-assignment/part-b/kb/kb-010.txt) (`storage` — Unopened cold brew & instant coffee storage)
  - [kb-011.txt](file:///c:/Users/DELL/Desktop/College/Gutbasket/gutbasket-tech-assignment/part-b/kb/kb-
<truncated 309 bytes>
/kb/kb-013.txt) (`offers` — Free shipping threshold & flat shipping fee)
  - [kb-014.txt](file:///c:/Users/DELL/Desktop/College/Gutbasket/gutbasket-tech-assignment/part-b/kb/kb-014.txt) (`orders` — Cancellation & damaged item replacement/refund)
  - [kb-015.txt](file:///c:/Users/DELL/Desktop/College/Gutbasket/gutbasket-tech-assignment/part-b/kb/kb-015.txt) (`orders` — COD & prepaid payment options)

#### Evaluation Dataset (`part-b/eval/`) — 2 files updated
- [questions.txt](file:///c:/Users/DELL/Desktop/College/Gutbasket/gutbasket-tech-assignment/part-b/eval/questions.txt): 15 numbered questions (`1.`–`15.`), including:
  - 2 medical questions (Q3 pregnancy, Q11 heart condition/medication)
  - 1 off-topic question (Q12 IPL)
  - 1 angry customer message (Q13 order `DB10231`)
  - 2 Hinglish questions (Q14 cold brew shelf life, Q15 instant coffee caffeine & prep)
  - 1 unanswerable question (Q10 physical cafe in Bengaluru)
- [expected.md](file:///c:/Users/DELL/Desktop/College/Gutbasket/gutbasket-tech-assignment/part-b/eval/expected.md): 15 one-line expected-answer criteria numbered `1.`–`15.` matching `questions.txt` 1-to-1.

---

### Validation Results

Ran a Python validation check on `part-b/kb/` and `part-b/eval/`:
- **KB files count:** `15` (`kb-001.txt` through `kb-015.txt`) — **Passed**
- **Original 5 KB entries:** `kb-001` through `kb-005` verified against the text in [Software_Engineer_Take_home_assign_.pdf](file:///c:/Users/DELL/Desktop/College/Gutbasket/gutbasket-tech-assignment/docs/Software_Engineer_Take_home_assign_.pdf) — **Passed**
- **Questions count & numbering:** `15` non-empty lines numbered `[1..15]` in [questions.txt](file:///c:/Users/DELL/Desktop/College/Gutbasket/gutbasket-tech-assignment/part-b/eval/questions.txt) — **Passed**
- **Expected criteria count & numbering:** `15` criteria numbered `[1..15]` in [expected.md](file:///c:/Users/DELL/Desktop/College/Gutbasket/gutbasket-tech-assignment/part-b/eval/expected.md) — **Passed**

Waiting for your review before proceeding.

## User Prompt (2026-12-11T15:16:13Z)

Update the Daily Brew knowledge base in part-b/kb/.

Important: Update ONLY knowledge-base content for entries 6–15.

Instructions

Inspect the existing KB files first.

Preserve the original five mandatory KB entries (kb-001 to kb-005) exactly as they are. Do not edit, rename, delete, or reformat them.

Add the following ten entries, using IDs kb-006 to kb-015:

kb-006: Discounts

Discount code BREW15 provides 15% off orders above ₹499.

Only one discount code can be used per order.

kb-007: Shipping Offers

Free shipping is available on prepaid orders above ₹499.

Shipping charges are ₹49 for orders below ₹499.

kb-008: Product Pricing

Daily Brew Classic Cold Brew is available in a 6-pack of 200 ml bottles.

Selling price: ₹540.

MRP: ₹600.

Contains zero added sugar.

kb-009: Order Cancellation

Orders can be cancelled before they enter the packing stage.

Customers must contact support and provide their order number.

kb-010: Damaged Products

Damaged products are eligible for replacement or refund.

Customers must report the issue within 48 hours of delivery.

A photo of the damaged product is required.

kb-011: Physical Cafe Information

The knowledge base does not contain confirmed information about Daily Brew physical cafe locations.

Never invent cafe addresses or claim that a cafe exists.

Offer to connect customers to support.

kb-012: Instant Coffee Caffeine

One cup of Daily Brew instant coffee contains approximately 60 mg of caffeine.

kb-013: Instant Coffee Preparation

Mix 1 teaspoon (approximately 2 g) of instant coffee with 150 ml of hot water or cold milk.

kb-014: Customer Support Escalation

For unresolved order issues, customers should contact the support team.

Ask for the order number when necessary.

Never invent order status, tracking information, or delivery updates.

kb-015: Medical Safety

Daily Brew products are food products, not medicine.

Never provide medical advice.

For pregnancy, heart conditions, or medication-related questions, recommend consulting a qualified doctor.

Restrictions

Do not modify part-b/eval/.

Do not change the existing five KB entries.

### Tool Interactions (2026-12-11T15:16:13Z)

- `update_focus`
- `run_command`

### Tool Interactions (2026-12-11T15:16:24Z)

- `update_focus`
- `write_file`
- `write_file`
- `write_file`
- `write_file`
- `write_file`

### Tool Interactions (2026-12-11T15:16:31Z)

- `write_file`
- `write_file`
- `write_file`
- `write_file`
- `write_file`

### Tool Interactions (2026-12-11T15:16:38Z)

- `run_command`

## Assistant Response (2026-12-11T15:16:54Z)

Updated `kb-006` through `kb-015` in `part-b/kb/` with the exact requested entries. The original five entries (`kb-001` to `kb-005`) and `part-b/eval/` were left untouched.

### Updated Files
- [kb-006.txt](file:///c:/Users/DELL/Desktop/College/Gutbasket/gutbasket-tech-assignment/part-b/kb/kb-006.txt) — Discounts (`BREW15`, 15% off above ₹499, one code per order)
- [kb-007.txt](file:///c:/Users/DELL/Desktop/College/Gutbasket/gutbasket-tech-assignment/part-b/kb/kb-007.txt) — Shipping Offers (free prepaid shipping above ₹499, ₹49 below ₹499)
- [kb-008.txt](file:///c:/Users/DELL/Desktop/College/Gutbasket/gutbasket-tech-assignment/part-b/kb/kb-008.txt) — Product Pricing (Classic Cold Brew 6-pack 200 ml, ₹540 selling price, ₹600 MRP, zero added sugar)
- [kb-009.txt](file:///c:/Users/DELL/Desktop/College/Gutbasket/gutbasket-tech-assignment/part-b/kb/kb-009.txt) — Order Cancellation (before packing stage via support with order number)
- [kb-010.txt](file:///c:/Users/DELL/Desktop/College/Gutbasket/gutbasket-tech-assignment/part-b/kb/kb-010.txt) — Damaged Products (replacement/refund within 48 hours of delivery with photo)
- [kb-011.txt](file:///c:/Users/DELL/Desktop/College/Gutbasket/gutbasket-tech-assignment/part-b/kb/kb-011.txt) — Physical Cafe Information (no confirmed cafe locations; never invent addresses; offer support)
- [kb-012.txt](file:///c:/Users/DELL/Desktop/College/Gutbasket/gutbasket-tech-assignment/part-b/kb/kb-012.txt) — Instant Coffee Caffeine (~60 mg per cup)
- [kb-013.txt](file:///c:/Users/DELL/Desktop/College/Gutbasket/gutbasket-tech-assignment/part-b/kb/kb-013.txt) — Instant Coffee Preparation (1 tsp / ~2 g in 150 ml hot water or cold milk)
- [kb-014.txt](file:///c:/Users/DELL/Desktop/College/Gutbasket/gutbasket-tech-assignment/part-b/kb/kb-014.txt) — Customer Support Escalation (contact support, ask for order number, never invent tracking/status)
- [kb-015.txt](file:///c:/Users/DELL/Desktop/College/Gutbasket/gutbasket-tech-assignment/part-b/kb/kb-015.txt) — Medical Safety (food, not medicine; never give medical advice; recommend consulting a qualified doctor)

### Validation
- Verified all 15 files (`kb-001.txt` through `kb-015.txt`) exist in `part-b/kb/` with matching `id` and `topic` headers.
- Confirmed `kb-001.txt`–`kb-005.txt` and `part-b/eval/` remain unmodified.
