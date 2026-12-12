"""Tests for Part C: starter data, generator, SQLite search, flagging, and replies."""

from __future__ import annotations

import csv
import sys
from datetime import datetime
from pathlib import Path

import pytest

PART_C_DIR = Path(__file__).resolve().parent.parent
if str(PART_C_DIR) not in sys.path:
    sys.path.insert(0, str(PART_C_DIR))

from database import (
    filter_orders,
    generate_suggested_reply,
    get_connection,
    get_delayed_shipments,
    get_open_tickets_with_context,
    get_repeat_open_ticket_customers,
    group_open_tickets_by_customer,
    import_csv_to_db,
    init_db,
    is_delayed_shipment,
    search_customer_orders,
    search_customer_orders_with_match,
    send_ticket_reply,
)
from generate_data import (
    ORDER_FIELDNAMES,
    STARTER_ORDERS,
    STARTER_TICKETS,
    TICKET_FIELDNAMES,
    generate_orders,
    generate_tickets,
)


def test_starter_records_preserved_in_workspace_csvs() -> None:
    orders_path = PART_C_DIR / "orders.csv"
    tickets_path = PART_C_DIR / "tickets.csv"

    with orders_path.open("r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        assert reader.fieldnames == ORDER_FIELDNAMES
        order_rows = list(reader)

    assert len(order_rows) == 1000
    assert order_rows[:4] == STARTER_ORDERS

    with tickets_path.open("r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        assert reader.fieldnames == TICKET_FIELDNAMES
        ticket_rows = list(reader)

    assert ticket_rows[:2] == STARTER_TICKETS


def test_data_generator_creates_1000_orders_without_overwriting_starters(tmp_path: Path) -> None:
    orders_out = tmp_path / "orders.csv"
    tickets_out = tmp_path / "tickets.csv"

    orders = generate_orders(output_path=orders_out, target_rows=1000, seed=42)
    tickets = generate_tickets(orders, output_path=tickets_out, extra_tickets=6, seed=42)

    assert len(orders) == 1000
    assert orders[:4] == STARTER_ORDERS
    assert tickets[:2] == STARTER_TICKETS

    valid_statuses = {"packed", "shipped", "delivered", "returned"}
    assert all(o["status"] in valid_statuses for o in orders)
    assert len({o["order_id"] for o in orders}) == 1000


def test_sqlite_indexes_and_csv_import(tmp_path: Path) -> None:
    db_path = tmp_path / "test.db"
    conn = get_connection(db_path)
    orders_n, tickets_n = import_csv_to_db(conn)

    assert orders_n == 1000
    assert tickets_n >= 2

    index_names = {
        row["name"]
        for row in conn.execute(
            "SELECT name FROM sqlite_master WHERE type = 'index'"
        ).fetchall()
    }
    expected_indexes = {
        "idx_orders_phone_created",
        "idx_orders_awb",
        "idx_orders_status_created",
        "idx_tickets_phone_status",
        "idx_tickets_status_created",
    }
    assert expected_indexes.issubset(index_names)
    conn.close()


def test_search_by_phone_order_id_and_awb_newest_first(tmp_path: Path) -> None:
    conn = get_connection(tmp_path / "search.db")
    import_csv_to_db(conn)

    # Asha R has DB10233 (2026-11-25) and DB10231 (2026-11-20) in starter rows
    by_phone = search_customer_orders(conn, "9876500011")
    by_phone_prefix = search_customer_orders(conn, "+91 9876500011")
    by_order_id = search_customer_orders(conn, "db10231")
    by_awb = search_customer_orders(conn, "dl883201")

    for result in (by_phone, by_phone_prefix, by_order_id, by_awb):
        ids = [o["order_id"] for o in result]
        assert "DB10233" in ids and "DB10231" in ids
        # Verify strictly newest-first ordering
        timestamps = [o["created_at"] for o in result]
        assert timestamps == sorted(timestamps, reverse=True)

    assert search_customer_orders(conn, "NONEXISTENT999") == []

    # Match metadata for AWB, Order ID, and Phone searches
    awb_res = search_customer_orders_with_match(conn, "dl883201")
    assert awb_res["match_type"] == "awb"
    assert awb_res["matched_order_id"] == "DB10231"
    assert len(awb_res["orders"]) >= 2

    oid_res = search_customer_orders_with_match(conn, "db10231")
    assert oid_res["match_type"] == "order_id"
    assert oid_res["matched_order_id"] == "DB10231"
    assert len(oid_res["orders"]) >= 2

    phone_res = search_customer_orders_with_match(conn, "9876500011")
    assert phone_res["match_type"] == "phone"
    assert phone_res["matched_order_id"] is None

    miss_res = search_customer_orders_with_match(conn, "NONEXISTENT999")
    assert miss_res == {
        "orders": [],
        "customer_phone": None,
        "matched_order_id": None,
        "match_type": None,
    }
    conn.close()


def test_delayed_shipment_flagging(tmp_path: Path) -> None:
    conn = get_connection(tmp_path / "delay.db")
    init_db(conn)
    import_csv_to_db(conn)

    # DB10231 was shipped 2026-11-20T10:12:00
    db10231 = [o for o in search_customer_orders(conn, "DB10231") if o["order_id"] == "DB10231"][0]
    db10232 = search_customer_orders(conn, "DB10232")[0]  # delivered
    db10234 = search_customer_orders(conn, "DB10234")[0]  # returned

    before_7d = datetime(2026, 11, 26, 10, 0, 0)
    after_7d = datetime(2026, 11, 28, 10, 0, 0)

    assert not is_delayed_shipment(db10231, reference_date=before_7d)
    assert is_delayed_shipment(db10231, reference_date=after_7d)
    assert not is_delayed_shipment(db10232, reference_date=after_7d)
    assert not is_delayed_shipment(db10234, reference_date=after_7d)

    delayed = get_delayed_shipments(conn, reference_date=after_7d)
    assert any(o["order_id"] == "DB10231" for o in delayed)
    assert all(o["status"] == "shipped" for o in delayed)
    conn.close()


def test_repeat_open_tickets_and_suggested_replies(tmp_path: Path) -> None:
    conn = get_connection(tmp_path / "tickets.db")
    import_csv_to_db(conn)

    repeat_customers = get_repeat_open_ticket_customers(conn)
    assert "9876500011" in repeat_customers
    assert repeat_customers["9876500011"] >= 2

    open_tickets = get_open_tickets_with_context(conn, reference_date=datetime(2026, 12, 12))
    assert len(open_tickets) >= 2
    for t in open_tickets:
        assert t["suggested_reply"].strip() != ""

    asha_tickets = get_open_tickets_with_context(
        conn, reference_date=datetime(2026, 12, 12), customer_phone="9876500011"
    )
    assert len(asha_tickets) >= 2
    assert all(t["customer_phone"] == "9876500011" for t in asha_tickets)
    assert get_open_tickets_with_context(conn, customer_phone="9876500022") == []

    # Verify status-specific replies
    packed_reply = generate_suggested_reply(
        {"order_id": "DB1", "customer_name": "Asha", "status": "packed", "items": "Coffee"}
    )
    assert "packed" in packed_reply.lower()

    shipped_delayed_reply = generate_suggested_reply(
        {
            "order_id": "DB2",
            "customer_name": "Asha",
            "status": "shipped",
            "courier": "Delhivery",
            "awb": "DL123",
            "created_at": "2026-11-20T10:00:00",
            "items": "Coffee",
        },
        reference_date=datetime(2026, 12, 12),
    )
    assert "DL123" in shipped_delayed_reply
    assert "delay" in shipped_delayed_reply.lower()

    delivered_reply = generate_suggested_reply(
        {"order_id": "DB3", "customer_name": "Rohit", "status": "delivered", "courier": "BlueDart", "awb": "BD1", "items": "Beans"}
    )
    assert "delivered" in delivered_reply.lower()

    returned_reply = generate_suggested_reply(
        {"order_id": "DB4", "customer_name": "Meera", "status": "returned", "courier": "Delhivery", "awb": "DL2", "items": "Cold Brew", "total": 540}
    )
    assert "returned" in returned_reply.lower()
    assert "540" in returned_reply

    no_order_reply = generate_suggested_reply(None)
    assert "order id" in no_order_reply.lower()
    conn.close()


def test_send_ticket_reply_persists_and_resolves(tmp_path: Path) -> None:
    conn = get_connection(tmp_path / "reply.db")
    import_csv_to_db(conn)

    with pytest.raises(ValueError):
        send_ticket_reply(conn, "T501", "   ")

    send_ticket_reply(conn, "T501", "Custom edited reply sent to Asha.", mark_resolved=True)
    status = conn.execute("SELECT status FROM tickets WHERE ticket_id = 'T501'").fetchone()[0]
    assert status == "resolved"

    # Individual ticket resolution: Asha's other open ticket (T503) must remain open
    t503_status = conn.execute("SELECT status FROM tickets WHERE ticket_id = 'T503'").fetchone()[0]
    assert t503_status == "open"

    saved = conn.execute("SELECT reply_text FROM ticket_replies WHERE ticket_id = 'T501'").fetchone()[0]
    assert saved == "Custom edited reply sent to Asha."
    conn.close()


def test_group_open_tickets_by_customer(tmp_path: Path) -> None:
    conn = get_connection(tmp_path / "grouped.db")
    import_csv_to_db(conn)

    ref = datetime(2026, 12, 12)
    groups = group_open_tickets_by_customer(conn, reference_date=ref)
    phones = [g["customer_phone"] for g in groups]

    # Each customer appears once
    assert len(phones) == len(set(phones))

    asha_group = next(g for g in groups if g["customer_phone"] == "9876500011")
    assert asha_group["customer_name"] == "Asha R"
    assert asha_group["has_multiple_open_tickets"] is True
    assert asha_group["open_ticket_count"] == len(asha_group["tickets"]) >= 2

    repeat_groups = group_open_tickets_by_customer(
        conn, reference_date=ref, only_repeat_customers=True
    )
    assert len(repeat_groups) >= 2
    assert all(g["has_multiple_open_tickets"] for g in repeat_groups)
    assert len({g["customer_phone"] for g in repeat_groups}) == len(repeat_groups)
    conn.close()


def test_filter_orders_delayed_and_repeat_with_or_logic(tmp_path: Path) -> None:
    conn = get_connection(tmp_path / "filter.db")
    import_csv_to_db(conn)

    ref = datetime(2026, 12, 12)

    all_orders = filter_orders(conn, delayed_only=False, multiple_open_tickets_only=False, reference_date=ref)
    assert len(all_orders) == 1000

    delayed_orders = filter_orders(conn, delayed_only=True, multiple_open_tickets_only=False, reference_date=ref)
    assert len(delayed_orders) > 0
    assert all(is_delayed_shipment(o, reference_date=ref) for o in delayed_orders)

    repeat_phones = set(get_repeat_open_ticket_customers(conn).keys())
    repeat_orders = filter_orders(conn, delayed_only=False, multiple_open_tickets_only=True, reference_date=ref)
    assert len(repeat_orders) > 0
    assert all(o["customer_phone"] in repeat_phones for o in repeat_orders)

    combined_orders = filter_orders(conn, delayed_only=True, multiple_open_tickets_only=True, reference_date=ref)
    expected_ids = {o["order_id"] for o in delayed_orders} | {o["order_id"] for o in repeat_orders}
    combined_ids = {o["order_id"] for o in combined_orders}
    assert combined_ids == expected_ids
    assert len(combined_orders) == len(expected_ids)
    conn.close()
