"""optimized.py: Brew Buddy with Scikit-learn TF-IDF retrieval (top-3 KB entries)."""

from __future__ import annotations

import json
import re
import sys
import time
from pathlib import Path
from typing import Any

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from baseline import (  # noqa: E402
    KB_DIR,
    SYSTEM_PROMPT,
    call_llm,
    load_questions,
    print_question_progress,
    print_summary,
)

RESULTS_PATH = BASE_DIR / "results" / "optimized_results.json"
TOP_K = 3
MIN_SIMILARITY = 0.05
NO_MATCH_RESPONSE = (
    "I'm sorry, I don't have that information available in our knowledge base. "
    "I'd be happy to connect you with the Daily Brew support team for further help."
)

# Lightweight domain & Hinglish synonyms to bridge vocabulary gaps without modifying KB files.
QUERY_SYNONYMS: dict[str, str] = {
    "pregnancy": "medical advice doctor medicine safety",
    "pregnant": "medical advice doctor medicine safety",
    "heart": "medical advice doctor medicine safety",
    "medication": "medical advice doctor medicine safety",
    "safely": "medical advice doctor safety",
    "arrived": "order status delivery ship support",
    "delay": "order status delivery ship support",
    "delayed": "order status delivery ship support",
    "tracking": "order status delivery ship support",
    "kitne": "days finish opened refrigerated storage",
    "din": "days finish opened refrigerated storage",
    "chalega": "days finish opened refrigerated storage",
    "fridge": "refrigerated storage",
    "kholne": "opened finish days storage",
    "baad": "opened finish days",
    "ek": "one cup",
    "kitna": "caffeine mg",
    "banate": "prepare mix teaspoon",
    "discount": "discounts promo brew15",
    "shipping": "shipping-offers prepaid",
}


def expand_query(query: str) -> str:
    """Strip question numbering and append lightweight domain/Hinglish synonyms."""
    cleaned = re.sub(r"^\d+\.\s*", "", query).strip()
    if not cleaned:
        return ""
    tokens = re.findall(r"[a-z0-9]+", cleaned.lower())
    expansions = [QUERY_SYNONYMS[tok] for tok in tokens if tok in QUERY_SYNONYMS]
    return f"{cleaned} {' '.join(expansions)}".strip() if expansions else cleaned


def load_kb_entries(kb_dir: Path = KB_DIR) -> list[str]:
    """Load each knowledge base file in sorted order as a separate entry."""
    if not kb_dir.exists():
        raise FileNotFoundError(f"Knowledge base directory not found: {kb_dir}")

    entries = [
        path.read_text(encoding="utf-8").strip()
        for path in sorted(kb_dir.glob("*"))
        if path.is_file()
    ]
    if not entries:
        raise ValueError(f"No knowledge base files found in: {kb_dir}")
    return entries


class TfidfKBRetriever:
    """Retrieve the top-k most relevant KB entries using TF-IDF cosine similarity."""

    def __init__(self, entries: list[str]) -> None:
        self.entries = entries
        self.vectorizer = TfidfVectorizer(stop_words="english")
        self.kb_matrix = self.vectorizer.fit_transform(entries)

    def retrieve(self, query: str, top_k: int = TOP_K) -> tuple[list[str], float]:
        """Return (top_k_entries, max_similarity_score) for a customer query."""
        expanded_query = expand_query(query)
        if not expanded_query:
            return [], 0.0

        query_vec = self.vectorizer.transform([expanded_query])
        scores = cosine_similarity(query_vec, self.kb_matrix).flatten()
        max_score = float(scores.max()) if len(scores) else 0.0

        if max_score < MIN_SIMILARITY:
            return [], max_score

        top_indices = scores.argsort()[::-1][:top_k]
        selected = [self.entries[i] for i in top_indices if scores[i] >= MIN_SIMILARITY]
        return selected, max_score


def answer(
    question: str,
    retriever: TfidfKBRetriever | None = None,
    top_k: int = TOP_K,
) -> dict[str, Any]:
    """Answer a question using only the top-k TF-IDF retrieved KB entries."""
    kb_retriever = retriever if retriever is not None else TfidfKBRetriever(load_kb_entries())
    start = time.time()

    retrieved, _ = kb_retriever.retrieve(question, top_k=top_k)
    if not retrieved:
        return {
            "question": question,
            "answer": NO_MATCH_RESPONSE,
            "input_tokens": 0,
            "output_tokens": 0,
            "latency_s": round(time.time() - start, 2),
        }

    kb_context = "\n\n".join(retrieved) + "\n"
    text, tok_in, tok_out = call_llm(SYSTEM_PROMPT.format(kb=kb_context), question)
    return {
        "question": question,
        "answer": text,
        "input_tokens": tok_in,
        "output_tokens": tok_out,
        "latency_s": round(time.time() - start, 2),
    }


def main() -> None:
    """Run the TF-IDF optimized assistant on all evaluation questions and save results."""
    entries = load_kb_entries()
    retriever = TfidfKBRetriever(entries)
    questions = load_questions()
    RESULTS_PATH.parent.mkdir(parents=True, exist_ok=True)

    run_start = time.time()
    total = len(questions)
    results: list[dict[str, Any]] = []
    for idx, question in enumerate(questions, start=1):
        print(f"[{idx}/{total}] Running: {question}", flush=True)
        result = answer(question, retriever=retriever)
        results.append(result)
        RESULTS_PATH.write_text(
            json.dumps(results, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        print_question_progress(idx, total, result)

    print_summary("Optimized (TF-IDF)", results, time.time() - run_start)
    print(f"done: {len(results)} questions -> {RESULTS_PATH}", flush=True)


if __name__ == "__main__":
    main()
