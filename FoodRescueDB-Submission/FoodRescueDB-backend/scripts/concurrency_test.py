"""Concurrency / integrity tests (JWT-authenticated)."""

import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.config import settings
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from uuid import uuid4

import psycopg

BASE = os.getenv("API_BASE_URL", "http://127.0.0.1:8000")
DB_URL = settings.database_url.replace("+psycopg", "")


def api(method, path, payload=None, token=None):
    body = None if payload is None else json.dumps(payload).encode()
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = Request(BASE + path, data=body, method=method, headers=headers)
    try:
        with urlopen(req, timeout=15) as r:
            return r.status, json.loads(r.read() or b"null")
    except HTTPError as e:
        raw = e.read()
        try:
            return e.code, json.loads(raw or b"null")
        except json.JSONDecodeError:
            return e.code, raw.decode()


def make_user(role, tag):
    email = f"{tag}_{uuid4().hex[:8]}@test.com"
    st, _ = api("POST", "/users", {
        "email": email, "full_name": tag, "password": "demopass123", "role": role,
    })
    assert st == 201, st
    st, d = api("POST", "/users/login", {
        "email": email, "password": "demopass123", "role": role,
    })
    assert st == 200, (st, d)
    return d["user"]["id"], d["access_token"]


def make_batch(provider_token, total):
    now = datetime.now(timezone.utc)
    st, d = api("POST", "/food-batches", {
        "title": f"test-{uuid4().hex[:6]}", "quantity_total": total,
        "unit": "box", "pickup_location": "test",
        "pickup_start": (now - timedelta(minutes=5)).isoformat(),
        "pickup_end": (now + timedelta(hours=3)).isoformat(),
    }, token=provider_token)
    assert st == 201, (st, d)
    return d["id"]


def main():
    pid, ptok = make_user("provider", "prov")
    batch_id = make_batch(ptok, total=2)
    students = [make_user("student", f"s{i}") for i in range(5)]

    def reserve(s):
        sid, stok = s
        return api("POST", "/reservations",
                   {"food_batch_id": batch_id}, token=stok)

    with ThreadPoolExecutor(max_workers=5) as ex:
        results = list(ex.map(reserve, students))

    ok = [r for r in results if r[0] == 201]
    assert len(ok) == 2, f"expected 2 success, got {len(ok)}"
    _, batch = api("GET", f"/food-batches/{batch_id}", token=ptok)
    assert batch["quantity_available"] == 0, batch["quantity_available"]
    print("PASS [1] concurrent no-oversell")

    # duplicate rejected
    sid, stok = students[0]
    b2 = make_batch(ptok, 3)
    s1, _ = api("POST", "/reservations", {"food_batch_id": b2}, token=stok)
    s2, _ = api("POST", "/reservations", {"food_batch_id": b2}, token=stok)
    assert s1 == 201 and s2 == 409, (s1, s2)
    _, after_duplicate = api("GET", f"/food-batches/{b2}", token=ptok)
    assert after_duplicate["quantity_available"] == 2, after_duplicate
    print("PASS [2] duplicate rejected; inventory rollback verified")

    # past deadline
    now = datetime.now(timezone.utc)
    st, b3 = api("POST", "/food-batches", {
        "title": "expired", "quantity_total": 5, "pickup_location": "x",
        "pickup_start": (now - timedelta(hours=3)).isoformat(),
        "pickup_end": (now - timedelta(hours=1)).isoformat(),
    }, token=ptok)
    s3, _ = api("POST", "/reservations", {"food_batch_id": b3["id"]}, token=stok)
    assert s3 == 409, s3
    print("PASS [3] past-deadline rejected")

    # collect: correct provider then single-use
    b4 = make_batch(ptok, 5)
    st, res = api("POST", "/reservations", {"food_batch_id": b4}, token=stok)
    assert st == 201, st
    c1, _ = api("POST", f"/reservations/{res['id']}/collect",
                {"pickup_code": res["pickup_code"]}, token=ptok)
    assert c1 == 200, c1
    c2, _ = api("POST", f"/reservations/{res['id']}/collect",
                {"pickup_code": res["pickup_code"]}, token=ptok)
    assert c2 == 409, c2
    print("PASS [4] collect single-use")

    # expired lazy update: reserve a future batch, force its deadline into the
    # past, then confirm the student's list shows it as expired.
    b5 = make_batch(ptok, 5)
    st, res5 = api("POST", "/reservations", {"food_batch_id": b5}, token=stok)
    assert st == 201, st
    conn = psycopg.connect(DB_URL)
    conn.execute(
        "UPDATE food_batches SET pickup_end = now() - interval '1 hour' WHERE id = %s",
        (b5,),
    )
    conn.commit()
    conn.close()
    st, resvs = api("GET", "/reservations", token=stok)
    assert st == 200
    target = [r for r in resvs if r["id"] == res5["id"]][0]
    assert target["status"] == "expired", target["status"]
    print("PASS [5] expired lazy update")

    print("\nALL CONCURRENCY TESTS PASSED")


if __name__ == "__main__":
    main()
