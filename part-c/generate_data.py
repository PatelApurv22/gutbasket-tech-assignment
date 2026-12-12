"""Generate realistic order and support ticket data for Daily Brew (Part C).

Preserves the exact starter rows in orders.csv (DB10231-DB10234) and
tickets.csv (T501-T502) without overwriting them, and expands orders.csv
to 1,000 realistic rows.
"""

from __future__ import annotations

import csv
import random
from datetime import datetime, timedelta
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
ORDERS_CSV = BASE_DIR / "orders.csv"
TICKETS_CSV = BASE_DIR / "tickets.csv"

ORDER_FIELDNAMES = [
    "order_id",
    "customer_phone",
    "customer_name",
    "created_at",
    "status",
    "courier",
    "awb",
    "pincode",
    "items",
    "total",
]

TICKET_FIELDNAMES = [
    "ticket_id",
    "customer_phone",
    "created_at",
    "channel",
    "message",
    "status",
]

STARTER_ORDERS: list[dict[str, str]] = [
    {
        "order_id": "DB10231",
        "customer_phone": "9876500011",
        "customer_name": "Asha R",
        "created_at": "2026-11-20T10:12:00",
        "status": "shipped",
        "courier": "Delhivery",
        "awb": "DL883201",
        "pincode": "560034",
        "items": "Cold Brew 6-pack x1",
        "total": "540",
    },
    {
        "order_id": "DB10232",
        "customer_phone": "9876500022",
        "customer_name": "Rohit K",
        "created_at": "2026-11-21T14:40:00",
        "status": "delivered",
        "courier": "BlueDart",
        "awb": "BD772110",
        "pincode": "400050",
        "items": "Beans 250g x2",
        "total": "798",
    },
    {
        "order_id": "DB10233",
        "customer_phone": "9876500011",
        "customer_name": "Asha R",
        "created_at": "2026-11-25T09:05:00",
        "status": "packed",
        "courier": "",
        "awb": "",
        "pincode": "560034",
        "items": "Instant Coffee x3",
        "total": "747",
    },
    {
        "order_id": "DB10234",
        "customer_phone": "9876500033",
        "customer_name": "Meera S",
        "created_at": "2026-11-18T18:22:00",
        "status": "returned",
        "courier": "Delhivery",
        "awb": "DL883355",
        "pincode": "110017",
        "items": "Cold Brew 6-pack x1",
        "total": "540",
    },
]

STARTER_TICKETS: list[dict[str, str]] = [
    {
        "ticket_id": "T501",
        "customer_phone": "9876500011",
        "created_at": "2026-11-26T11:00:00",
        "channel": "whatsapp",
        "message": "where is my order??",
        "status": "open",
    },
    {
        "ticket_id": "T502",
        "customer_phone": "9876500033",
        "created_at": "2026-11-26T12:30:00",
        "channel": "email",
        "message": "I never got my coffee, refund please",
        "status": "open",
    },
]

FIRST_NAMES = [
    "Aarav", "Aditi", "Ananya", "Arjun", "Bhavna", "Chirag", "Deepak", "Divya",
    "Esha", "Farhan", "Gaurav", "Harsh", "Isha", "Karan", "Kavya", "Manish",
    "Neha", "Nikhil", "Pooja", "Pranav", "Priya", "Rahul", "Riya", "Rohan",
    "Sanya", "Siddharth", "Sneha", "Tanvi", "Varun", "Vikram",
]
LAST_INITIALS = list("ABCDEFGHJKLMNPRSTV")
PINCODES = [
    "560034", "560001", "400050", "400001", "110017", "110001",
    "500081", "600001", "411001", "700001", "302001", "380009",
]
CATALOG = [
    ("Cold Brew 6-pack x1", 540),
    ("Cold Brew 6-pack x2", 1080),
    ("Hazelnut Cold Brew 6-pack x1", 570),
    ("Beans 250g x1", 399),
    ("Beans 250g x2", 798),
    ("Instant Coffee x1", 249),
    ("Instant Coffee x2", 498),
    ("Instant Coffee x3", 747),
]
COURIERS = [
    ("Delhivery", "DL"),
    ("BlueDart", "BD"),
    ("Xpressbees", "XB"),
    ("Ecom Express", "EE"),
]
STATUS_WEIGHTS = [
    ("delivered", 0.55),
    ("shipped", 0.25),
    ("packed", 0.12),
    ("returned", 0.08),
]


def _pick_status(rng: random.Random) -> str:
    roll = rng.random()
    cumulative = 0.0
    for status, weight in STATUS_WEIGHTS:
        cumulative += weight
        if roll <= cumulative:
            return status
    return "delivered"


def _build_customer_pool(rng: random.Random, count: int = 350) -> list[tuple[str, str, str]]:
    """Build deterministic customer tuples of (phone, name, pincode)."""
    customers: list[tuple[str, str, str]] = [
        ("9876500011", "Asha R", "560034"),
        ("9876500022", "Rohit K", "400050"),
        ("9876500033", "Meera S", "110017"),
    ]
    used_phones = {c[0] for c in customers}
    while len(customers) < count:
        phone = f"98{rng.randint(10000000, 99999999)}"
        if phone in used_phones:
            continue
        used_phones.add(phone)
        name = f"{rng.choice(FIRST_NAMES)} {rng.choice(LAST_INITIALS)}"
        pincode = rng.choice(PINCODES)
        customers.append((phone, name, pincode))
    return customers


def generate_orders(
    output_path: Path = ORDERS_CSV,
    target_rows: int = 1000,
    seed: int = 42,
) -> list[dict[str, str]]:
    """Generate orders.csv with starter rows preserved and expanded to target_rows."""
    rng = random.Random(seed)
    rows: list[dict[str, str]] = [dict(row) for row in STARTER_ORDERS]
    existing_ids = {row["order_id"] for row in rows}
    customers = _build_customer_pool(rng)

    base_date = datetime(2026, 11, 1, 8, 0, 0)
    next_num = 10235
    awb_counter = 100001

    while len(rows) < target_rows:
        order_id = f"DB{next_num}"
        next_num += 1
        if order_id in existing_ids:
            continue
        existing_ids.add(order_id)

        phone, name, pincode = rng.choice(customers)
        status = _pick_status(rng)

        # Spread orders across 40 days (2026-11-01 to 2026-12-10)
        offset_days = rng.randint(0, 39)
        offset_seconds = rng.randint(0, 43200)
        created_dt = base_date + timedelta(days=offset_days, seconds=offset_seconds)

        if status == "packed":
            courier = ""
            awb = ""
        else:
            courier, prefix = rng.choice(COURIERS)
            awb = f"{prefix}{awb_counter}"
            awb_counter += 1

        items, total = rng.choice(CATALOG)
        rows.append(
            {
                "order_id": order_id,
                "customer_phone": phone,
                "customer_name": name,
                "created_at": created_dt.strftime("%Y-%m-%dT%H:%M:%S"),
                "status": status,
                "courier": courier,
                "awb": awb,
                "pincode": pincode,
                "items": items,
                "total": str(total),
            }
        )

    with output_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=ORDER_FIELDNAMES)
        writer.writeheader()
        writer.writerows(rows)

    return rows


def generate_tickets(
    orders: list[dict[str, str]],
    output_path: Path = TICKETS_CSV,
    extra_tickets: int = 10,
    seed: int = 42,
) -> list[dict[str, str]]:
    """Generate tickets.csv preserving T501-T502 and adding realistic sample tickets."""
    rng = random.Random(seed + 1)
    rows: list[dict[str, str]] = [dict(row) for row in STARTER_TICKETS]

    # Pick distinct customer phones from generated orders (excluding starter-only if needed)
    customer_phones = sorted({o["customer_phone"] for o in orders if o["customer_phone"] != "9876500022"})
    sample_messages = [
        ("whatsapp", "Hi, any update on my shipment?"),
        ("email", "Tracking has not updated in 5 days."),
        ("whatsapp", "Can you share the AWB number for my order?"),
        ("whatsapp", "Order still shows packed, when will it ship?"),
        ("email", "Package was returned to origin, please help."),
        ("whatsapp", "Delivered status shows but I did not receive it."),
    ]

    # Ensure Asha R (9876500011) and one generated customer have >1 open ticket
    repeat_customer = customer_phones[3] if len(customer_phones) > 3 else "9876500011"
    scripted = [
        ("T503", "9876500011", "2026-12-08T10:15:00", "email", "Following up again on my cold brew order", "open"),
        ("T504", repeat_customer, "2026-12-05T09:30:00", "whatsapp", "Where is my parcel?", "open"),
        ("T505", repeat_customer, "2026-12-09T16:45:00", "email", "Still waiting for a tracking update", "open"),
    ]
    for tid, phone, created_at, channel, message, status in scripted:
        rows.append(
            {
                "ticket_id": tid,
                "customer_phone": phone,
                "created_at": created_at,
                "channel": channel,
                "message": message,
                "status": status,
            }
        )

    base_dt = datetime(2026, 12, 1, 9, 0, 0)
    for idx in range(len(scripted), extra_tickets):
        tid = f"T{503 + idx}"
        phone = rng.choice(customer_phones)
        channel, message = rng.choice(sample_messages)
        created_dt = base_dt + timedelta(days=rng.randint(0, 10), hours=rng.randint(0, 10))
        status = "open" if idx < extra_tickets - 2 else "resolved"
        rows.append(
            {
                "ticket_id": tid,
                "customer_phone": phone,
                "created_at": created_dt.strftime("%Y-%m-%dT%H:%M:%S"),
                "channel": channel,
                "message": message,
                "status": status,
            }
        )

    with output_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=TICKET_FIELDNAMES)
        writer.writeheader()
        writer.writerows(rows)

    return rows


def main() -> None:
    orders = generate_orders()
    tickets = generate_tickets(orders)
    print(f"Generated {len(orders)} orders -> {ORDERS_CSV}")
    print(f"Generated {len(tickets)} tickets -> {TICKETS_CSV}")


if __name__ == "__main__":
    main()
