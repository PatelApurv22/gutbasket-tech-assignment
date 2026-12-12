"""SQLite database layer, indexing, search, flagging, and reply helpers for Part C."""

from __future__ import annotations

import csv
import re
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_DB_PATH = BASE_DIR / "data" / "support.db"
DEFAULT_ORDERS_CSV = BASE_DIR / "orders.csv"
DEFAULT_TICKETS_CSV = BASE_DIR / "tickets.csv"

DELAY_THRESHOLD_DAYS = 7


def get_connection(db_path: Path | str = DEFAULT_DB_PATH) -> sqlite3.Connection:
    """Open a SQLite connection with row_factory set to sqlite3.Row."""
    path = Path(db_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(path), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(conn: sqlite3.Connection) -> None:
    """Create tables and search indexes if they do not already exist."""
    with conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS orders (
                order_id TEXT PRIMARY KEY,
                customer_phone TEXT NOT NULL,
                customer_name TEXT NOT NULL,
                created_at TEXT NOT NULL,
                status TEXT NOT NULL,
                courier TEXT,
                awb TEXT,
                pincode TEXT,
                items TEXT NOT NULL,
                total INTEGER NOT NULL
            );

            CREATE TABLE IF NOT EXISTS tickets (
                ticket_id TEXT PRIMARY KEY,
                customer_phone TEXT NOT NULL,
                created_at TEXT NOT NULL,
                channel TEXT NOT NULL,
                message TEXT NOT NULL,
                status TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS ticket_replies (
                reply_id INTEGER PRIMARY KEY AUTOINCREMENT,
                ticket_id TEXT NOT NULL,
                reply_text TEXT NOT NULL,
                sent_at TEXT NOT NULL,
                FOREIGN KEY (ticket_id) REFERENCES tickets(ticket_id)
            );

            -- Composite index speeds up phone lookup AND returns orders newest-first without sorting
            CREATE INDEX IF NOT EXISTS idx_orders_phone_created
                ON orders(customer_phone, created_at DESC);

            -- Index for AWB tracking lookup
            CREATE INDEX IF NOT EXISTS idx_orders_awb
                ON orders(awb);

            -- Index for flagging delayed shipped orders
            CREATE INDEX IF NOT EXISTS idx_orders_status_created
                ON orders(status, created_at);

            -- Indexes for ticket queue and repeat open-ticket detection
            CREATE INDEX IF NOT EXISTS idx_tickets_phone_status
                ON tickets(customer_phone, status);

            CREATE INDEX IF NOT EXISTS idx_tickets_status_created
                ON tickets(status, created_at DESC);
            """
        )


def import_csv_to_db(
    conn: sqlite3.Connection,
    orders_csv: Path | str = DEFAULT_ORDERS_CSV,
    tickets_csv: Path | str = DEFAULT_TICKETS_CSV,
    reset: bool = True,
) -> tuple[int, int]:
    """Import orders.csv and tickets.csv into SQLite. Returns (orders_count, tickets_count)."""
    init_db(conn)
    orders_path = Path(orders_csv)
    tickets_path = Path(tickets_csv)

    with orders_path.open("r", newline="", encoding="utf-8") as f:
        order_rows = list(csv.DictReader(f))

    with tickets_path.open("r", newline="", encoding="utf-8") as f:
        ticket_rows = list(csv.DictReader(f))

    with conn:
        if reset:
            conn.execute("DELETE FROM orders")
            conn.execute("DELETE FROM tickets")

        conn.executemany(
            """
            INSERT OR REPLACE INTO orders (
                order_id, customer_phone, customer_name, created_at,
                status, courier, awb, pincode, items, total
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            [
                (
                    row["order_id"].strip().upper(),
                    row["customer_phone"].strip(),
                    row["customer_name"].strip(),
                    row["created_at"].strip(),
                    row["status"].strip().lower(),
                    (row.get("courier") or "").strip(),
                    (row.get("awb") or "").strip().upper(),
                    (row.get("pincode") or "").strip(),
                    row["items"].strip(),
                    int(row["total"]),
                )
                for row in order_rows
            ],
        )

        conn.executemany(
            """
            INSERT OR REPLACE INTO tickets (
                ticket_id, customer_phone, created_at, channel, message, status
            ) VALUES (?, ?, ?, ?, ?, ?)
            """,
            [
                (
                    row["ticket_id"].strip(),
                    row["customer_phone"].strip(),
                    row["created_at"].strip(),
                    row["channel"].strip().lower(),
                    row["message"].strip(),
                    row["status"].strip().lower(),
                )
                for row in ticket_rows
            ],
        )

    return len(order_rows), len(ticket_rows)


def ensure_db_populated(
    db_path: Path | str = DEFAULT_DB_PATH,
    orders_csv: Path | str = DEFAULT_ORDERS_CSV,
    tickets_csv: Path | str = DEFAULT_TICKETS_CSV,
) -> sqlite3.Connection:
    """Open DB, initialize schema, and import CSVs if orders table is empty."""
    conn = get_connection(db_path)
    init_db(conn)
    count = conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0]
    if count == 0 and Path(orders_csv).exists() and Path(tickets_csv).exists():
        import_csv_to_db(conn, orders_csv=orders_csv, tickets_csv=tickets_csv, reset=False)
    return conn


def _normalize_phone(raw: str) -> str:
    """Normalize phone query by stripping spaces, hyphens, and leading +91/91."""
    digits = re.sub(r"\D", "", raw)
    if len(digits) == 12 and digits.startswith("91"):
        digits = digits[2:]
    return digits


def resolve_customer_match(
    conn: sqlite3.Connection,
    query: str,
) -> tuple[str | None, str | None, str | None]:
    """Resolve a phone, order_id, or AWB to (customer_phone, matched_order_id, match_type)."""
    q = query.strip()
    if not q:
        return None, None, None

    q_upper = q.upper()

    # 1. Check Order ID (primary key lookup)
    row = conn.execute(
        "SELECT order_id, customer_phone FROM orders WHERE order_id = ? LIMIT 1",
        (q_upper,),
    ).fetchone()
    if row:
        return str(row["customer_phone"]), str(row["order_id"]), "order_id"

    # 2. Check AWB (indexed lookup)
    row = conn.execute(
        "SELECT order_id, customer_phone FROM orders WHERE awb = ? AND awb != '' LIMIT 1",
        (q_upper,),
    ).fetchone()
    if row:
        return str(row["customer_phone"]), str(row["order_id"]), "awb"

    # 3. Check Phone Number (composite indexed lookup)
    phone = _normalize_phone(q)
    if phone:
        row = conn.execute(
            "SELECT customer_phone FROM orders WHERE customer_phone = ? LIMIT 1",
            (phone,),
        ).fetchone()
        if row:
            return str(row["customer_phone"]), None, "phone"

    return None, None, None


def resolve_customer_phone(conn: sqlite3.Connection, query: str) -> str | None:
    """Resolve a phone number, order_id, or AWB to a customer_phone."""
    phone, _, _ = resolve_customer_match(conn, query)
    return phone


def search_customer_orders_with_match(
    conn: sqlite3.Connection,
    query: str,
) -> dict[str, Any]:
    """Search by phone, order ID, or AWB and return orders newest-first plus match metadata."""
    phone, matched_order_id, match_type = resolve_customer_match(conn, query)
    if not phone:
        return {
            "orders": [],
            "customer_phone": None,
            "matched_order_id": None,
            "match_type": None,
        }

    rows = conn.execute(
        """
        SELECT order_id, customer_phone, customer_name, created_at,
               status, courier, awb, pincode, items, total
        FROM orders
        WHERE customer_phone = ?
        ORDER BY created_at DESC
        """,
        (phone,),
    ).fetchall()
    return {
        "orders": [dict(r) for r in rows],
        "customer_phone": phone,
        "matched_order_id": matched_order_id,
        "match_type": match_type,
    }


def search_customer_orders(conn: sqlite3.Connection, query: str) -> list[dict[str, Any]]:
    """Look up by phone, order ID, or AWB and return all customer orders newest first."""
    return search_customer_orders_with_match(conn, query)["orders"]


def parse_iso_datetime(value: str) -> datetime:
    """Parse ISO-8601 timestamp string."""
    return datetime.fromisoformat(value)


def order_age_days(
    order: dict[str, Any],
    reference_date: datetime | None = None,
) -> int:
    """Return whole days elapsed since order created_at."""
    ref = reference_date or datetime.now()
    created = parse_iso_datetime(order["created_at"])
    return max(0, (ref - created).days)


def is_delayed_shipment(
    order: dict[str, Any],
    reference_date: datetime | None = None,
    threshold_days: int = DELAY_THRESHOLD_DAYS,
) -> bool:
    """Return True if order is still 'shipped' (not delivered) and older than threshold_days."""
    if str(order.get("status", "")).lower() != "shipped":
        return False
    ref = reference_date or datetime.now()
    created = parse_iso_datetime(order["created_at"])
    return (ref - created) > timedelta(days=threshold_days)


def get_delayed_shipments(
    conn: sqlite3.Connection,
    reference_date: datetime | None = None,
    threshold_days: int = DELAY_THRESHOLD_DAYS,
) -> list[dict[str, Any]]:
    """Return all orders shipped more than threshold_days ago and still not delivered."""
    ref = reference_date or datetime.now()
    cutoff = (ref - timedelta(days=threshold_days)).strftime("%Y-%m-%dT%H:%M:%S")
    rows = conn.execute(
        """
        SELECT order_id, customer_phone, customer_name, created_at,
               status, courier, awb, pincode, items, total
        FROM orders
        WHERE status = 'shipped' AND created_at < ?
        ORDER BY created_at ASC
        """,
        (cutoff,),
    ).fetchall()
    return [dict(r) for r in rows]


def filter_orders(
    conn: sqlite3.Connection,
    delayed_only: bool = False,
    multiple_open_tickets_only: bool = False,
    reference_date: datetime | None = None,
    threshold_days: int = DELAY_THRESHOLD_DAYS,
) -> list[dict[str, Any]]:
    """Filter orders by delayed shipment and/or repeat open-ticket customers.

    - Neither flag set: returns all orders (newest first).
    - One flag set: returns orders matching that flag.
    - Both flags set: returns orders matching either flag (OR logic).
    """
    base_select = """
        SELECT order_id, customer_phone, customer_name, created_at,
               status, courier, awb, pincode, items, total
        FROM orders
    """
    if not delayed_only and not multiple_open_tickets_only:
        rows = conn.execute(f"{base_select} ORDER BY created_at DESC").fetchall()
        return [dict(r) for r in rows]

    clauses: list[str] = []
    params: list[Any] = []

    if delayed_only:
        ref = reference_date or datetime.now()
        cutoff = (ref - timedelta(days=threshold_days)).strftime("%Y-%m-%dT%H:%M:%S")
        clauses.append("(status = 'shipped' AND created_at < ?)")
        params.append(cutoff)

    if multiple_open_tickets_only:
        repeat_phones = sorted(get_repeat_open_ticket_customers(conn).keys())
        if repeat_phones:
            placeholders = ", ".join("?" for _ in repeat_phones)
            clauses.append(f"customer_phone IN ({placeholders})")
            params.extend(repeat_phones)

    if not clauses:
        return []

    where_sql = " OR ".join(clauses)
    rows = conn.execute(
        f"{base_select} WHERE {where_sql} ORDER BY created_at DESC",
        params,
    ).fetchall()
    return [dict(r) for r in rows]


def get_open_ticket_counts(conn: sqlite3.Connection) -> dict[str, int]:
    """Return mapping of customer_phone -> count of open tickets."""
    rows = conn.execute(
        """
        SELECT customer_phone, COUNT(*) AS open_count
        FROM tickets
        WHERE status = 'open'
        GROUP BY customer_phone
        """
    ).fetchall()
    return {str(r["customer_phone"]): int(r["open_count"]) for r in rows}


def get_repeat_open_ticket_customers(conn: sqlite3.Connection) -> dict[str, int]:
    """Return {customer_phone: open_count} for customers with >1 open ticket."""
    counts = get_open_ticket_counts(conn)
    return {phone: count for phone, count in counts.items() if count > 1}


def get_latest_order_for_phone(
    conn: sqlite3.Connection,
    customer_phone: str,
) -> dict[str, Any] | None:
    """Return the newest order for the given customer_phone, or None."""
    row = conn.execute(
        """
        SELECT order_id, customer_phone, customer_name, created_at,
               status, courier, awb, pincode, items, total
        FROM orders
        WHERE customer_phone = ?
        ORDER BY created_at DESC
        LIMIT 1
        """,
        (customer_phone,),
    ).fetchone()
    return dict(row) if row else None


def generate_suggested_reply(
    order: dict[str, Any] | None,
    reference_date: datetime | None = None,
) -> str:
    """Generate an editable support reply based on the customer's latest order status."""
    if not order:
        return (
            "Hi! Thanks for reaching out to Daily Brew Support. "
            "We could not find an order linked to this phone number. "
            "Could you please share your Order ID (e.g., DB10231) so we can check right away?"
        )

    name = order.get("customer_name") or "there"
    order_id = order["order_id"]
    status = str(order.get("status", "")).lower()
    courier = order.get("courier") or "our courier partner"
    awb = order.get("awb") or "pending"
    items = order.get("items") or "your Daily Brew order"

    if status == "packed":
        return (
            f"Hi {name}, your Daily Brew order {order_id} ({items}) is packed and ready at our "
            f"warehouse! It is awaiting courier pickup and typically ships within 1-2 business days. "
            f"We will share your tracking AWB as soon as it is dispatched."
        )

    if status == "shipped":
        if is_delayed_shipment(order, reference_date=reference_date):
            return (
                f"Hi {name}, we sincerely apologize for the delay on your order {order_id} ({items}). "
                f"It was shipped via {courier} (AWB: {awb}) over 7 days ago and is still in transit. "
                f"We have escalated this with {courier} for priority delivery and will update you shortly."
            )
        return (
            f"Hi {name}, your Daily Brew order {order_id} ({items}) has been shipped via {courier} "
            f"(AWB: {awb}). Delivery usually takes 3-7 business days depending on your pin code. "
            f"Please let us know if you need any further help!"
        )

    if status == "delivered":
        return (
            f"Hi {name}, your Daily Brew order {order_id} ({items}) is marked as delivered by "
            f"{courier} (AWB: {awb}). If you haven't received it, please check with building security "
            f"or neighbors, and reply here so we can immediately investigate with the courier."
        )

    if status == "returned":
        return (
            f"Hi {name}, we noticed your order {order_id} ({items}) via {courier} (AWB: {awb}) "
            f"was returned to our warehouse. Would you like us to arrange a free re-shipment to your "
            f"address or process a full refund of ₹{order.get('total', '')}?"
        )

    return (
        f"Hi {name}, thanks for contacting Daily Brew Support regarding order {order_id}. "
        f"Current status: {status}. Our team is reviewing this and will get back to you shortly."
    )


def get_open_tickets_with_context(
    conn: sqlite3.Connection,
    reference_date: datetime | None = None,
    customer_phone: str | None = None,
) -> list[dict[str, Any]]:
    """Return open tickets enriched with latest order, delay/repeat flags, and suggested reply."""
    open_counts = get_open_ticket_counts(conn)
    if customer_phone:
        rows = conn.execute(
            """
            SELECT ticket_id, customer_phone, created_at, channel, message, status
            FROM tickets
            WHERE status = 'open' AND customer_phone = ?
            ORDER BY created_at DESC
            """,
            (customer_phone,),
        ).fetchall()
    else:
        rows = conn.execute(
            """
            SELECT ticket_id, customer_phone, created_at, channel, message, status
            FROM tickets
            WHERE status = 'open'
            ORDER BY created_at DESC
            """
        ).fetchall()

    enriched: list[dict[str, Any]] = []
    for row in rows:
        ticket = dict(row)
        phone = ticket["customer_phone"]
        latest_order = get_latest_order_for_phone(conn, phone)
        open_count = open_counts.get(phone, 1)
        ticket["open_ticket_count"] = open_count
        ticket["has_multiple_open_tickets"] = open_count > 1
        ticket["latest_order"] = latest_order
        ticket["latest_order_delayed"] = (
            is_delayed_shipment(latest_order, reference_date=reference_date)
            if latest_order
            else False
        )
        ticket["suggested_reply"] = generate_suggested_reply(
            latest_order, reference_date=reference_date
        )
        enriched.append(ticket)

    return enriched


def group_open_tickets_by_customer(
    conn: sqlite3.Connection,
    reference_date: datetime | None = None,
    only_repeat_customers: bool = False,
) -> list[dict[str, Any]]:
    """Group open tickets by customer_phone, keeping each ticket individually enriched."""
    open_tickets = get_open_tickets_with_context(conn, reference_date=reference_date)
    groups_by_phone: dict[str, dict[str, Any]] = {}

    for ticket in open_tickets:
        phone = ticket["customer_phone"]
        if phone not in groups_by_phone:
            latest_order = ticket["latest_order"]
            customer_name = (
                latest_order["customer_name"]
                if latest_order and latest_order.get("customer_name")
                else "Unknown Customer"
            )
            groups_by_phone[phone] = {
                "customer_phone": phone,
                "customer_name": customer_name,
                "open_ticket_count": ticket["open_ticket_count"],
                "has_multiple_open_tickets": ticket["has_multiple_open_tickets"],
                "latest_order": latest_order,
                "tickets": [],
            }
        groups_by_phone[phone]["tickets"].append(ticket)

    groups = list(groups_by_phone.values())
    if only_repeat_customers:
        groups = [g for g in groups if g["has_multiple_open_tickets"]]
    return groups


def send_ticket_reply(
    conn: sqlite3.Connection,
    ticket_id: str,
    reply_text: str,
    mark_resolved: bool = True,
) -> None:
    """Persist a support reply and optionally mark the ticket as resolved."""
    cleaned = reply_text.strip()
    if not cleaned:
        raise ValueError("Reply text cannot be empty.")

    sent_at = datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
    with conn:
        conn.execute(
            """
            INSERT INTO ticket_replies (ticket_id, reply_text, sent_at)
            VALUES (?, ?, ?)
            """,
            (ticket_id, cleaned, sent_at),
        )
        if mark_resolved:
            conn.execute(
                "UPDATE tickets SET status = 'resolved' WHERE ticket_id = ?",
                (ticket_id,),
            )


def get_dashboard_stats(
    conn: sqlite3.Connection,
    reference_date: datetime | None = None,
) -> dict[str, int]:
    """Return summary metrics for the support dashboard."""
    total_orders = conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0]
    total_tickets = conn.execute("SELECT COUNT(*) FROM tickets").fetchone()[0]
    open_tickets = conn.execute(
        "SELECT COUNT(*) FROM tickets WHERE status = 'open'"
    ).fetchone()[0]
    delayed_shipments = len(get_delayed_shipments(conn, reference_date=reference_date))
    repeat_customers = len(get_repeat_open_ticket_customers(conn))
    return {
        "total_orders": int(total_orders),
        "total_tickets": int(total_tickets),
        "open_tickets": int(open_tickets),
        "delayed_shipments": delayed_shipments,
        "repeat_customers": repeat_customers,
    }
