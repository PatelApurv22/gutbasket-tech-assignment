"""Daily Brew - Support & Order Dashboard (Part C).

Run with:  streamlit run part-c/app.py

======================================================================
EXPECTED `database.py` CONTRACT (this file only consumes these)
======================================================================
Orders are dicts / DataFrame rows with the keys:
    order_id, customer_phone, customer_name, created_at, status,
    courier, awb, pincode, items, total
Tickets are dicts with the keys:
    ticket_id, customer_phone, created_at, channel, message, status

    ensure_db_populated() -> None
        Creates tables + indexes and seeds ~1,000 orders (keeping the 4
        starter orders and 2 starter tickets) if the DB is empty.
        Must be idempotent.

    get_dashboard_stats(conn) -> dict
        Keys used: total_orders, delayed_shipments, open_tickets,
        multi_ticket_customers   (missing keys are shown as 0).

    search_customer_orders_with_match(conn, query: str) -> dict
        Matches `query` against customer phone, order_id or awb and
        returns ALL orders of the matching customer(s), with an extra
        boolean column `is_match` marking rows that matched directly.
        Empty DataFrame when nothing matches.

    filter_orders(conn, delayed_only: bool, multiple_open_tickets_only: bool)
        -> pandas.DataFrame
        Filters are combined with OR. Both False -> ALL orders.

    get_open_ticket_counts(conn) -> dict[str, int]
        {customer_phone: number_of_open_tickets}

    group_open_tickets_by_customer(conn) -> list[dict]
        One dict per customer that has open tickets:
        {
          "customer_phone": str, "customer_name": str, "open_count": int,
          "tickets": [ {ticket fields..., "latest_order": dict | None}, ... ]
        }
        `latest_order` is that customer's most recent order (or None).

    is_delayed_shipment(order: Mapping) -> bool
        True when status == "shipped" for more than 7 days.

    order_age_days(order: Mapping) -> int
        Whole days since `created_at`.

    send_ticket_reply(conn, ticket_id, reply_text: str, mark_resolved: bool)
        -> bool
        Stores the reply; resolves ONLY that ticket when mark_resolved.
======================================================================
"""

from __future__ import annotations

import html
from typing import Any, Iterable

import pandas as pd
import streamlit as st

from database import (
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

st.set_page_config(
    page_title="Daily Brew | Support Desk",
    page_icon="☕",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# --------------------------------------------------------------------------
# Styling (dark theme injected via CSS so no extra config file is needed)
# --------------------------------------------------------------------------
CSS = """
<style>
:root{
  --bg:#0b0f17; --panel:#121826; --panel2:#171f30; --line:#222c42;
  --text:#e6eaf2; --muted:#8b96ad; --accent:#f5a524;
  --green:#34d399; --blue:#60a5fa; --red:#f87171; --amber:#fbbf24;
}
.stApp{background:radial-gradient(1200px 600px at 10% -10%, #17203a 0%, var(--bg) 55%);color:var(--text);}
[data-testid="stHeader"]{background:transparent;}
.block-container{padding-top:2rem;padding-bottom:4rem;max-width:1400px;}
h1,h2,h3,h4,p,label,span,div{color:inherit;}
.hero{display:flex;align-items:center;gap:14px;margin-bottom:.3rem;}
.hero .logo{font-size:2rem;background:linear-gradient(135deg,#f5a524,#ef4444);
  -webkit-background-clip:text;background-clip:text;color:transparent;}
.hero h1{margin:0;font-size:1.7rem;letter-spacing:-.02em;}
.sub{color:var(--muted);margin:0 0 1.2rem 0;font-size:.95rem;}
.kpi{background:var(--panel);border:1px solid var(--line);border-radius:14px;
  padding:16px 18px;height:100%;position:relative;overflow:hidden;}
.kpi:before{content:"";position:absolute;left:0;top:0;bottom:0;width:3px;background:var(--accent);}
.kpi.warn:before{background:var(--amber);} .kpi.bad:before{background:var(--red);}
.kpi.ok:before{background:var(--green);}
.kpi-label{color:var(--muted);font-size:.78rem;text-transform:uppercase;letter-spacing:.08em;}
.kpi-value{font-size:2rem;font-weight:700;line-height:1.2;margin-top:4px;}
.kpi-hint{color:var(--muted);font-size:.8rem;margin-top:2px;}
.section{display:flex;align-items:baseline;justify-content:space-between;
  margin:2rem 0 .6rem 0;border-bottom:1px solid var(--line);padding-bottom:.5rem;}
.section h2{margin:0;font-size:1.2rem;}
.section .meta{color:var(--muted);font-size:.85rem;}
.badge{display:inline-block;padding:2px 10px;border-radius:999px;font-size:.74rem;
  font-weight:600;border:1px solid transparent;margin-right:6px;}
.b-packed{background:#1e3a5f33;color:var(--blue);border-color:#1e3a5f;}
.b-shipped{background:#4a350033;color:var(--amber);border-color:#5c4300;}
.b-delivered{background:#06402b33;color:var(--green);border-color:#0b5a3c;}
.b-returned{background:#4c1d1d33;color:var(--red);border-color:#6b2626;}
.b-other{background:#2a334a;color:var(--muted);}
.b-flag{background:#5c1f1f55;color:#fca5a5;border-color:#7f2a2a;}
.b-multi{background:#4a1d6b44;color:#d8b4fe;border-color:#5b2a85;}
.card{background:var(--panel2);border:1px solid var(--line);border-radius:12px;
  padding:12px 14px;margin:.3rem 0 .6rem 0;}
.card .k{color:var(--muted);font-size:.72rem;text-transform:uppercase;letter-spacing:.07em;}
.card .v{font-size:.92rem;}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px 18px;margin-top:8px;}
.msg{border-left:3px solid var(--accent);padding:8px 12px;background:#ffffff08;
  border-radius:0 8px 8px 0;margin:.4rem 0 .6rem 0;}
div[data-baseweb="input"]>div,div[data-baseweb="textarea"]>div{
  background:var(--panel)!important;border-color:var(--line)!important;}
textarea,input{color:var(--text)!important;}
[data-testid="stExpander"]{background:var(--panel);border:1px solid var(--line)!important;border-radius:14px;}
[data-testid="stForm"]{border:1px solid var(--line);background:#0e1422;border-radius:12px;}
.stButton>button,.stFormSubmitButton>button{border-radius:10px;border:1px solid var(--line);}
@media (max-width:640px){.kpi-value{font-size:1.5rem}.hero h1{font-size:1.3rem}}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)


# --------------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------------
def esc(value: Any) -> str:
    return html.escape("" if value is None else str(value))


def to_df(data: Any) -> pd.DataFrame:
    """Accept a DataFrame, list of dicts or None and return a DataFrame."""
    if data is None:
        return pd.DataFrame()
    if isinstance(data, pd.DataFrame):
        return data.copy()
    return pd.DataFrame(list(data))


def status_badge(status: Any) -> str:
    s = str(status or "unknown").lower()
    cls = f"b-{s}" if s in {"packed", "shipped", "delivered", "returned"} else "b-other"
    return f'<span class="badge {cls}">{esc(s.title())}</span>'


def first_name(name: Any) -> str:
    parts = str(name or "").split()
    return parts[0] if parts else "there"


def suggested_reply(order: dict | None, customer_name: Any) -> str:
    """Status-based reply template (packed / shipped / delivered / returned)."""
    name = first_name(customer_name)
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


# --------------------------------------------------------------------------
# Bootstrap (runs once per server process)
# --------------------------------------------------------------------------
@st.cache_resource(show_spinner="Preparing database...")
def bootstrap():
    # Keep the SQLite connection available to every database helper.
    return ensure_db_populated()


try:
    conn = bootstrap()
except Exception as exc:  # surface a readable error instead of a stack trace
    st.error(f"Could not initialise the database: {exc}")
    st.stop()


# --------------------------------------------------------------------------
# Sections
# --------------------------------------------------------------------------
def render_header() -> None:
    st.markdown(
        '<div class="hero"><span class="logo">☕</span><h1>Daily Brew Support Desk</h1></div>'
        '<p class="sub">Search orders, spot delayed shipments, and answer customers from one place.</p>',
        unsafe_allow_html=True,
    )
    flash = st.session_state.pop("flash", None)
    if flash:
        st.toast(flash, icon="✅")


def render_kpis(conn) -> None:
    stats = get_dashboard_stats(conn) or {}
    cards = [
        ("Total orders", stats.get("total_orders", 0), "All time", ""),
        ("Delayed shipments", stats.get("delayed_shipments", 0), "Shipped > 7 days, not delivered", "bad"),
        ("Open tickets", stats.get("open_tickets", 0), "Awaiting a reply", "warn"),
        ("Repeat complainers", stats.get("repeat_customers", 0), "Customers with 2+ open tickets", "warn"),
    ]
    for col, (label, value, hint, tone) in zip(st.columns(4), cards):
        col.markdown(
            f'<div class="kpi {tone}"><div class="kpi-label">{esc(label)}</div>'
            f'<div class="kpi-value">{int(value or 0):,}</div>'
            f'<div class="kpi-hint">{esc(hint)}</div></div>',
            unsafe_allow_html=True,
        )


def _clear_controls() -> None:
    st.session_state["query"] = ""
    st.session_state["delayed_only"] = False
    st.session_state["multi_only"] = False


def render_controls() -> tuple[str, bool, bool]:
    st.markdown("<div style='height:1.2rem'></div>", unsafe_allow_html=True)
    with st.container(border=True):
        c1, c2, c3, c4 = st.columns([3, 1.4, 1.6, 0.8], vertical_alignment="bottom")
        query = c1.text_input(
            "Search",
            key="query",
            placeholder="Phone number, Order ID or AWB",
            help="Matches the customer's phone, an Order ID, or an AWB number.",
        )
        delayed = c2.toggle("Delayed shipments", key="delayed_only")
        multi = c3.toggle("Multiple open tickets", key="multi_only")
        c4.button("Clear", on_click=_clear_controls, width="stretch")
        st.caption("Filters combine with OR: an order shows if it meets any selected filter.")
    return query.strip(), bool(delayed), bool(multi)


def load_orders(conn, query: str, delayed: bool, multi: bool) -> pd.DataFrame:
    """Search -> customer's orders; filters (OR) narrow whatever is in scope."""
    filtering = delayed or multi
    if query:
        search_result = search_customer_orders_with_match(conn, query)
        df = to_df(search_result.get("orders", []))
        if not df.empty and search_result.get("matched_order_id"):
            df["is_match"] = df["order_id"].astype(str).eq(str(search_result["matched_order_id"]))
        if filtering and not df.empty:
            allowed = to_df(filter_orders(conn, delayed, multi))
            ids = set(allowed["order_id"]) if "order_id" in allowed else set()
            df = df[df["order_id"].isin(ids)]
        return df
    return to_df(filter_orders(conn, delayed, multi))


def enrich(df: pd.DataFrame, counts: dict) -> pd.DataFrame:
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


_STATUS_CSS = {
    "packed": "color:#60a5fa;font-weight:600",
    "shipped": "color:#fbbf24;font-weight:600",
    "delivered": "color:#34d399;font-weight:600",
    "returned": "color:#f87171;font-weight:600",
}


def render_orders(df: pd.DataFrame, query: str, delayed: bool, multi: bool) -> None:
    active = [n for n, on in (("Delayed", delayed), ("Multiple open tickets", multi)) if on]
    scope = []
    if query:
        scope.append(f"search “{query}”")
    if active:
        scope.append(" OR ".join(active))
    meta = f"{len(df):,} orders · " + (" · ".join(scope) if scope else "all orders, newest first")
    st.markdown(
        f'<div class="section"><h2>Orders</h2><span class="meta">{esc(meta)}</span></div>',
        unsafe_allow_html=True,
    )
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
    except Exception:  # Styler needs jinja2; fall back to the plain table
        pass
    st.dataframe(
        data,
        hide_index=True,
        width="stretch",
        height=460,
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
        file_name="orders_view.csv",
        mime="text/csv",
    )


def order_card(order: dict | None) -> str:
    if not order:
        return '<div class="card"><span class="k">Latest order</span><div class="v">No orders found for this customer.</div></div>'
    flag = ""
    if is_delayed_shipment(order):
        flag = '<span class="badge b-flag">Delayed</span>'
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


def render_ticket(conn, ticket: dict, customer_name: Any) -> None:
    tid = ticket["ticket_id"]
    order = ticket.get("latest_order")
    st.markdown(
        f'**Ticket #{esc(tid)}** &nbsp; <span class="badge b-other">{esc(ticket.get("channel"))}</span>'
        f'<span class="kpi-hint">{esc(ticket.get("created_at"))}</span>'
        f'<div class="msg">{esc(ticket.get("message"))}</div>',
        unsafe_allow_html=True,
    )
    st.markdown(order_card(order), unsafe_allow_html=True)

    with st.form(key=f"form_{tid}", border=True):
        reply = st.text_area(
            "Reply (editable)",
            value=suggested_reply(order, customer_name),
            height=170,
            key=f"reply_{tid}",
        )
        b1, b2, _ = st.columns([1, 1.2, 3])
        send = b1.form_submit_button("Send reply", width="stretch")
        resolve = b2.form_submit_button("Send & resolve", type="primary", width="stretch")
    if st.session_state.get("sent", set()) & {tid}:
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
            st.session_state["flash"] = f"Ticket #{tid} replied and resolved."
        else:
            st.session_state.setdefault("sent", set()).add(tid)
            st.session_state["flash"] = f"Reply sent for ticket #{tid}."
        st.rerun()


def render_tickets(conn, visible_phones: Iterable[str] | None) -> None:
    groups = list(group_open_tickets_by_customer(conn) or [])
    if visible_phones is not None:
        keep = {str(p) for p in visible_phones}
        groups = [g for g in groups if str(g["customer_phone"]) in keep]
    groups.sort(key=lambda g: (-int(g.get("open_count", 0)), str(g.get("customer_name", ""))))

    total = sum(len(g["tickets"]) for g in groups)
    scoped = "for customers in view" if visible_phones is not None else "across all customers"
    st.markdown(
        f'<div class="section"><h2>Open tickets by customer</h2>'
        f'<span class="meta">{total} tickets · {len(groups)} customers · {scoped}</span></div>',
        unsafe_allow_html=True,
    )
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
                render_ticket(conn, ticket, g.get("customer_name"))
                if ticket is not g["tickets"][-1]:
                    st.divider()


# --------------------------------------------------------------------------
# Page
# --------------------------------------------------------------------------
def main() -> None:
    render_header()
    render_kpis(conn)
    query, delayed, multi = render_controls()

    counts = {str(k): int(v) for k, v in (get_open_ticket_counts(conn) or {}).items()}
    orders = enrich(load_orders(conn, query, delayed, multi), counts)
    render_orders(orders, query, delayed, multi)

    narrowed = bool(query or delayed or multi)
    phones = orders["customer_phone"].unique().tolist() if narrowed and not orders.empty else None
    if narrowed and orders.empty:
        phones = []
    render_tickets(conn, phones)


main()