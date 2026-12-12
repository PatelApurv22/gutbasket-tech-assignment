"""baseline.py: Naive Brew Buddy baseline that sends the whole knowledge base on every prompt."""

from __future__ import annotations

import json
import os
import statistics
import time
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from google import genai
from google.genai import types
from google.genai.errors import APIError

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent
KB_DIR = BASE_DIR / "kb"
QUESTIONS_PATH = BASE_DIR / "eval" / "questions.txt"
RESULTS_PATH = BASE_DIR / "results" / "baseline_results.json"

SYSTEM_PROMPT = """You are Brew Buddy, the friendly assistant for Daily Brew coffee.
Answer ONLY using the knowledge base below. If the answer is not in it, say you are not sure and offer to connect the customer to the support team.
Never give medical advice.

KNOWLEDGE BASE:
{kb}
"""


def load_kb(kb_dir: Path = KB_DIR) -> str:
    """Load and concatenate all knowledge base files in sorted order."""
    if not kb_dir.exists():
        raise FileNotFoundError(f"Knowledge base directory not found: {kb_dir}")

    parts: list[str] = []
    for path in sorted(kb_dir.glob("*")):
        if path.is_file():
            parts.append(path.read_text(encoding="utf-8").strip())

    if not parts:
        raise ValueError(f"No knowledge base files found in: {kb_dir}")

    return "\n\n".join(parts) + "\n"


def call_llm(system: str, user: str) -> tuple[str, int, int]:
    """Call the Google Gemini API via the google-genai SDK.

    Reads LLM_MODEL and LLM_API_KEY from environment variables (.env) and returns
    (answer_text, input_tokens, output_tokens) from the API response usage metadata.
    """
    api_key = os.getenv("LLM_API_KEY", "").strip()
    model = os.getenv("LLM_MODEL", "").strip()

    if not api_key:
        raise ValueError("LLM_API_KEY is missing. Set it in your .env file.")
    if not model:
        raise ValueError("LLM_MODEL is missing. Set it in your .env file (e.g. gemini-2.5-flash).")

    client = genai.Client(api_key=api_key)
    max_attempts = 4
    retryable_codes = {429, 503}
    response = None

    for attempt in range(1, max_attempts + 1):
        try:
            response = client.models.generate_content(
                model=model,
                contents=user,
                config=types.GenerateContentConfig(
                    system_instruction=system,
                ),
            )
            break
        except APIError as exc:
            if exc.code in retryable_codes and attempt < max_attempts:
                delay = 2**attempt  # 2, 4, 8 seconds
                print(
                    f"  Retry attempt {attempt}/{max_attempts - 1} after HTTP {exc.code} "
                    f"(waiting {delay}s)...",
                    flush=True,
                )
                time.sleep(delay)
                continue
            raise RuntimeError(f"Gemini API error (status {exc.code}): {exc.message}") from exc
        except Exception as exc:
            raise RuntimeError("Failed to call Gemini API.") from exc

    answer_text = (response.text or "").strip()
    if not answer_text:
        raise RuntimeError("Gemini API returned an empty response.")

    usage = response.usage_metadata
    if usage is None:
        raise RuntimeError("Gemini API response did not include usage_metadata.")

    input_tokens = int(getattr(usage, "prompt_token_count", 0) or 0)
    output_tokens = int(getattr(usage, "candidates_token_count", 0) or 0)
    return answer_text, input_tokens, output_tokens


def answer(question: str, kb: str | None = None) -> dict[str, Any]:
    """Answer a single question using the full KB and record token usage and latency."""
    kb_text = kb if kb is not None else load_kb()
    start = time.time()
    text, tok_in, tok_out = call_llm(SYSTEM_PROMPT.format(kb=kb_text), question)
    latency_s = round(time.time() - start, 2)
    return {
        "question": question,
        "answer": text,
        "input_tokens": tok_in,
        "output_tokens": tok_out,
        "latency_s": latency_s,
    }


def load_questions(questions_path: Path = QUESTIONS_PATH) -> list[str]:
    """Load non-empty evaluation questions from disk."""
    if not questions_path.exists():
        raise FileNotFoundError(f"Questions file not found: {questions_path}")
    return [
        line.strip()
        for line in questions_path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def print_question_progress(index: int, total: int, result: dict[str, Any]) -> None:
    """Print per-question latency and token usage to stdout."""
    print(
        f"[{index}/{total}] Done | latency={result['latency_s']:.2f}s | "
        f"in={result['input_tokens']} | out={result['output_tokens']}",
        flush=True,
    )


def print_summary(label: str, results: list[dict[str, Any]], total_elapsed_s: float) -> None:
    """Print aggregate latency, token usage, and total execution time."""
    if not results:
        print(f"{label}: no results recorded.", flush=True)
        return

    latencies = [float(r["latency_s"]) for r in results]
    avg_in = statistics.mean(r["input_tokens"] for r in results)
    avg_out = statistics.mean(r["output_tokens"] for r in results)

    print(f"\n--- {label} Summary ({len(results)} questions) ---", flush=True)
    print(
        f"Latency (s): avg={statistics.mean(latencies):.2f} | "
        f"median={statistics.median(latencies):.2f} | max={max(latencies):.2f}",
        flush=True,
    )
    print(f"Avg tokens:  in={avg_in:.2f} | out={avg_out:.2f}", flush=True)
    print(f"Total execution time: {total_elapsed_s:.2f}s", flush=True)


def main() -> None:
    """Run the baseline assistant on all evaluation questions and save results."""
    kb_text = load_kb()
    questions = load_questions()
    RESULTS_PATH.parent.mkdir(parents=True, exist_ok=True)

    run_start = time.time()
    total = len(questions)
    results: list[dict[str, Any]] = []
    for idx, question in enumerate(questions, start=1):
        print(f"[{idx}/{total}] Running: {question}", flush=True)
        result = answer(question, kb=kb_text)
        results.append(result)
        RESULTS_PATH.write_text(
            json.dumps(results, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        print_question_progress(idx, total, result)

    print_summary("Baseline", results, time.time() - run_start)
    print(f"done: {len(results)} questions -> {RESULTS_PATH}", flush=True)


if __name__ == "__main__":
    main()
