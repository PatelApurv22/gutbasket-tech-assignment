"""Part C (Order Management & Support Desk) Streamlit view reusing part-c/database.py."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any, Iterable

import altair as alt
import pandas as pd
import streamlit as st

from ui.theme import esc, render_hero, render_kpi_row, render_section, status_badge

ROOT_DIR = Path(__file__).resolve().parent.parent
PART_C_DIR = ROOT_DIR / "part-c"

if str(PART_C_DIR) not in sys.path:
    sys.path.insert(0, str(PART_C_DIR))

from database import (  # noqa: E402
    ensure_db_populated,
    filter_orders,
    get_dashboard_stats,
    get_open_ticket_counts,
    group_open_tickets_by_customer,
    is_delayed_shipment,
    order_age_days,
    search_customer_orders_with_match,
    send_ticket_reply,
)

_STATUS_CSS = {
    "packed": "color:#60a5fa;font-weight:600",
    "shipped": "color:#fbbf24;font-weight:600",
    "delivered": "color:#34d399;font-weight:600",
    "returned": "color:#f87171;font-weight:600",
}


@st.cache_resource(show_spinner="Preparing SQLite database...")
def get_part_c_connection():
    """Initialize and return the shared Part C SQLite connection."""
    return ensure_db_populated()


def _to_df(data: Any) -> pd.DataFrame:
    if data is None:
        return pd.DataFrame()
    if isinstance(data, pd.DataFrame):
        return data.copy()
    return pd.DataFrame(list(data))


def _first_name(name: Any) -> str:
    parts = str(name or "").split()
    return parts[0] if parts else "there"


def _suggested_reply(order: dict | None, customer_name: Any) -> str:
    """Status-based reply template (packed / shipped / delivered / returned)."""
    name = _first_name(customer_name)
    sign = "\n\nWarm regards,\nTeam Daily Brew ☕"
    if not order:
        return (
            f"Hi {name}, thanks for reaching out. We couldn't find a recent order "
            "on this number. Could you share your Order ID so we can help right away?"
            + sign
        )
    oid = order.get("order_id", "")
    courier = order.get("courier") or "our courier partner"
    awb = order.get("awb") or "not yet assigned"
    status = str(order.get("status", "")).lower()

    if status == "packed":
        body = (
            f"your order {oid} is packed and ready, waiting for pickup by {courier}. "
            "It will ship shortly and we'll share tracking details as soon as it does."
        )
    elif status == "shipped":
        if is_delayed_shipment(order):
            age = order_age_days(order)
            body = (
                f"we're sorry your order {oid} is taking longer than expected. It "
                f"shipped {age} days ago with {courier} (AWB {awb}). We've escalated "
                "this with the courier and will update you within 24 hours."
            )
        else:
            body = (
                f"your order {oid} is on its way with {courier} (AWB {awb}). "
                "You can track it with that AWB number and it should reach you soon."
            )
    elif status == "delivered":
        body = (
            f"our records show order {oid} was delivered via {courier} (AWB {awb}). "
            "If you haven't received it, please check with your building reception "
            "or neighbours and reply here. We'll investigate immediately."
        )
    elif status == "returned":
        body = (
            f"we've received the return for order {oid}. Your refund or replacement "
            "will be processed within 5-7 business days. Let us know which you'd prefer."
        )
    else:
        body = f"we're looking into order {oid} (status: {status or 'unknown'}) and will update you shortly."
    return f"Hi {name}, {body}" + sign


def _clear_controls() -> None:
    st.session_state["pc_query"] = ""
    st.session_state["pc_delayed_only"] = False
    st.session_state["pc_multi_only"] = False


def _load_orders(conn, query: str, delayed: bool, multi: bool) -> pd.DataFrame:
    filtering = delayed or multi
    if query:
        search_result = search_customer_orders_with_match(conn, query)
        df = _to_df(search_result.get("orders", []))
        if not df.empty and search_result.get("matched_order_id"):
            df["is_match"] = df["order_id"].astype(str).eq(str(search_result["matched_order_id"]))
        if filtering and not df.empty:
            allowed = _to_df(filter_orders(conn, delayed, multi))
            ids = set(allowed["order_id"]) if "order_id" in allowed else set()
            df = df[df["order_id"].isin(ids)]
        return df
    return _to_df(filter_orders(conn, delayed, multi))


def _enrich_orders(df: pd.DataFrame, counts: dict[str, int]) -> pd.DataFrame:
    if df.empty:
        return df
    df = df.copy()
    df["customer_phone"] = df["customer_phone"].astype(str)
    df["_dt"] = pd.to_datetime(df["created_at"], errors="coerce")
    df = df.sort_values("_dt", ascending=False, na_position="last").reset_index(drop=True)
    records = df.to_dict("records")
    df["age_days"] = [order_age_days(r) for r in records]
    df["delayed"] = [bool(is_delayed_shipment(r)) for r in records]
    df["open_tickets"] = df["customer_phone"].map(lambda p: int(counts.get(p, 0)))
    if "is_match" not in df:
        df["is_match"] = False
    return df


def _render_orders_table(df: pd.DataFrame, query: str, delayed: bool, multi: bool) -> None:
    active = [n for n, on in (("Delayed", delayed), ("Multiple open tickets", multi)) if on]
    scope = []
    if query:
        scope.append(f'search "{query}"')
    if active:
        scope.append(" OR ".join(active))
    meta = f"{len(df):,} orders · " + (" · ".join(scope) if scope else "all orders, newest first")
    render_section("Orders", meta)

    if df.empty:
        st.info("No orders match the current search and filters.")
        return

    def alerts(row: pd.Series) -> str:
        tags = []
        if row["is_match"]:
            tags.append("🔎 Match")
        if row["delayed"]:
            tags.append("⏱ Delayed")
        if row["open_tickets"] > 1:
            tags.append("🎫 Multi-ticket")
        return "  ".join(tags)

    view = pd.DataFrame(
        {
            "Order ID": df["order_id"],
            "Customer": df["customer_name"],
            "Phone": df["customer_phone"],
            "Placed": df["_dt"],
            "Age (days)": df["age_days"],
            "Status": df["status"].astype(str).str.lower(),
            "Alerts": df.apply(alerts, axis=1),
            "Courier": df["courier"],
            "AWB": df["awb"],
            "Items": df["items"],
            "Total": pd.to_numeric(df["total"], errors="coerce"),
            "Open tickets": df["open_tickets"],
        }
    )
    data: Any = view
    try:
        data = view.style.map(lambda v: _STATUS_CSS.get(v, ""), subset=["Status"])
    except Exception:
        pass

    st.dataframe(
        data,
        hide_index=True,
        width="stretch",
        height=440,
        column_config={
            "Placed": st.column_config.DatetimeColumn(format="DD MMM YYYY, HH:mm"),
            "Total": st.column_config.NumberColumn(format="₹%.2f"),
            "Age (days)": st.column_config.NumberColumn(format="%d"),
            "Open tickets": st.column_config.NumberColumn(format="%d"),
            "Alerts": st.column_config.TextColumn(width="medium"),
        },
    )
    st.download_button(
        "Download these orders (CSV)",
        view.to_csv(index=False).encode("utf-8"),
        file_name="daily_brew_orders_view.csv",
        mime="text/csv",
    )


def _order_card_html(order: dict | None) -> str:
    if not order:
        return (
            '<div class="card"><span class="k">Latest order</span>'
            '<div class="v">No orders found for this customer.</div></div>'
        )
    flag = '<span class="badge b-flag">Delayed</span>' if is_delayed_shipment(order) else ""
    cells = [
        ("Order", order.get("order_id")),
        ("Placed", f"{order_age_days(order)} days ago"),
        ("Courier", order.get("courier") or "-"),
        ("AWB", order.get("awb") or "-"),
        ("Pincode", order.get("pincode") or "-"),
        ("Total", f"₹{float(order.get('total') or 0):,.2f}"),
    ]
    grid = "".join(
        f'<div><div class="k">{esc(k)}</div><div class="v">{esc(v)}</div></div>' for k, v in cells
    )
    return (
        '<div class="card"><span class="k">Latest order</span> '
        f'{status_badge(order.get("status"))}{flag}'
        f'<div class="v" style="margin-top:6px">{esc(order.get("items"))}</div>'
        f'<div class="grid">{grid}</div></div>'
    )


def _render_ticket(conn, ticket: dict, customer_name: Any) -> None:
    tid = ticket["ticket_id"]
    order = ticket.get("latest_order")
    st.markdown(
        f'**Ticket #{esc(tid)}** &nbsp; <span class="badge b-other">{esc(ticket.get("channel"))}</span>'
        f'<span class="kpi-hint">{esc(ticket.get("created_at"))}</span>'
        f'<div class="msg">{esc(ticket.get("message"))}</div>',
        unsafe_allow_html=True,
    )
    st.markdown(_order_card_html(order), unsafe_allow_html=True)

    with st.form(key=f"pc_form_{tid}", border=True):
        reply = st.text_area(
            "Reply (editable)",
            value=_suggested_reply(order, customer_name),
            height=165,
            key=f"pc_reply_{tid}",
        )
        b1, b2, _ = st.columns([1, 1.2, 3])
        send = b1.form_submit_button("Send reply", width="stretch")
        resolve = b2.form_submit_button("Send & resolve", type="primary", width="stretch")

    if st.session_state.get("pc_sent", set()) & {tid}:
        st.caption("✓ Reply sent. Ticket is still open.")

    if send or resolve:
        if not reply.strip():
            st.warning("Reply is empty. Write a message before sending.")
            return
        try:
            ok = send_ticket_reply(conn, tid, reply.strip(), mark_resolved=bool(resolve))
        except Exception as exc:
            st.error(f"Could not send reply: {exc}")
            return
        if ok is False:
            st.error("The reply could not be saved.")
            return
        if resolve:
            st.session_state["pc_flash"] = f"Ticket #{tid} replied and resolved."
        else:
            st.session_state.setdefault("pc_sent", set()).add(tid)
            st.session_state["pc_flash"] = f"Reply sent for ticket #{tid}."
        st.rerun()


def _render_tickets(conn, visible_phones: Iterable[str] | None) -> None:
    groups = list(group_open_tickets_by_customer(conn) or [])
    if visible_phones is not None:
        keep = {str(p) for p in visible_phones}
        groups = [g for g in groups if str(g["customer_phone"]) in keep]
    groups.sort(key=lambda g: (-int(g.get("open_count", 0)), str(g.get("customer_name", ""))))

    total = sum(len(g["tickets"]) for g in groups)
    scoped = "for customers in view" if visible_phones is not None else "across all customers"
    render_section("Open tickets by customer", f"{total} tickets · {len(groups)} customers · {scoped}")

    if not groups:
        st.success("No open tickets here. Nice work! 🎉")
        return

    expand_all = visible_phones is not None and len(groups) <= 3
    for g in groups:
        n = len(g["tickets"])
        flag = "  🎫 MULTIPLE" if n > 1 else ""
        label = f"👤 {g.get('customer_name', 'Customer')} · {g['customer_phone']} · {n} open{flag}"
        with st.expander(label, expanded=expand_all or n > 1):
            if n > 1:
                st.markdown(
                    '<span class="badge b-multi">Repeat contact: more than one open ticket</span>',
                    unsafe_allow_html=True,
                )
            for ticket in g["tickets"]:
                _render_ticket(conn, ticket, g.get("customer_name"))
                if ticket is not g["tickets"][-1]:
                    st.divider()


def _render_dashboard_tab(conn) -> None:
    flash = st.session_state.pop("pc_flash", None)
    if flash:
        st.toast(flash, icon="✅")

    stats = get_dashboard_stats(conn) or {}
    render_kpi_row(
        [
            ("Total orders", f"{int(stats.get('total_orders', 0)):,}", "All time (4 starter + 996 generated)", ""),
            ("Delayed shipments", f"{int(stats.get('delayed_shipments', 0)):,}", "Shipped > 7 days, not delivered", "bad"),
            ("Open tickets", f"{int(stats.get('open_tickets', 0)):,}", "Awaiting a support reply", "warn"),
            ("Repeat complainers", f"{int(stats.get('repeat_customers', 0)):,}", "Customers with 2+ open tickets", "warn"),
        ]
    )

    st.markdown("<div style='height:0.9rem'></div>", unsafe_allow_html=True)
    with st.container(border=True):
        c1, c2, c3, c4 = st.columns([3, 1.4, 1.6, 0.8], vertical_alignment="bottom")
        query = c1.text_input(
            "Search",
            key="pc_query",
            placeholder="Phone number (e.g. 9876500011), Order ID (DB10231), or AWB (DL883201)",
            help="Matches customer phone, Order ID, or AWB and shows full customer order history newest-first.",
        )
        delayed = c2.toggle("Delayed shipments (>7d)", key="pc_delayed_only")
        multi = c3.toggle("Multiple open tickets", key="pc_multi_only")
        c4.button("Clear", on_click=_clear_controls, width="stretch")
        st.caption("Filters combine with OR: an order shows if it meets any selected filter.")

    counts = {str(k): int(v) for k, v in (get_open_ticket_counts(conn) or {}).items()}
    orders = _enrich_orders(_load_orders(conn, query.strip(), bool(delayed), bool(multi)), counts)
    _render_orders_table(orders, query.strip(), bool(delayed), bool(multi))

    narrowed = bool(query.strip() or delayed or multi)
    phones = orders["customer_phone"].unique().tolist() if narrowed and not orders.empty else None
    if narrowed and orders.empty:
        phones = []
    _render_tickets(conn, phones)


def _render_architecture_tab(conn) -> None:
    render_section("Live Order Status Distribution", "Queried directly from part-c/data/support.db")
    status_rows = conn.execute(
        "SELECT LOWER(status) AS status, COUNT(*) AS count FROM orders GROUP BY LOWER(status) ORDER BY count DESC"
    ).fetchall()
    status_df = pd.DataFrame([dict(r) for r in status_rows])
    if not status_df.empty:
        c1, c2 = st.columns([1.4, 1])
        with c1:
            chart = (
                alt.Chart(status_df)
                .mark_bar(cornerRadiusTopLeft=5, cornerRadiusTopRight=5)
                .encode(
                    x=alt.X("status:N", title="Order Status", sort="-y"),
                    y=alt.Y("count:Q", title="Orders"),
                    color=alt.Color(
                        "status:N",
                        scale=alt.Scale(
                            domain=["delivered", "shipped", "packed", "returned"],
                            range=["#34d399", "#fbbf24", "#60a5fa", "#f87171"],
                        ),
                        legend=None,
                    ),
                    tooltip=["status", "count"],
                )
                .properties(height=260, title="1,000 Orders by Status")
                .configure(background="transparent")
                .configure_axis(labelColor="#b39f8d", titleColor="#e6b17a", gridColor="#2c2119")
                .configure_title(color="#e6b17a")
            )
            st.altair_chart(chart, width="stretch")
        with c2:
            st.dataframe(status_df, hide_index=True, width="stretch")

    render_section("Starter Records Preserved", "part-c/orders.csv & part-c/tickets.csv")
    s1, s2 = st.columns(2)
    with s1:
        st.caption("4 Original Starter Orders (DB10231–DB10234)")
        starter_orders = conn.execute(
            "SELECT order_id, customer_name, customer_phone, status, courier, awb, total "
            "FROM orders WHERE order_id IN ('DB10231','DB10232','DB10233','DB10234') ORDER BY order_id"
        ).fetchall()
        st.dataframe(pd.DataFrame([dict(r) for r in starter_orders]), hide_index=True, width="stretch")
    with s2:
        st.caption("2 Original Starter Tickets (T501–T502)")
        starter_tickets = conn.execute(
            "SELECT ticket_id, customer_phone, channel, status, message "
            "FROM tickets WHERE ticket_id IN ('T501','T502') ORDER BY ticket_id"
        ).fetchall()
        st.dataframe(pd.DataFrame([dict(r) for r in starter_tickets]), hide_index=True, width="stretch")

    render_section("SQLite Schema & 100k-Order Indexing", "part-c/database.py")
    idx_df = pd.DataFrame(
        [
            {"Index / Key": "orders(order_id) PRIMARY KEY", "Purpose": "O(log N) Order ID lookup (~17 comparisons at 100k rows)"},
            {"Index / Key": "idx_orders_awb ON orders(awb)", "Purpose": "O(log N) AWB tracking number lookup"},
            {"Index / Key": "idx_orders_phone_created ON orders(customer_phone, created_at DESC)", "Purpose": "Locates customer orders and returns newest-first without extra sorting"},
            {"Index / Key": "idx_orders_status_created ON orders(status, created_at)", "Purpose": "Fast >7-day delayed shipment scan"},
            {"Index / Key": "idx_tickets_phone_status ON tickets(customer_phone, status)", "Purpose": "Fast GROUP BY for repeat open-ticket detection"},
            {"Index / Key": "idx_tickets_status_created ON tickets(status, created_at DESC)", "Purpose": "Fast open ticket queue ordering"},
        ]
    )
    st.dataframe(idx_df, hide_index=True, width="stretch")

    render_section("Automated Test Suite", "part-c/tests/test_part_c.py (9 tests)")
    st.markdown(
        "- `test_starter_records_preserved_in_workspace_csvs` · `test_data_generator_creates_1000_orders_without_overwriting_starters`\n"
        "- `test_sqlite_indexes_and_csv_import` · `test_search_by_phone_order_id_and_awb_newest_first`\n"
        "- `test_delayed_shipment_flagging` · `test_repeat_open_tickets_and_suggested_replies`\n"
        "- `test_send_ticket_reply_persists_and_resolves` · `test_group_open_tickets_by_customer` · `test_filter_orders_delayed_and_repeat_with_or_logic`"
    )


def render_part_c() -> None:
    """Render the complete Part C: Order Management & Support Desk section."""
    render_hero(
        "Daily Brew Support Desk",
        "Search orders by phone, Order ID, or AWB; spot delayed shipments; and resolve customer tickets.",
        icon="📦",
    )
    try:
        conn = get_part_c_connection()
    except Exception as exc:
        st.error(f"Could not initialise Part C SQLite database: {exc}")
        return

    tabs = st.tabs(["🛠️ Support Dashboard", "🗄️ Schema, Indexes & Starter Data"])
    with tabs[0]:
        _render_dashboard_tab(conn)
    with tabs[1]:
        _render_architecture_tab(conn)
