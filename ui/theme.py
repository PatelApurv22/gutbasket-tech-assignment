"""Shared coffee-inspired dark theme, styling, and HTML helpers for Daily Brew."""

from __future__ import annotations

import html
from typing import Any

import streamlit as st

COFFEE_CSS = """
<style>
:root {
  --bg: #0c0907;
  --bg-grad: #1c130d;
  --panel: #16100c;
  --panel2: #1e1610;
  --line: #34261c;
  --text: #f3ece4;
  --muted: #b39f8d;
  --accent: #d4a373;
  --accent-bright: #f5a524;
  --crema: #e6b17a;
  --green: #34d399;
  --blue: #60a5fa;
  --red: #f87171;
  --amber: #fbbf24;
  --purple: #c084fc;
}

.stApp {
  background: radial-gradient(1200px 620px at 12% -8%, #281910 0%, var(--bg) 58%);
  color: var(--text);
}

[data-testid="stHeader"] {
  background: transparent;
}

section[data-testid="stSidebar"] {
  background: linear-gradient(180deg, #150f0b 0%, #0e0a07 100%);
  border-right: 1px solid var(--line);
}

.block-container {
  padding-top: 1.6rem;
  padding-bottom: 3.5rem;
  max-width: 1420px;
}

h1, h2, h3, h4, p, label, span, div {
  color: inherit;
}

/* Hero Banner */
.db-hero {
  display: flex;
  align-items: center;
  gap: 14px;
  margin-bottom: 0.25rem;
}

.db-hero .db-logo {
  font-size: 2.1rem;
  line-height: 1;
}

.db-hero h1 {
  margin: 0;
  font-size: 1.8rem;
  font-weight: 700;
  letter-spacing: -0.02em;
  background: linear-gradient(135deg, #f7e3c8 0%, #d4a373 55%, #f5a524 100%);
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
}

.db-sub {
  color: var(--muted);
  margin: 0 0 1.2rem 0;
  font-size: 0.95rem;
}

/* KPI Cards */
.kpi {
  background: linear-gradient(180deg, var(--panel2) 0%, var(--panel) 100%);
  border: 1px solid var(--line);
  border-radius: 14px;
  padding: 15px 18px;
  height: 100%;
  position: relative;
  overflow: hidden;
}

.kpi:before {
  content: "";
  position: absolute;
  left: 0;
  top: 0;
  bottom: 0;
  width: 3px;
  background: var(--accent-bright);
}

.kpi.ok:before { background: var(--green); }
.kpi.warn:before { background: var(--amber); }
.kpi.bad:before { background: var(--red); }
.kpi.info:before { background: var(--blue); }

.kpi-label {
  color: var(--muted);
  font-size: 0.75rem;
  text-transform: uppercase;
  letter-spacing: 0.08em;
}

.kpi-value {
  font-size: 1.85rem;
  font-weight: 700;
  line-height: 1.2;
  margin-top: 4px;
  color: var(--text);
}

.kpi-hint {
  color: var(--muted);
  font-size: 0.79rem;
  margin-top: 3px;
}

/* Section Headers */
.section {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  margin: 1.7rem 0 0.7rem 0;
  border-bottom: 1px solid var(--line);
  padding-bottom: 0.45rem;
}

.section h2, .section h3 {
  margin: 0;
  font-size: 1.18rem;
  color: var(--crema);
}

.section .meta {
  color: var(--muted);
  font-size: 0.84rem;
}

/* Badges */
.badge {
  display: inline-block;
  padding: 2px 10px;
  border-radius: 999px;
  font-size: 0.73rem;
  font-weight: 600;
  border: 1px solid transparent;
  margin-right: 6px;
}

.b-packed { background: #1e3a5f33; color: var(--blue); border-color: #1e3a5f; }
.b-shipped { background: #4a350033; color: var(--amber); border-color: #5c4300; }
.b-delivered { background: #06402b33; color: var(--green); border-color: #0b5a3c; }
.b-returned { background: #4c1d1d33; color: var(--red); border-color: #6b2626; }
.b-other { background: #2c2119; color: var(--muted); border-color: var(--line); }
.b-flag { background: #5c1f1f55; color: #fca5a5; border-color: #7f2a2a; }
.b-multi { background: #4a1d6b44; color: #d8b4fe; border-color: #5b2a85; }
.b-good { background: #06402b44; color: var(--green); border-color: #0b5a3c; }
.b-partial { background: #4a350044; color: var(--amber); border-color: #6b4e00; }
.b-rejected { background: #4c1d1d44; color: #fca5a5; border-color: #7f2a2a; }
.b-crema { background: #3b2818; color: var(--crema); border-color: #5c3e26; }

/* Cards & Messages */
.card {
  background: var(--panel2);
  border: 1px solid var(--line);
  border-radius: 12px;
  padding: 12px 15px;
  margin: 0.35rem 0 0.65rem 0;
}

.card .k {
  color: var(--muted);
  font-size: 0.72rem;
  text-transform: uppercase;
  letter-spacing: 0.07em;
}

.card .v {
  font-size: 0.92rem;
}

.grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 10px 18px;
  margin-top: 8px;
}

.msg {
  border-left: 3px solid var(--accent-bright);
  padding: 8px 12px;
  background: #ffffff08;
  border-radius: 0 8px 8px 0;
  margin: 0.4rem 0 0.6rem 0;
}

.callout {
  background: linear-gradient(90deg, #2b1d12 0%, #1b130d 100%);
  border: 1px solid #5c3e26;
  border-left: 4px solid var(--accent-bright);
  border-radius: 10px;
  padding: 12px 16px;
  margin: 0.8rem 0 1rem 0;
  font-size: 0.93rem;
}

/* Inputs, Expanders, Forms, Tabs */
div[data-baseweb="input"] > div,
div[data-baseweb="textarea"] > div,
div[data-baseweb="select"] > div {
  background: var(--panel) !important;
  border-color: var(--line) !important;
}

textarea, input {
  color: var(--text) !important;
}

[data-testid="stExpander"] {
  background: var(--panel);
  border: 1px solid var(--line) !important;
  border-radius: 14px;
}

[data-testid="stForm"] {
  border: 1px solid var(--line);
  background: #120c08;
  border-radius: 12px;
}

.stButton > button, .stFormSubmitButton > button {
  border-radius: 10px;
  border: 1px solid var(--line);
}

button[data-baseweb="tab"] {
  color: var(--muted) !important;
  font-weight: 500;
}

button[data-baseweb="tab"][aria-selected="true"] {
  color: var(--crema) !important;
  border-bottom-color: var(--accent-bright) !important;
}

@media (max-width: 640px) {
  .kpi-value { font-size: 1.45rem; }
  .db-hero h1 { font-size: 1.35rem; }
}
</style>
"""


def inject_theme() -> None:
    """Inject the unified Daily Brew coffee-inspired dark CSS."""
    st.markdown(COFFEE_CSS, unsafe_allow_html=True)


def esc(value: Any) -> str:
    """HTML-escape any value safely for markdown injection."""
    return html.escape("" if value is None else str(value))


def render_hero(title: str, subtitle: str, icon: str = "☕") -> None:
    """Render a consistent Daily Brew section hero header."""
    st.markdown(
        f'<div class="db-hero"><span class="db-logo">{esc(icon)}</span>'
        f"<h1>{esc(title)}</h1></div>"
        f'<p class="db-sub">{esc(subtitle)}</p>',
        unsafe_allow_html=True,
    )


def render_section(title: str, meta: str = "") -> None:
    """Render a consistent section header with optional right-aligned metadata."""
    meta_html = f'<span class="meta">{esc(meta)}</span>' if meta else ""
    st.markdown(
        f'<div class="section"><h3>{esc(title)}</h3>{meta_html}</div>',
        unsafe_allow_html=True,
    )


def render_kpi_row(cards: list[tuple[str, str, str, str]]) -> None:
    """Render a row of KPI cards: (label, formatted_value, hint, tone)."""
    cols = st.columns(len(cards))
    for col, (label, value, hint, tone) in zip(cols, cards):
        col.markdown(
            f'<div class="kpi {esc(tone)}">'
            f'<div class="kpi-label">{esc(label)}</div>'
            f'<div class="kpi-value">{esc(value)}</div>'
            f'<div class="kpi-hint">{esc(hint)}</div>'
            f"</div>",
            unsafe_allow_html=True,
        )


def status_badge(status: Any) -> str:
    """Return an HTML status pill badge for an order status."""
    s = str(status or "unknown").lower()
    cls = f"b-{s}" if s in {"packed", "shipped", "delivered", "returned"} else "b-other"
    return f'<span class="badge {cls}">{esc(s.title())}</span>'
