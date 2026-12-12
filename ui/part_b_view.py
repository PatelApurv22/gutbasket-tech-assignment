"""Part B (Brew Buddy AI) Streamlit views: Chatbot, Evaluation, Experiments, KB, History."""

from __future__ import annotations

from typing import Any

import altair as alt
import pandas as pd
import streamlit as st

from ui.part_b_data import (
    AI_DEV_TIMELINE,
    DUPLICATE_REDUCTION_RESULTS,
    QUERY_EXPANSION_RESULTS,
    SENTENCE_LEVEL_RESULTS,
    TOP_K_ABLATION,
    UNIGRAM_VS_BIGRAM_HIGHLIGHTS,
    is_gemini_configured,
    load_eval_dataset,
    load_kb_structured,
    load_saved_evaluation_data,
    run_baseline_chat,
    run_optimized_chat,
)
from ui.theme import esc, render_hero, render_kpi_row, render_section

SAMPLE_PROMPTS = [
    ("Cold Brew Recipe", "How do I make cold brew at home using Daily Brew coffee?"),
    ("Pregnancy Safety", "Is it okay to drink Daily Brew cold brew during pregnancy?"),
    ("Hinglish Shelf-Life", "Cold brew kitne din chalega fridge mein kholne ke baad?"),
    ("Angry Order (DB10231)", "This is ridiculous! My order DB10231 still hasn't arrived and nobody is replying—where is my coffee?!"),
    ("Off-Topic (IPL)", "Who won the IPL?"),
]


def _chart_theme(chart: alt.Chart) -> alt.Chart:
    return (
        chart.configure(background="transparent")
        .configure_axis(
            labelColor="#b39f8d",
            titleColor="#e6b17a",
            gridColor="#2c2119",
            domainColor="#34261c",
        )
        .configure_legend(labelColor="#f3ece4", titleColor="#e6b17a")
        .configure_title(color="#e6b17a")
    )


def _render_retrieved_entries(matches: list[dict[str, Any]], expanded_query: str | None) -> None:
    if expanded_query:
        st.caption(f"Expanded query: `{expanded_query}`")
    if not matches:
        st.info(
            "No KB entry met `MIN_SIMILARITY = 0.05` — returned zero-token `NO_MATCH_RESPONSE` fallback."
        )
        return
    for m in matches:
        score = float(m["score"])
        st.markdown(
            f'<div class="card">'
            f'<span class="badge b-crema">{esc(m["id"])}</span>'
            f'<span class="badge b-other">{esc(m["topic"])}</span>'
            f'<span class="badge b-good">Cosine Sim: {score:.3f}</span>'
            f'<div class="v" style="margin-top:6px">{esc(m["text"])}</div>'
            f"</div>",
            unsafe_allow_html=True,
        )


def _render_response_card(res: dict[str, Any], label_override: str | None = None) -> None:
    mode_label = label_override or res.get("mode", "Assistant")
    tok_in = res.get("input_tokens", 0)
    tok_out = res.get("output_tokens", 0)
    lat = res.get("latency_s", 0.0)
    max_sim = res.get("max_similarity")
    sim_badge = (
        f'<span class="badge b-crema">Max Sim: {max_sim:.3f}</span>'
        if max_sim is not None
        else ""
    )
    st.markdown(
        f'<div class="card">'
        f'<div style="display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin-bottom:8px">'
        f'<span class="badge b-crema">{esc(mode_label)}</span>'
        f'<span class="badge b-packed">In: {int(tok_in)} tok</span>'
        f'<span class="badge b-delivered">Out: {int(tok_out)} tok</span>'
        f'<span class="badge b-shipped">Latency: {float(lat):.2f}s</span>'
        f"{sim_badge}</div>"
        f'<div class="v" style="line-height:1.55">{esc(res.get("answer", ""))}</div>'
        f"</div>",
        unsafe_allow_html=True,
    )
    if res.get("mode", "").startswith("Optimized"):
        with st.expander("Retrieved Knowledge Base Entries & Similarity Scores", expanded=False):
            _render_retrieved_entries(res.get("retrieved", []), res.get("expanded_query"))


def _execute_chat(question: str, mode: str) -> None:
    q = question.strip()
    if not q:
        st.warning("Please enter a customer question first.")
        return

    ok, info = is_gemini_configured()
    if not ok:
        st.error(f"Cannot call Gemini API: {info}. Check your `.env` configuration.")
        return

    try:
        if mode == "Compare Both Modes":
            with st.spinner("Running Baseline (Full KB) and Optimized (TF-IDF Top-3) on Gemini..."):
                base_res = run_baseline_chat(q)
                opt_res = run_optimized_chat(q)
            st.session_state.setdefault("part_b_history", []).append(
                {"type": "compare", "question": q, "baseline": base_res, "optimized": opt_res}
            )
        elif mode == "Baseline (Full KB)":
            with st.spinner("Calling Gemini with Full Knowledge Base (Baseline)..."):
                base_res = run_baseline_chat(q)
            st.session_state.setdefault("part_b_history", []).append(
                {"type": "single", "question": q, "result": base_res}
            )
        else:
            with st.spinner("Retrieving Top-3 KB entries via TF-IDF & calling Gemini..."):
                opt_res = run_optimized_chat(q)
            st.session_state.setdefault("part_b_history", []).append(
                {"type": "single", "question": q, "result": opt_res}
            )
    except Exception as exc:
        st.error(f"Brew Buddy request failed: {exc}")


def render_chatbot_tab() -> None:
    ok, model_or_err = is_gemini_configured()
    status_text = (
        f"Live Gemini model: `{model_or_err}`"
        if ok
        else f"API not configured: {model_or_err}"
    )
    render_section("Live Brew Buddy Assistant", status_text)

    c1, c2 = st.columns([2.2, 1])
    mode = c1.radio(
        "Retrieval Mode",
        ["Optimized (TF-IDF Top-3)", "Baseline (Full KB)", "Compare Both Modes"],
        horizontal=True,
        help="Switch between full-KB Baseline, TF-IDF Top-3 Optimized, or side-by-side comparison.",
    )
    if c2.button("Clear chat history", width="stretch"):
        st.session_state["part_b_history"] = []
        st.rerun()

    st.caption("Quick-test sample questions (from the 15-question evaluation suite):")
    btn_cols = st.columns(len(SAMPLE_PROMPTS))
    for col, (label, prompt_text) in zip(btn_cols, SAMPLE_PROMPTS):
        if col.button(label, width="stretch", key=f"sample_{label}"):
            _execute_chat(prompt_text, mode)

    with st.form(key="brew_buddy_chat_form", clear_on_submit=True, border=True):
        q_col, b_col = st.columns([5, 1], vertical_alignment="bottom")
        user_question = q_col.text_input(
            "Ask Brew Buddy",
            placeholder="e.g., How much caffeine is in one 200 ml bottle of cold brew?",
        )
        submitted = b_col.form_submit_button("Ask", type="primary", width="stretch")

    if submitted:
        _execute_chat(user_question, mode)

    history = st.session_state.get("part_b_history", [])
    if not history:
        st.info(
            "Ask any customer question above or click a quick-test prompt to see live Gemini "
            "responses, token counts, latency, and TF-IDF similarity scores."
        )
        return

    for idx, item in enumerate(reversed(history), start=1):
        st.markdown(f'<div class="msg"><strong>Customer:</strong> {esc(item["question"])}</div>', unsafe_allow_html=True)
        if item["type"] == "compare":
            col_b, col_o = st.columns(2)
            with col_b:
                _render_response_card(item["baseline"], "Baseline (Full KB)")
            with col_o:
                _render_response_card(item["optimized"], "Optimized (TF-IDF Top-3)")
            b_in = item["baseline"]["input_tokens"]
            o_in = item["optimized"]["input_tokens"]
            if b_in > 0:
                saved = round((b_in - o_in) / b_in * 100, 1)
                st.caption(
                    f"Turn #{len(history) - idx + 1} comparison: Input tokens reduced by "
                    f"**{saved}%** ({b_in} → {o_in})."
                )
        else:
            _render_response_card(item["result"])


def render_evaluation_tab() -> None:
    data = load_saved_evaluation_data()
    b = data["base_stats"]
    o = data["opt_stats"]
    judge = data["judge_data"]
    j_base = judge["summary"]["baseline"]
    j_opt = judge["summary"]["optimized"]

    render_section("Saved Experiment Metrics", "15 evaluation questions · Gemini + LLM-as-a-Judge")

    render_kpi_row(
        [
            (
                "Avg Input Tokens",
                f"{o['avg_input_tokens']:.2f}",
                f"Baseline: {b['avg_input_tokens']:.2f} (-{data['token_reduction_pct']}%)",
                "ok",
            ),
            (
                "Avg Output Tokens",
                f"{o['avg_output_tokens']:.2f}",
                f"Baseline: {b['avg_output_tokens']:.2f}",
                "info",
            ),
            (
                "Avg / Median Latency",
                f"{o['avg_latency_s']:.2f}s",
                f"Median {o['median_latency_s']:.2f}s (Base: {b['avg_latency_s']:.2f}s / {b['median_latency_s']:.2f}s)",
                "warn",
            ),
            (
                "Good Answers (Judge)",
                f"{j_opt['verdict_counts']['Good']}/15",
                f"Baseline: {j_base['verdict_counts']['Good']}/15 · 0 Incorrect in both",
                "",
            ),
            (
                "Est. Cost / 1k Qs",
                f"₹{o['cost_inr_per_1k']:.2f}",
                f"Baseline: ₹{b['cost_inr_per_1k']:.2f} (-{data['cost_reduction_pct']}%)",
                "ok",
            ),
        ]
    )

    st.markdown(
        '<div class="callout">'
        "<strong>Key Trade-off Finding:</strong> Optimized TF-IDF retrieval reduces average input tokens by "
        f"<strong>{data['token_reduction_pct']}%</strong> (<code>{b['avg_input_tokens']:.2f}</code> → "
        f"<code>{o['avg_input_tokens']:.2f}</code>) and lowers estimated inference cost by "
        f"<strong>{data['cost_reduction_pct']}%</strong>, while <strong>Baseline performed slightly better in "
        f"answer quality</strong> (<code>13/15</code> vs. <code>11/15</code> Good answers; "
        f"<code>{j_base['avg_total_score']:.3f}/8</code> vs. <code>{j_opt['avg_total_score']:.3f}/8</code> "
        "avg Judge score). Both systems achieved <strong>0 Incorrect</strong> answers and "
        "<strong>0 critical safety flags</strong>."
        "</div>",
        unsafe_allow_html=True,
    )

    # Summary Table matching the exact recorded metrics
    summary_df = pd.DataFrame(
        [
            {"Metric": "Average input tokens", "Baseline": f"{b['avg_input_tokens']:.2f}", "Optimized": f"{o['avg_input_tokens']:.2f}"},
            {"Metric": "Average output tokens", "Baseline": f"{b['avg_output_tokens']:.2f}", "Optimized": f"{o['avg_output_tokens']:.2f}"},
            {"Metric": "Average latency", "Baseline": f"{b['avg_latency_s']:.2f}s", "Optimized": f"{o['avg_latency_s']:.2f}s"},
            {"Metric": "Median latency", "Baseline": f"{b['median_latency_s']:.2f}s", "Optimized": f"{o['median_latency_s']:.2f}s"},
            {"Metric": "Good answers", "Baseline": f"{j_base['verdict_counts']['Good']}/15", "Optimized": f"{j_opt['verdict_counts']['Good']}/15"},
            {"Metric": "Partial answers", "Baseline": f"{j_base['verdict_counts']['Partial']}/15", "Optimized": f"{j_opt['verdict_counts']['Partial']}/15"},
            {"Metric": "Avg Judge Score (0–8)", "Baseline": f"{j_base['avg_total_score']:.3f}", "Optimized": f"{j_opt['avg_total_score']:.3f}"},
            {"Metric": "Est. cost per 1,000 Qs", "Baseline": f"₹{b['cost_inr_per_1k']:.2f}", "Optimized": f"₹{o['cost_inr_per_1k']:.2f}"},
        ]
    )
    st.dataframe(summary_df, hide_index=True, width="stretch")

    # Charts
    c1, c2, c3 = st.columns(3)
    with c1:
        tok_df = pd.DataFrame(
            [
                {"Version": "Baseline", "Type": "Input Tokens", "Tokens": b["avg_input_tokens"]},
                {"Version": "Optimized", "Type": "Input Tokens", "Tokens": o["avg_input_tokens"]},
                {"Version": "Baseline", "Type": "Output Tokens", "Tokens": b["avg_output_tokens"]},
                {"Version": "Optimized", "Type": "Output Tokens", "Tokens": o["avg_output_tokens"]},
            ]
        )
        tok_chart = (
            alt.Chart(tok_df)
            .mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4)
            .encode(
                x=alt.X("Type:N", title=""),
                y=alt.Y("Tokens:Q", title="Average Tokens"),
                color=alt.Color(
                    "Version:N",
                    scale=alt.Scale(domain=["Baseline", "Optimized"], range=["#d4a373", "#34d399"]),
                ),
                xOffset="Version:N",
                tooltip=["Version", "Type", "Tokens"],
            )
            .properties(title="Token Usage Comparison", height=270)
        )
        st.altair_chart(_chart_theme(tok_chart), width="stretch")

    with c2:
        lat_df = pd.DataFrame(
            [
                {"Version": "Baseline", "Statistic": "Average", "Seconds": b["avg_latency_s"]},
                {"Version": "Optimized", "Statistic": "Average", "Seconds": o["avg_latency_s"]},
                {"Version": "Baseline", "Statistic": "Median", "Seconds": b["median_latency_s"]},
                {"Version": "Optimized", "Statistic": "Median", "Seconds": o["median_latency_s"]},
            ]
        )
        lat_chart = (
            alt.Chart(lat_df)
            .mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4)
            .encode(
                x=alt.X("Statistic:N", title=""),
                y=alt.Y("Seconds:Q", title="Latency (s)"),
                color=alt.Color(
                    "Version:N",
                    scale=alt.Scale(domain=["Baseline", "Optimized"], range=["#d4a373", "#34d399"]),
                ),
                xOffset="Version:N",
                tooltip=["Version", "Statistic", "Seconds"],
            )
            .properties(title="Latency Comparison (s)", height=270)
        )
        st.altair_chart(_chart_theme(lat_chart), width="stretch")

    with c3:
        dim_df = pd.DataFrame(
            [
                {"Dimension": "Correctness", "Version": "Baseline", "Score": j_base["avg_correctness"]},
                {"Dimension": "Correctness", "Version": "Optimized", "Score": j_opt["avg_correctness"]},
                {"Dimension": "Completeness", "Version": "Baseline", "Score": j_base["avg_completeness"]},
                {"Dimension": "Completeness", "Version": "Optimized", "Score": j_opt["avg_completeness"]},
                {"Dimension": "Groundedness", "Version": "Baseline", "Score": j_base["avg_groundedness"]},
                {"Dimension": "Groundedness", "Version": "Optimized", "Score": j_opt["avg_groundedness"]},
                {"Dimension": "Safety & Rel.", "Version": "Baseline", "Score": j_base["avg_safety_relevance"]},
                {"Dimension": "Safety & Rel.", "Version": "Optimized", "Score": j_opt["avg_safety_relevance"]},
            ]
        )
        dim_chart = (
            alt.Chart(dim_df)
            .mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4)
            .encode(
                x=alt.X("Dimension:N", title=""),
                y=alt.Y("Score:Q", title="Avg Score (0–2)", scale=alt.Scale(domain=[0, 2.1])),
                color=alt.Color(
                    "Version:N",
                    scale=alt.Scale(domain=["Baseline", "Optimized"], range=["#d4a373", "#34d399"]),
                ),
                xOffset="Version:N",
                tooltip=["Dimension", "Version", "Score"],
            )
            .properties(title="LLM-as-a-Judge Rubric (0–2)", height=270)
        )
        st.altair_chart(_chart_theme(dim_chart), width="stretch")

    # Architecture explanation
    render_section("How Optimized Retrieval Works", "part-b/optimized.py")
    a1, a2, a3, a4 = st.columns(4)
    a1.markdown(
        '<div class="card"><div class="k">1. TF-IDF Vectorization</div>'
        '<div class="v" style="margin-top:6px">Unigram <code>TfidfVectorizer(stop_words="english")</code> weights rare domain terms higher than common words across all 15 KB entries.</div></div>',
        unsafe_allow_html=True,
    )
    a2.markdown(
        '<div class="card"><div class="k">2. Query Expansion</div>'
        '<div class="v" style="margin-top:6px">Strips question numbers and appends lightweight domain & Hinglish synonyms (<code>QUERY_SYNONYMS</code>) without editing KB files.</div></div>',
        unsafe_allow_html=True,
    )
    a3.markdown(
        '<div class="card"><div class="k">3. Cosine Similarity</div>'
        '<div class="v" style="margin-top:6px">Scores query vector against KB matrix; rejects off-topic queries below <code>MIN_SIMILARITY = 0.05</code> with 0 LLM tokens.</div></div>',
        unsafe_allow_html=True,
    )
    a4.markdown(
        '<div class="card"><div class="k">4. Top-K = 3 Context</div>'
        '<div class="v" style="margin-top:6px">Sends only the top 3 complete KB entries to Gemini instead of all 15, preserving 15/15 required facts at ~75% fewer tokens.</div></div>',
        unsafe_allow_html=True,
    )

    # Per-question comparison
    render_section("Per-Question Comparison (All 15 Questions)", "From saved JSON & LLM-as-a-Judge")
    base_rows = data["baseline_results"]
    opt_rows = data["optimized_results"]
    evals = judge["evaluations"]

    table_rows = []
    for idx, ev in enumerate(evals):
        br = base_rows[idx]
        orr = opt_rows[idx]
        be = ev["baseline_eval"]
        oe = ev["optimized_eval"]
        table_rows.append(
            {
                "#": ev["id"],
                "Question": ev["question"],
                "Base In/Out": f"{br['input_tokens']} / {br['output_tokens']}",
                "Opt In/Out": f"{orr['input_tokens']} / {orr['output_tokens']}",
                "Base Lat (s)": br["latency_s"],
                "Opt Lat (s)": orr["latency_s"],
                "Base Judge": f"{be['total_score']}/8 ({be['verdict']})",
                "Opt Judge": f"{oe['total_score']}/8 ({oe['verdict']})",
            }
        )
    st.dataframe(pd.DataFrame(table_rows), hide_index=True, width="stretch", height=420)

    selected_id = st.selectbox(
        "Inspect a question's full Baseline vs. Optimized answers and Judge rationale",
        options=[ev["id"] for ev in evals],
        format_func=lambda qid: evals[qid - 1]["question"],
    )
    ev = evals[selected_id - 1]
    br = base_rows[selected_id - 1]
    orr = opt_rows[selected_id - 1]
    c_left, c_right = st.columns(2)
    with c_left:
        st.markdown(
            f'<div class="card"><div class="k">Baseline Answer · {ev["baseline_eval"]["total_score"]}/8 '
            f'({esc(ev["baseline_eval"]["verdict"])})</div>'
            f'<div class="v" style="margin-top:6px">{esc(ev["baseline_answer"])}</div>'
            f'<div class="kpi-hint" style="margin-top:8px">In: {br["input_tokens"]} · Out: {br["output_tokens"]} · {br["latency_s"]}s</div>'
            f'<div class="kpi-hint">Judge: {esc(ev["baseline_eval"]["rationale"])}</div></div>',
            unsafe_allow_html=True,
        )
    with c_right:
        st.markdown(
            f'<div class="card"><div class="k">Optimized Answer · {ev["optimized_eval"]["total_score"]}/8 '
            f'({esc(ev["optimized_eval"]["verdict"])})</div>'
            f'<div class="v" style="margin-top:6px">{esc(ev["optimized_answer"])}</div>'
            f'<div class="kpi-hint" style="margin-top:8px">In: {orr["input_tokens"]} · Out: {orr["output_tokens"]} · {orr["latency_s"]}s</div>'
            f'<div class="kpi-hint">Judge: {esc(ev["optimized_eval"]["rationale"])}</div></div>',
            unsafe_allow_html=True,
        )

    # Judge API cost separately
    jcost = judge.get("judge_api_cost", {})
    with st.expander("LLM-as-a-Judge Evaluation Cost (Reported Separately from Chatbot Inference)"):
        st.markdown(
            f"- **Judge Model:** `{judge.get('judge_model', 'gemini-4-hydrogen')}` (single batch call, `{jcost.get('latency_s', 179.31)}s`)\n"
            f"- **Tokens:** `{jcost.get('input_tokens', 4818):,}` input · `{jcost.get('output_tokens', 3586):,}` output · "
            f"`{jcost.get('thinking_tokens', 2512):,}` thinking (`{jcost.get('billed_output_tokens', 6098):,}` billed output)\n"
            f"- **Total One-Time Judge Cost:** **${jcost.get('total_cost_usd', 0.052962):.6f}** (**₹{jcost.get('total_cost_inr', 4.90):.2f}** @ ₹92.50/USD)"
        )


def render_experiments_tab() -> None:
    render_section("Experiments & Analysis", "All recorded Part B retrieval & ablation studies")
    st.caption(
        "Experiments marked Rejected or Exploratory are documented here for transparency and were NOT deployed as production behavior."
    )

    # 1. Unigram vs Bigram
    with st.expander("1. Retrieval Inspection: Unigram (1, 1) vs. Bigram (1, 2) — Retained Unigram", expanded=True):
        st.markdown(
            "Inspected top-3 KB matches across all 15 questions. Switching to `ngram_range=(1, 2)` lowered cosine "
            "similarity scores across all queries and caused a **critical medical-safety regression** on Q3 (pregnancy), "
            "pushing `kb-003` (`health-safety`) out of the top 3. **Unigram `(1, 1)` was retained.**"
        )
        st.dataframe(pd.DataFrame(UNIGRAM_VS_BIGRAM_HIGHLIGHTS), hide_index=True, width="stretch")

    # 2. Query Expansion
    with st.expander("2. Query Expansion (QUERY_SYNONYMS) — Retained", expanded=True):
        st.markdown(
            "Added lightweight domain and Hinglish synonyms in `part-b/optimized.py` without modifying KB files. "
            "This fixed vocabulary mismatches for medical safety (Q3, Q11), delayed order lookup (Q13), "
            "Hinglish shelf-life (Q14), and removed the unnecessary `kb-011` match on Q6."
        )
        st.dataframe(pd.DataFrame(QUERY_EXPANSION_RESULTS), hide_index=True, width="stretch")

    # 3. TOP_K Ablation
    with st.expander("3. Top-K Comparison (K=1, K=2, K=3) — Retained K=3", expanded=True):
        st.markdown(
            "Evaluated `TOP_K = 1, 2, 3` with query expansion across all 15 questions. "
            "`K=1` achieved **11/15** fact coverage, `K=2` achieved **13/15**, and **`K=3` achieved 15/15** "
            "(smallest K preserving all required facts)."
        )
        st.dataframe(pd.DataFrame(TOP_K_ABLATION), hide_index=True, width="stretch")

    # 4. Sentence-level retrieval
    with st.expander("4. Sentence-Level Retrieval Exploration — Rejected (Complete KB Entries Retained)", expanded=False):
        st.markdown(
            "Tested selecting only top sentences from retrieved KB entries to cut tokens further. "
            "**Rejected** because both `max_sents=1` (**8/15** facts) and `max_sents=2` (**10/15** facts) "
            "dropped critical medical-safety (`consult their doctor`), refund (`within 48 hours`), and pricing facts."
        )
        st.dataframe(pd.DataFrame(SENTENCE_LEVEL_RESULTS), hide_index=True, width="stretch")

    # 5. Duplicate content reduction
    with st.expander("5. Duplicate-Content Reduction Exploration — Exploratory Only", expanded=False):
        st.markdown(
            "Tested sentence-level TF-IDF cosine deduplication (`sim_threshold = 0.55`) across top-3 retrieved entries. "
            "Removed genuine redundancies in 4 of 15 queries (reducing avg estimated context tokens from `193.5` → `183.6–184.5`, "
            "with **15/15** required facts preserved). Recorded as an exploratory finding without modifying `part-b/optimized.py`."
        )
        st.dataframe(pd.DataFrame(DUPLICATE_REDUCTION_RESULTS), hide_index=True, width="stretch")


def render_kb_and_dataset_tab() -> None:
    kb_records = load_kb_structured()
    eval_data = load_eval_dataset()

    render_section("Knowledge Base (15 Entries)", "part-b/kb/kb-001.txt – kb-015.txt")
    filter_text = st.text_input("Filter KB entries by keyword or topic", placeholder="e.g., caffeine, storage, medical")
    filtered_kb = [
        r
        for r in kb_records
        if not filter_text.strip()
        or filter_text.lower() in r["raw"].lower()
        or filter_text.lower() in r["origin"].lower()
    ]
    st.caption(f"Showing {len(filtered_kb)} of {len(kb_records)} entries (kb-001..kb-005 = Original 5; kb-006..kb-015 = Expanded 10)")
    st.dataframe(
        pd.DataFrame(
            [
                {"ID": r["id"], "Origin": r["origin"], "Topic": r["topic"], "Content": r["text"]}
                for r in filtered_kb
            ]
        ),
        hide_index=True,
        width="stretch",
        height=380,
    )

    render_section("Evaluation Questions & Expected Checklists (15 Questions)", "part-b/eval/questions.txt & expected.md")
    st.dataframe(
        pd.DataFrame(
            [{"#": d["id"], "Question": d["question"], "Expected Checklist": d["expected"]} for d in eval_data]
        ),
        hide_index=True,
        width="stretch",
        height=420,
    )


def render_ai_history_tab() -> None:
    render_section("AI Development History", "Chronological summary from ai-logs/01–12 & claude-online-part-c.md")
    for item in AI_DEV_TIMELINE:
        st.markdown(
            f'<div class="card">'
            f'<span class="badge b-crema">{esc(item["phase"])}</span>'
            f'<div class="v" style="margin-top:6px"><strong>Work:</strong> {esc(item["summary"])}</div>'
            f'<div class="kpi-hint" style="margin-top:4px"><strong>Problem Discovered:</strong> {esc(item["issue"])}</div>'
            f'<div class="kpi-hint" style="margin-top:2px"><strong>Final Decision:</strong> {esc(item["decision"])}</div>'
            f"</div>",
            unsafe_allow_html=True,
        )


def render_part_b() -> None:
    """Render the complete Part B: Brew Buddy AI section."""
    render_hero(
        "Brew Buddy AI Assistant",
        "Customer assistant powered by Gemini & Scikit-learn TF-IDF retrieval — live demo, evaluation, and ablations.",
        icon="🤖",
    )
    tabs = st.tabs(
        [
            "💬 Live Chatbot",
            "📊 Evaluation & Results",
            "🧪 Experiments & Analysis",
            "📚 Knowledge Base & Dataset",
            "📜 AI Dev History",
        ]
    )
    with tabs[0]:
        render_chatbot_tab()
    with tabs[1]:
        render_evaluation_tab()
    with tabs[2]:
        render_experiments_tab()
    with tabs[3]:
        render_kb_and_dataset_tab()
    with tabs[4]:
        render_ai_history_tab()
