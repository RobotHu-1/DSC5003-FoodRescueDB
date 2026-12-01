"""Seed demo data directly into PostgreSQL.

Creates 6 students, 6 providers, 1 admin, and 200 food batches with available / closed statuses.
Stock is never reduced without an actual reservation. Uses app.security.hash_password so
passwords are stored correctly. Safe to re-run (skips existing emails).
"""

import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.config import settings
from datetime import datetime, timedelta, timezone

import psycopg

from app.security import hash_password

DB_URL = settings.database_url.replace("+psycopg", "")

TITLES = [
    "Sandwiches", "Fruit Cups", "Pasta Boxes", "Salad Bowls", "Soup of the Day",
    "Rice Bowls", "Sushi Rolls", "Wraps", "Baked Goods", "Yogurt Cups",
    "Pizza Slices", "Noodle Cups", "Burger Set", "Vegetable Platter", "Grain Bowl",
    "Pastry Box", "Juice Pack", "Muffin Set", "Curry Box", "Bento Box",
]
UNITS = ["box", "cup", "bowl", "plate", "pack", "bag"]
LOCATIONS = [
    "Canteen Counter A", "Canteen Counter B", "Canteen Counter C",
    "Dorm 1 Lobby", "Dorm 2 Lobby", "Dorm 3 Lobby", "Library Entrance", "Gym Entrance",
]


def get_or_create(cur, email, full_name, role, password):
    row = cur.execute("SELECT id FROM users WHERE email = %s", (email,)).fetchone()
    if row:
        return row[0]
    return cur.execute(
        "INSERT INTO users (email, full_name, password_hash, role) "
        "VALUES (%s, %s, %s, %s::user_role) RETURNING id",
        (email, full_name, hash_password(password), role.upper()),
    ).fetchone()[0]


def main():
    conn = psycopg.connect(DB_URL)
    cur = conn.cursor()

    admin_id = get_or_create(cur, "admin@demo.com", "System Admin", "admin", "adminpass123")
    get_or_create(cur, "alice@demo.com", "Alice", "student", "demopass123")
    get_or_create(cur, "canteen@demo.com", "Campus Canteen", "provider", "demopass123")
    providers = [
        get_or_create(cur, f"shop0{i}@demo.com", f"Shop {i}", "provider", "demopass123")
        for i in range(1, 6)
    ]
    students = [
        get_or_create(cur, f"stu0{i}@demo.com", f"Student {i}", "student", "demopass123")
        for i in range(1, 6)
    ]

    existing = cur.execute("SELECT COUNT(*) FROM food_batches WHERE description = %s",
                           ("Demo batch for visual verification.",)).fetchone()[0]
    if existing:
        conn.commit()
        conn.close()
        print(f"Demo accounts ensured; kept {existing} existing demo batches.")
        return

    now = datetime.now(timezone.utc)
    counts = {"available": 0, "exhausted": 0, "closed": 0}

    for i in range(200):
        pid = providers[i % 5]
        total = random.randint(5, 50)
        title = f"{random.choice(TITLES)} #{i + 1}"
        unit = random.choice(UNITS)
        loc = random.choice(LOCATIONS)

        roll = i % 10
        if roll < 6:
            # available: future window; all portions have traceable starting stock
            start = now + timedelta(hours=random.randint(1, 24))
            end = start + timedelta(hours=random.randint(2, 12))
            avail = total
            status = "available"
        else:
            # Closed examples retain full stock; no reservations are invented.
            start = now + timedelta(hours=random.randint(1, 24))
            end = start + timedelta(hours=random.randint(2, 12))
            avail = total
            status = "closed"

        cur.execute(
            "INSERT INTO food_batches "
            "(provider_id, title, description, quantity_total, quantity_available, "
            "unit, pickup_location, pickup_start, pickup_end, status, "
            "created_by_user_id, acting_as_user_id, created_at, updated_at) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s::food_batch_status, %s, NULL, now(), now())",
            (pid, title, "Demo batch for visual verification.", total, avail,
             unit, loc, start, end, status, pid),
        )
        counts[status] += 1

    conn.commit()
    conn.close()

    print(f"DONE: 1 admin (id {admin_id}), {len(providers) + 1} providers, "
          f"{len(students) + 1} students, 200 batches {counts}")


if __name__ == "__main__":
    main()
