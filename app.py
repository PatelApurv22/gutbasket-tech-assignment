"""Daily Brew Unified Demo Application (Part B + Part C).

Run with:
    streamlit run app.py
"""

from __future__ import annotations

import streamlit as st

st.set_page_config(
    page_title="Daily Brew | AI & Support Hub",
    page_icon="☕",
    layout="wide",
    initial_sidebar_state="expanded",
)

from ui.part_b_data import is_gemini_configured  # noqa: E402
from ui.part_b_view import render_part_b  # noqa: E402
from ui.part_c_view import get_part_c_connection, render_part_c  # noqa: E402
from ui.theme import esc, inject_theme  # noqa: E402

inject_theme()


def render_sidebar() -> str:
    """Render the Daily Brew sidebar navigation and live system status."""
    with st.sidebar:
        st.markdown(
            '<div style="padding:4px 0 10px 0">'
            '<div style="font-size:1.55rem;font-weight:700;color:#f7e3c8">☕ Daily Brew</div>'
            '<div style="font-size:0.82rem;color:#b39f8d">Gutbasket Tech Intern Assignment</div>'
            "</div>",
            unsafe_allow_html=True,
        )
        st.divider()

        section = st.radio(
            "Navigation",
            [
                "Part B · Brew Buddy AI",
                "Part C · Order & Support Desk",
            ],
            label_visibility="collapsed",
        )

        st.divider()
        st.caption("System Status")
        gemini_ok, gemini_info = is_gemini_configured()
        if gemini_ok:
            st.markdown(
                f'<span class="badge b-good">Gemini Ready</span> '
                f'<span class="kpi-hint"><code>{esc(gemini_info)}</code></span>',
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                f'<span class="badge b-flag">Gemini Offline</span> '
                f'<span class="kpi-hint">{esc(gemini_info)}</span>',
                unsafe_allow_html=True,
            )

        try:
            conn = get_part_c_connection()
            total_orders = conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0]
            open_tickets = conn.execute(
                "SELECT COUNT(*) FROM tickets WHERE LOWER(status) = 'open'"
            ).fetchone()[0]
            st.markdown(
                f'<div style="margin-top:8px">'
                f'<span class="badge b-delivered">SQLite Ready</span> '
                f'<span class="kpi-hint">{int(total_orders):,} orders · {int(open_tickets)} open tickets</span>'
                f"</div>",
                unsafe_allow_html=True,
            )
        except Exception as exc:
            st.markdown(
                f'<div style="margin-top:8px"><span class="badge b-flag">DB Error</span> '
                f'<span class="kpi-hint">{esc(exc)}</span></div>',
                unsafe_allow_html=True,
            )

        st.divider()
        st.caption("Run command: `streamlit run app.py`")
    return section


def main() -> None:
    section = render_sidebar()
    if section.startswith("Part B"):
        render_part_b()
    else:
        render_part_c()


if __name__ == "__main__":
    main()
