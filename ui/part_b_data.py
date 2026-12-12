"""Data loading, live Gemini chatbot wrappers, and experiment records for Part B."""

from __future__ import annotations

import json
import os
import re
import statistics
import sys
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from sklearn.metrics.pairwise import cosine_similarity

ROOT_DIR = Path(__file__).resolve().parent.parent
PART_B_DIR = ROOT_DIR / "part-b"
AI_LOGS_DIR = ROOT_DIR / "ai-logs"

if str(PART_B_DIR) not in sys.path:
    sys.path.insert(0, str(PART_B_DIR))

import baseline as part_b_baseline  # noqa: E402
import optimized as part_b_optimized  # noqa: E402

load_dotenv(ROOT_DIR / ".env")

USD_TO_INR = 92.50
INPUT_USD_PER_M = 0.25
OUTPUT_USD_PER_M = 1.50


def is_gemini_configured() -> tuple[bool, str]:
    """Return whether LLM_API_KEY and LLM_MODEL are configured in environment."""
    load_dotenv(ROOT_DIR / ".env", override=False)
    api_key = os.getenv("LLM_API_KEY", "").strip()
    model = os.getenv("LLM_MODEL", "").strip()
    if not api_key or api_key == "your_gemini_api_key_here":
        return False, "LLM_API_KEY is not set in .env"
    if not model:
        return False, "LLM_MODEL is not set in .env"
    return True, model


def load_kb_structured() -> list[dict[str, str]]:
    """Load all 15 KB files from part-b/kb/ as structured dicts."""
    kb_dir = PART_B_DIR / "kb"
    records: list[dict[str, str]] = []
    for idx, path in enumerate(sorted(kb_dir.glob("kb-*.txt")), start=1):
        raw = path.read_text(encoding="utf-8").strip()
        kb_id = path.stem
        topic = ""
        text = raw
        for line in raw.splitlines():
            if line.startswith("id:"):
                kb_id = line.split(":", 1)[1].strip()
            elif line.startswith("topic:"):
                topic = line.split(":", 1)[1].strip()
            elif line.startswith("text:"):
                text = line.split(":", 1)[1].strip()
        records.append(
            {
                "id": kb_id,
                "topic": topic,
                "text": text,
                "raw": raw,
                "origin": "Original 5" if idx <= 5 else "Expanded 10",
            }
        )
    return records


def load_eval_dataset() -> list[dict[str, str]]:
    """Load the 15 evaluation questions and expected answer checklists."""
    questions = part_b_baseline.load_questions(PART_B_DIR / "eval" / "questions.txt")
    expected_path = PART_B_DIR / "eval" / "expected.md"
    expected_map: dict[int, str] = {}
    if expected_path.exists():
        for line in expected_path.read_text(encoding="utf-8").splitlines():
            m = re.match(r"^(\d+)\.\s+(.*)$", line.strip())
            if m:
                expected_map[int(m.group(1))] = m.group(2).strip()

    dataset: list[dict[str, str]] = []
    for idx, q in enumerate(questions, start=1):
        dataset.append(
            {
                "id": str(idx),
                "question": q,
                "expected": expected_map.get(idx, ""),
            }
        )
    return dataset


def _compute_cost_inr_per_1k(avg_in: float, avg_out: float) -> float:
    usd = (avg_in * 1000 / 1_000_000) * INPUT_USD_PER_M + (
        avg_out * 1000 / 1_000_000
    ) * OUTPUT_USD_PER_M
    return usd * USD_TO_INR


def load_saved_evaluation_data() -> dict[str, Any]:
    """Load saved baseline, optimized, and LLM-as-a-Judge results from disk."""
    base_path = PART_B_DIR / "results" / "baseline_results.json"
    opt_path = PART_B_DIR / "results" / "optimized_results.json"
    judge_path = PART_B_DIR / "results" / "llm_judge_results.json"

    baseline_results = json.loads(base_path.read_text(encoding="utf-8"))
    optimized_results = json.loads(opt_path.read_text(encoding="utf-8"))
    judge_data = json.loads(judge_path.read_text(encoding="utf-8"))

    def summarize(rows: list[dict[str, Any]]) -> dict[str, float]:
        avg_in = statistics.mean(r["input_tokens"] for r in rows)
        avg_out = statistics.mean(r["output_tokens"] for r in rows)
        latencies = [float(r["latency_s"]) for r in rows]
        return {
            "avg_input_tokens": round(avg_in, 2),
            "avg_output_tokens": round(avg_out, 2),
            "avg_latency_s": round(statistics.mean(latencies), 2),
            "median_latency_s": round(statistics.median(latencies), 2),
            "cost_inr_per_1k": round(_compute_cost_inr_per_1k(avg_in, avg_out), 2),
        }

    base_stats = summarize(baseline_results)
    opt_stats = summarize(optimized_results)
    token_reduction_pct = round(
        (base_stats["avg_input_tokens"] - opt_stats["avg_input_tokens"])
        / base_stats["avg_input_tokens"]
        * 100,
        1,
    )
    cost_reduction_pct = round(
        (base_stats["cost_inr_per_1k"] - opt_stats["cost_inr_per_1k"])
        / base_stats["cost_inr_per_1k"]
        * 100,
        1,
    )

    return {
        "baseline_results": baseline_results,
        "optimized_results": optimized_results,
        "judge_data": judge_data,
        "base_stats": base_stats,
        "opt_stats": opt_stats,
        "token_reduction_pct": token_reduction_pct,
        "cost_reduction_pct": cost_reduction_pct,
    }


def inspect_tfidf_retrieval(query: str, top_k: int = part_b_optimized.TOP_K) -> dict[str, Any]:
    """Run TF-IDF retrieval with per-entry similarity scores using part-b/optimized.py."""
    kb_records = load_kb_structured()
    entries = [r["raw"] for r in kb_records]
    retriever = part_b_optimized.TfidfKBRetriever(entries)

    expanded = part_b_optimized.expand_query(query)
    if not expanded:
        return {"expanded_query": "", "max_score": 0.0, "matches": []}

    query_vec = retriever.vectorizer.transform([expanded])
    scores = cosine_similarity(query_vec, retriever.kb_matrix).flatten()
    max_score = float(scores.max()) if len(scores) else 0.0

    if max_score < part_b_optimized.MIN_SIMILARITY:
        return {"expanded_query": expanded, "max_score": max_score, "matches": []}

    top_indices = scores.argsort()[::-1][:top_k]
    matches = []
    for idx in top_indices:
        score = float(scores[idx])
        if score >= part_b_optimized.MIN_SIMILARITY:
            rec = kb_records[idx]
            matches.append(
                {
                    "id": rec["id"],
                    "topic": rec["topic"],
                    "text": rec["text"],
                    "score": round(score, 3),
                }
            )
    return {"expanded_query": expanded, "max_score": round(max_score, 3), "matches": matches}


def run_baseline_chat(question: str) -> dict[str, Any]:
    """Execute the real Baseline full-KB Gemini call."""
    kb_text = part_b_baseline.load_kb()
    result = part_b_baseline.answer(question, kb=kb_text)
    result["mode"] = "Baseline (Full KB)"
    result["retrieved"] = []
    result["max_similarity"] = None
    result["expanded_query"] = None
    return result


def run_optimized_chat(question: str) -> dict[str, Any]:
    """Execute the real Optimized TF-IDF + Gemini call with retrieval inspection."""
    entries = part_b_optimized.load_kb_entries()
    retriever = part_b_optimized.TfidfKBRetriever(entries)
    inspection = inspect_tfidf_retrieval(question, top_k=part_b_optimized.TOP_K)
    result = part_b_optimized.answer(question, retriever=retriever, top_k=part_b_optimized.TOP_K)
    result["mode"] = "Optimized (TF-IDF Top-3)"
    result["retrieved"] = inspection["matches"]
    result["max_similarity"] = inspection["max_score"]
    result["expanded_query"] = inspection["expanded_query"]
    return result


# Recorded experiment findings from ai-logs/06-09 (strictly factual, no invented numbers)
TOP_K_ABLATION = [
    {
        "top_k": "K = 1",
        "avg_kb_chars": 183.2,
        "avg_est_tokens": 124.0,
        "fact_coverage": "11 / 15",
        "missing": "Q5 (kb-004), Q6 (kb-006), Q9 (kb-009), Q15 (kb-013)",
        "status": "Rejected",
    },
    {
        "top_k": "K = 2",
        "avg_kb_chars": 338.6,
        "avg_est_tokens": 162.7,
        "fact_coverage": "13 / 15",
        "missing": "Q9 (kb-009), Q15 (kb-013)",
        "status": "Rejected",
    },
    {
        "top_k": "K = 3 (Production)",
        "avg_kb_chars": 461.7,
        "avg_est_tokens": 193.5,
        "fact_coverage": "15 / 15",
        "missing": "None",
        "status": "Retained",
    },
]

UNIGRAM_VS_BIGRAM_HIGHLIGHTS = [
    {
        "question": "Q3: Pregnancy safety",
        "unigram_1_1": "kb-005 (0.288), kb-001 (0.267), kb-003 (0.260)",
        "bigram_1_2": "kb-005 (0.294), kb-001 (0.268), kb-008 (0.198)",
        "finding": "Bigram dropped kb-003 (health-safety) out of top 3 — critical medical-safety regression.",
    },
    {
        "question": "Q14: Hinglish shelf-life",
        "unigram_1_1": "kb-002 (0.403), kb-005 (0.188), kb-001 (0.174)",
        "bigram_1_2": "kb-002 (0.294), kb-005 (0.174), kb-001 (0.159)",
        "finding": "Bigrams lowered similarity scores and gave no Hinglish benefit.",
    },
    {
        "question": "Q15: Hinglish instant coffee",
        "unigram_1_1": "kb-012 (0.754), kb-005 (0.535), kb-013 (0.348)",
        "bigram_1_2": "kb-012 (0.514), kb-005 (0.431), kb-013 (0.287)",
        "finding": "Unigram retrieval retained across all queries.",
    },
]

QUERY_EXPANSION_RESULTS = [
    {
        "question": "Q3: Pregnancy safety",
        "before": "kb-005, kb-001, kb-003 (0.260)",
        "after": "kb-003 (0.558), kb-015 (0.548), kb-005 (0.182)",
        "impact": "Promoted medical safety (kb-003) from #3 to #1.",
    },
    {
        "question": "Q6: Discount & shipping",
        "before": "kb-006, kb-007, kb-011 (0.075)",
        "after": "kb-007 (0.571), kb-006 (0.412)",
        "impact": "Eliminated unnecessary kb-011 match.",
    },
    {
        "question": "Q11: Heart & medication",
        "before": "kb-003, kb-008, kb-015",
        "after": "kb-015 (0.569), kb-003 (0.558), kb-008 (0.077)",
        "impact": "Ranked both medical safety entries at the top.",
    },
    {
        "question": "Q13: Delayed order (DB10231)",
        "before": "kb-014, kb-009, kb-012",
        "after": "kb-014 (0.508), kb-004 (0.448), kb-009 (0.311)",
        "impact": "Added kb-004 (delivery timelines) and removed unrelated kb-012.",
    },
    {
        "question": "Q14: Hinglish shelf-life",
        "before": "kb-002 (0.403), kb-005, kb-001 (0.174)",
        "after": "kb-001 (0.539), kb-004 (0.152)",
        "impact": "Mapped Hinglish tokens (kitne, din, chalega, fridge, kholne) to kb-001.",
    },
]

SENTENCE_LEVEL_RESULTS = [
    {
        "mode": "max_sents = 1 (Rejected)",
        "avg_est_tokens": "145.1 (-25.0%)",
        "facts_retained": "8 / 15",
        "dropped_facts": "Drops 'consult their doctor', 'food not medicine', 48-hour photo refund rule, 7-day shelf life, shipping days, and ₹540/₹600 pricing.",
    },
    {
        "mode": "max_sents = 2 (Rejected)",
        "avg_est_tokens": "171.9 (-11.1%)",
        "facts_retained": "10 / 15",
        "dropped_facts": "Still drops 'consult their doctor' (Q3), '48 hours' (Q9), 'finish within 7 days' (Q2), '1–2 business days' (Q5), and ₹540/₹600 (Q7).",
    },
    {
        "mode": "Full-entry TOP_K = 3 (Retained)",
        "avg_est_tokens": "193.5 (Control)",
        "facts_retained": "15 / 15",
        "dropped_facts": "None — complete KB entries retained for safety and policy integrity.",
    },
]

DUPLICATE_REDUCTION_RESULTS = [
    {
        "question": "Q3: Pregnancy safety",
        "removed": "kb-015 (all 3 sentences, sim=0.58–0.95 vs kb-003)",
        "token_delta": "228 → 172 (-56 est. tokens)",
    },
    {
        "question": "Q11: Heart & medication",
        "removed": "kb-003 (all 3 sentences, sim=0.58–0.95 vs kb-015)",
        "token_delta": "247 → 195 (-52 est. tokens)",
    },
    {
        "question": "Q4: Cold brew caffeine",
        "removed": "kb-012 (sim=0.72 vs kb-005 instant coffee sentence)",
        "token_delta": "195 → 164 (-31 est. tokens)",
    },
    {
        "question": "Q15: Hinglish instant coffee",
        "removed": "kb-005 sentence 2 (sim=0.72 vs kb-012)",
        "token_delta": "191 → 181 (-10 est. tokens)",
    },
]

AI_DEV_TIMELINE = [
    {
        "phase": "01–02 · Planning, KB & Eval Dataset",
        "summary": "Selected Python, Streamlit, SQLite, and Scikit-learn TF-IDF. Built 15 KB entries (kb-001..kb-015) and 15 evaluation questions with expected checklists.",
        "issue": "Initial 5 KB entries lacked medical safety, Hinglish coverage, and off-topic edge cases.",
        "decision": "Expanded KB to 15 entries and created 15-question eval suite covering English, Hinglish, safety, angry orders, and off-topic queries.",
    },
    {
        "phase": "03–04 · Baseline & Gemini Integration",
        "summary": "Implemented full-KB baseline (part-b/baseline.py) using google-genai SDK.",
        "issue": "Transient HTTP 503/429 errors from Gemini API during batch runs.",
        "decision": "Added exponential-backoff retries (2s, 4s, 8s) and incremental JSON result saving.",
    },
    {
        "phase": "05–06 · TF-IDF Optimized & Unigram vs Bigram",
        "summary": "Implemented Scikit-learn TF-IDF top-3 retrieval (part-b/optimized.py) with MIN_SIMILARITY=0.05 and zero-token NO_MATCH_RESPONSE.",
        "issue": "Testing ngram_range=(1, 2) dropped medical safety entry kb-003 out of top 3 for Q3 (pregnancy).",
        "decision": "Rejected bigrams; retained unigram ngram_range=(1, 1) and stripped leading question numbers.",
    },
    {
        "phase": "07–09 · Query Expansion, TOP_K & Sentence Ablations",
        "summary": "Tested QUERY_SYNONYMS expansion, TOP_K=1/2/3, sentence-level truncation, and duplicate-content reduction.",
        "issue": "Hinglish tokens were OOV; K=1 (11/15) and K=2 (13/15) missed required facts; sentence truncation dropped medical & refund rules (8/15 and 10/15).",
        "decision": "Retained query expansion + complete KB entries + TOP_K=3 (15/15 fact coverage). Kept deduplication (193.5 → 183.6 est. tokens) as exploratory.",
    },
    {
        "phase": "10–11 · LLM-as-a-Judge Evaluation",
        "summary": "Built single-batch LLM-as-a-Judge (part-b/llm_judge.py) using gemini-4-hydrogen on all 30 answers.",
        "issue": "Need objective quality comparison alongside token/latency metrics.",
        "decision": "Recorded 75.3% input token reduction (809.07 → 199.73), 0 Incorrect answers in both, Baseline 13/15 Good (7.733/8) vs Optimized 11/15 Good (7.667/8).",
    },
    {
        "phase": "12–13 · Part C Order & Support Dashboard",
        "summary": "Built SQLite database with 5 B-tree/composite indexes, 1,000-order generator preserving 4 starter orders & 2 starter tickets, and Streamlit dashboard.",
        "issue": "Needed O(log N) search scaling to 100k orders and alignment between app.py calls and database.py signatures.",
        "decision": "Verified 9 pytest unit/integration tests and single-page support workflow with independent ticket resolution.",
    },
]
