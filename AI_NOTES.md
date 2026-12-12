# AI Notes
 
## Where the AI got something wrong or sub-optimal
 
### 1. It invented business facts for the knowledge base
- **What the AI did:** For `kb-006` to `kb-015`, it made up details I had not given it, such as bean and instant coffee prices, a Cash on Delivery limit of ₹2,000 and a "no decaf" statement.
- **How I caught it:** I reviewed the entries after it created them.
- **How I fixed it:** I wrote out the content for all ten entries myself and had the AI replace its versions, leaving `kb-001` to `kb-005` unchanged.
 
### 2. Part C code did not match the database layer
- **What the AI did:** While I was refining `app.py` with Claude (web), it produced code that failed at runtime because SQLite connection arguments were missing from function calls.
- **How I caught it:** I got a runtime error when running the app.
- **How I fixed it:** I shared the existing `database.py` with Claude and corrected the function calls to match its signatures.
 
### 3. The first TF-IDF retrieval ranked the wrong entries first
- **What the AI did:** For the Hinglish shelf-life question (Q14), the brewing entry ranked above the storage entry. For the pregnancy question (Q3), the safety entry ranked only third.
- **How I caught it:** I asked for the top 3 entries and scores for all 15 questions.
- **How I fixed it:** I asked for query expansion with domain and Hinglish synonyms. The storage entry moved to first for Q14, and the safety entries to first and second for Q3. This fixed retrieval, but Q14 answers still omit the storage temperature.
 
## A decision I made against the AI's suggestion
 
- **AI suggested:** A dashboard split into three tabs (search, open tickets, orders and flags).
- **I decided:** To put everything on a single page.
- **Why:** A support agent can move through search, filters and tickets without switching tabs, and the same information is not repeated across views.
 