"""Verify core workflows against a running API and its configured PostgreSQL DB.

Run from the backend root: python -m scripts.verify_core
Creates randomly named test records and deletes only those records afterward.
DATABASE_URL must point to the same database used by the API.
"""

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
import json
import os
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from uuid import uuid4

import psycopg

from app.config import settings
from app.security import hash_password

BASE = os.getenv("API_BASE_URL", "http://127.0.0.1:8000").rstrip("/")
DB_URL = settings.database_url.replace("+psycopg", "")
PASSWORD = "verification-pass-123"


def api(method, path, payload=None, token=None):
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    request = Request(BASE + path, method=method, headers=headers,
                      data=None if payload is None else json.dumps(payload).encode())
    try:
        with urlopen(request, timeout=30) as response:
            return response.status, json.loads(response.read() or b"null")
    except HTTPError as error:
        raw = error.read()
        try:
            body = json.loads(raw or b"null")
        except json.JSONDecodeError:
            body = raw.decode()
        return error.code, body


def main():
    marker = uuid4().hex[:12]
    emails = []
    checks = 0

    def check(condition, label):
        nonlocal checks
        if not condition:
            raise AssertionError(label)
        checks += 1
        print(f"PASS {checks:02d} {label}", flush=True)

    def account(role, label):
        email = f"verify-{label}-{marker}@example.com"
        emails.append(email)
        if role == "admin":
            with psycopg.connect(DB_URL) as connection:
                user_id = connection.execute(
                    "INSERT INTO users (email,full_name,password_hash,role) "
                    "VALUES (%s,%s,%s,'ADMIN') RETURNING id",
                    (email, label, hash_password(PASSWORD)),
                ).fetchone()[0]
        else:
            code, user = api("POST", "/users", dict(
                email=email, full_name=label, password=PASSWORD, role=role))
            assert code == 201, (code, user)
            user_id = user["id"]
        code, login = api("POST", "/users/login", dict(
            email=email, password=PASSWORD, role=role))
        assert code == 200, (code, login)
        return user_id, login["access_token"]

    def payload(total=3, future=False):
        now = datetime.now(timezone.utc)
        return dict(title=f"Verification {marker}", quantity_total=total,
                    pickup_location="Verification counter", unit="box",
                    pickup_start=(now + timedelta(hours=1) if future
                                  else now - timedelta(minutes=5)).isoformat(),
                    pickup_end=(now + timedelta(hours=3)).isoformat())

    def batch(token, total=3, future=False, **extra):
        code, result = api("POST", "/food-batches", payload(total, future) | extra, token)
        assert code == 201, (code, result)
        return result

    def reserve(batch_id, token):
        return api("POST", "/reservations", {"food_batch_id": batch_id}, token)

    def collect(reservation, token):
        return api("POST", f"/reservations/{reservation['id']}/collect",
                   {"pickup_code": reservation["pickup_code"]}, token)

    try:
        check(api("GET", "/health") == (200, {"status": "ok"}), "API health")
        with psycopg.connect(DB_URL) as connection:
            version = connection.execute("SHOW server_version").fetchone()[0]
            print(f"PostgreSQL {version}", flush=True)
            invalid_batches = connection.execute(
                "SELECT b.id FROM food_batches b JOIN users u ON u.id=b.provider_id "
                "WHERE u.role <> 'PROVIDER' AND b.status='available' AND b.pickup_end>now()"
            ).fetchall()
        check(not invalid_batches,
              f"existing available batches have provider owners: {invalid_batches}")
        aid, at = account("admin", "admin")
        pid, pt = account("provider", "provider")
        _, p2t = account("provider", "other-provider")
        sid, st = account("student", "student")
        _, s2t = account("student", "other-student")
        check(api("GET", "/reservations")[0] == 401, "missing token rejected")
        check(api("GET", "/reservations", token="forged.invalid.token")[0] == 401,
              "forged token rejected")
        check(api("POST", "/users", dict(email=f"blocked-{marker}@example.com",
              full_name="Admin", password=PASSWORD, role="admin"))[0] == 400,
              "public admin registration rejected")
        check(api("GET", "/users", token=st)[0] == 403, "student user directory rejected")
        check(api("POST", "/food-batches", payload(), st)[0] == 403,
              "student publication rejected")
        check(api("POST", "/food-batches", payload(), at)[0] == 400,
              "admin must choose a provider")
        for label, changes in [
            ("mixed timezone", {"pickup_end": "2030-01-01T12:00:00"}),
            ("missing timezone", {"pickup_start": "2030-01-01T10:00:00",
                                   "pickup_end": "2030-01-01T12:00:00"}),
            ("blank title", {"title": "   "}),
            ("blank location", {"pickup_location": "   "}),
            ("blank unit", {"unit": "   "}),
            ("invalid pickup order", {"pickup_end": "2000-01-01T00:00:00Z"}),
            ("zero quantity", {"quantity_total": 0}),
        ]:
            check(api("POST", "/food-batches", payload() | changes, pt)[0] == 422,
                  f"{label} returns 422")
        check(api("POST", "/users", dict(email=f"blank-{marker}@example.com",
              full_name="   ", password=PASSWORD, role="student"))[0] == 422,
              "blank full name rejected")

        delegated = batch(at, on_behalf_of_user_id=pid)
        check((delegated["provider_id"], delegated["created_by_user_id"],
               delegated["acting_as_user_id"]) == (pid, aid, pid), "delegated publication")
        code, closed = api("POST", f"/food-batches/{delegated['id']}/close", {}, pt)
        check(code == 200 and (closed["created_by_user_id"], closed["acting_as_user_id"])
              == (aid, pid), "closing preserves original publication provenance")
        check(api("POST", f"/food-batches/{delegated['id']}/close", {}, p2t)[0] == 403,
              "other provider cannot close an already closed batch")
        check(reserve(delegated["id"], st)[0] == 409, "closed batch reservation rejected")

        b = batch(pt)
        code, r = reserve(b["id"], st)
        check(code == 201 and len(r["pickup_code"]) == 6, "reservation and six-character code")
        check(reserve(b["id"], st)[0] == 409, "duplicate reservation rejected")
        _, after = api("GET", f"/food-batches/{b['id']}", token=pt)
        check(after["quantity_available"] == 2, "duplicate transaction restores inventory")
        check(reserve(b["id"], at)[0] == 403 and reserve(b["id"], pt)[0] == 403,
              "only students can reserve")
        check(collect(r, p2t)[0] == 403, "wrong provider collection rejected")
        check(api("POST", f"/reservations/{r['id']}/collect", {"pickup_code": "WRONG"}, pt)[0]
              == 403, "wrong pickup code rejected")
        check(collect(r, st)[0] == 403 and collect(r, at)[0] == 403,
              "student and admin collection rejected")
        for label, token in [("provider", pt), ("admin", at)]:
            code, visible = api("GET", f"/reservations/{r['id']}", token=token)
            check(code == 200 and visible["pickup_code"] is None, f"code hidden from {label}")
        check(api("GET", f"/reservations/{r['id']}", token=s2t)[0] == 404,
              "other student's reservation hidden")
        code, collected = collect(r, pt)
        check(code == 200 and collected["status"] == "collected"
              and collected["pickup_code"] is None, "valid collection and masked response")
        check(collect(r, pt)[0] == 409, "pickup code cannot be reused")

        future = batch(pt, future=True)
        code, pending = reserve(future["id"], st)
        check(code == 201 and collect(pending, pt)[0] == 409, "early collection rejected")
        _, pending_view = api("GET", f"/reservations/{pending['id']}", token=st)
        check(pending_view["status"] == "reserved", "early rejection keeps reservation active")
        with psycopg.connect(DB_URL) as connection:
            connection.execute("UPDATE food_batches SET pickup_start=now()-interval '2 hours', "
                               "pickup_end=now()-interval '1 hour' WHERE id=%s", (future["id"],))
        check(collect(pending, pt)[0] == 409, "expired collection rejected")
        _, items = api("GET", "/reservations", token=st)
        check(next(x for x in items if x["id"] == pending["id"])["status"] == "expired",
              "expired reservation status")
        check(reserve(future["id"], s2t)[0] == 409, "expired batch reservation rejected")
        check(api("GET", f"/reservations?student_id={sid}", token=pt)[0] == 200,
              "provider reservation filter")
        _, filtered = api("GET", f"/reservations?student_id={sid}", token=s2t)
        check(filtered == [], "filter cannot bypass student ownership")

        racers = [account("student", f"race-{i}")[1] for i in range(20)]
        race_batch = batch(pt, total=3)
        with ThreadPoolExecutor(max_workers=20) as pool:
            codes = list(pool.map(lambda token: reserve(race_batch["id"], token)[0], racers))
        check(codes.count(201) == 3 and codes.count(409) == 17,
              "20 concurrent students compete for 3 portions: exactly 3 successes")
        _, remaining = api("GET", f"/food-batches/{race_batch['id']}", token=pt)
        with psycopg.connect(DB_URL) as connection:
            count = connection.execute("SELECT count(*) FROM reservations WHERE food_batch_id=%s",
                                       (race_batch["id"],)).fetchone()[0]
        check(remaining["quantity_available"] == 0 and remaining["status"] == "exhausted"
              and count == 3, "concurrent inventory and reservation count agree")

        same_batch = batch(pt, total=3)
        with ThreadPoolExecutor(max_workers=10) as pool:
            results = list(pool.map(lambda _: reserve(same_batch["id"], st), range(10)))
        check(sum(code == 201 for code, _ in results) == 1
              and sum(code == 409 for code, _ in results) == 9,
              "10 concurrent duplicate requests create exactly one reservation")
        _, remaining = api("GET", f"/food-batches/{same_batch['id']}", token=pt)
        check(remaining["quantity_available"] == 2, "concurrent duplicates decrement stock once")
        winner = next(body for code, body in results if code == 201)
        with ThreadPoolExecutor(max_workers=8) as pool:
            codes = list(pool.map(lambda _: collect(winner, pt)[0], range(8)))
        check(codes.count(200) == 1 and codes.count(409) == 7,
              "8 concurrent collections succeed exactly once")

        with psycopg.connect(DB_URL) as connection:
            try:
                connection.execute("UPDATE food_batches SET quantity_available=-1 WHERE id=%s",
                                   (b["id"],))
            except psycopg.errors.CheckViolation:
                connection.rollback()
                check(True, "database rejects negative inventory")
            else:
                connection.rollback()
                check(False, "database rejects negative inventory")
        print(f"ALL {checks} CORE CHECKS PASSED", flush=True)
    finally:
        with psycopg.connect(DB_URL) as connection:
            ids = [r[0] for r in connection.execute("SELECT id FROM users WHERE email=ANY(%s)",
                                                   (emails,)).fetchall()]
            if ids:
                connection.execute("DELETE FROM reservations WHERE student_id=ANY(%s) "
                                   "OR food_batch_id IN (SELECT id FROM food_batches "
                                   "WHERE provider_id=ANY(%s))", (ids, ids))
                connection.execute("DELETE FROM food_batches WHERE provider_id=ANY(%s)", (ids,))
                connection.execute("DELETE FROM users WHERE id=ANY(%s)", (ids,))
        print("Removed verification records", flush=True)


if __name__ == "__main__":
    main()
