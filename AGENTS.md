# Project Instructions
 
## Project
Gutbasket Tech Internship Assignment.
 
## Scope
- Part B: Brew Buddy AI customer assistant.
- Part C: Order management dashboard.
 
## Structure
- `part-b/`: `baseline.py`, `optimized.py`, `llm_judge.py`, `eval/`, `results/`
- `part-c/`: `app.py`, `database.py`, `generate_data.py`, `orders.csv`, `tickets.csv`, `tests/`
- `ai-logs/`: AI session logs
- Root: `README.md`, `AI_NOTES.md`, `requirements.txt`, `.env.example`
 
## How to Run
Activate the virtual environment and install `requirements.txt` first.
- Part B: `python part-b/baseline.py`, `python part-b/optimized.py`, `python part-b/llm_judge.py`
- Part C: `python part-c/generate_data.py`, `streamlit run part-c/app.py`
- Tests: `python -m pytest part-c/tests -v`
 
## Technology
- Python
- Streamlit
- SQLite
- Scikit-learn
- LLM provider through a modular interface.
 
## Coding Standards
- Write clean, modular Python code.
- Use type hints where practical.
- Handle exceptions properly.
- Keep API keys in environment variables.
- Never commit secrets.
- Write testable functions.
- Document important decisions.
 
## Important Rules
- Preserve the supplied baseline implementation.
- Measure actual token usage and latency.
- Never fabricate evaluation results.
- Keep Part B and Part C logically independent.
- Maintain AI session logs.
 