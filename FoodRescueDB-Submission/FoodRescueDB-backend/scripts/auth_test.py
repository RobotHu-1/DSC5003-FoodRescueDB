"""JWT auth and authorization tests: 401/403, ownership, admin-on-behalf."""

import json
import os
from datetime import datetime, timedelta, timezone
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from uuid import uuid4

BASE = os.getenv("API_BASE_URL", "http://127.0.0.1:8000")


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


def login(email, role, password="demopass123"):
    st, d = api("POST", "/users/login", {
        "email": email, "password": password, "role": role,
    })
    assert st == 200, (st, d)
    return d["access_token"], d["user"]


def make_user(role, tag, token):
    st, d = api("POST", "/users", {
        "email": f"{tag}_{uuid4().hex[:8]}@test.com",
        "full_name": tag, "password": "demopass123", "role": role,
    }, token=token)
    # registration is public; but if called as admin token, still fine
    assert st == 201, (st, d)
    return d["id"]


def main():
    # Existing demo accounts + their tokens.
    student_tok, student = login("alice@demo.com", "student")
    provider_tok, provider = login("canteen@demo.com", "provider")
    admin_tok, admin = login("admin@demo.com", "admin", "adminpass123")

    # [1] role=student cannot publish a batch -> 403.
    st, d = api("POST", "/food-batches", {
        "title": "x", "quantity_total": 1, "pickup_location": "x",
        "pickup_start": (datetime.now(timezone.utc) + timedelta(hours=1)).isoformat(),
        "pickup_end": (datetime.now(timezone.utc) + timedelta(hours=2)).isoformat(),
    }, token=student_tok)
    assert st == 403, (st, d)
    print("PASS [1] student cannot publish (403)")

    # [2] student cannot collect -> 403.
    st, _ = api("POST", "/reservations/1/collect",
                {"pickup_code": "AAAAAA"}, token=student_tok)
    assert st == 403, st
    print("PASS [2] student cannot collect (403)")

    # [3] provider publishes a batch via token (no provider_id in body).
    st, batch = api("POST", "/food-batches", {
        "title": f"auth-{uuid4().hex[:6]}", "quantity_total": 10,
        "pickup_location": "counter",
        "pickup_start": (datetime.now(timezone.utc) + timedelta(hours=1)).isoformat(),
        "pickup_end": (datetime.now(timezone.utc) + timedelta(hours=3)).isoformat(),
    }, token=provider_tok)
    assert st == 201, (st, batch)
    assert batch["provider_id"] == provider["id"], "batch provider must be current user"
    assert batch["created_by_user_id"] == provider["id"], "created_by must be current user"
    print("PASS [3] provider publishes; created_by set")

    # [4] provider list only returns own batches.
    st, batches = api("GET", "/food-batches", token=provider_tok)
    assert st == 200
    assert all(b["provider_id"] == provider["id"] for b in batches), "provider must see own batches only"
    print(f"PASS [4] provider list filtered to own ({len(batches)} batches)")

    # [5] student reserves -> pickup code returned; created_by set.
    st, res = api("POST", "/reservations",
                  {"food_batch_id": batch["id"]}, token=student_tok)
    assert st == 201, (st, res)
    assert res["student_id"] == student["id"], "reservation student must be current user"
    assert res["created_by_user_id"] == student["id"]
    print("PASS [5] student reserves via token")

    # [6] student list only returns own reservations.
    st, resvs = api("GET", "/reservations", token=student_tok)
    assert st == 200
    assert all(r["student_id"] == student["id"] for r in resvs)
    print("PASS [6] student list filtered to own reservations")

    # [7] wrong provider cannot collect -> 403.
    p2_email = f"prov2_{uuid4().hex[:8]}@test.com"
    api("POST", "/users", {
        "email": p2_email, "full_name": "prov2", "password": "demopass123", "role": "provider",
    })
    p2_tok, _ = login(p2_email, "provider")
    st, _ = api("POST", f"/reservations/{res['id']}/collect",
                {"pickup_code": res["pickup_code"]}, token=p2_tok)
    assert st == 403, f"wrong provider should 403, got {st}"
    print("PASS [7] wrong provider cannot collect (403)")

    # [8] admin on-behalf-of: admin publishes for a provider.
    st, batch2 = api("POST", "/food-batches", {
        "title": f"onbehalf-{uuid4().hex[:6]}", "quantity_total": 5,
        "pickup_location": "lobby",
        "pickup_start": (datetime.now(timezone.utc) + timedelta(hours=1)).isoformat(),
        "pickup_end": (datetime.now(timezone.utc) + timedelta(hours=2)).isoformat(),
        "on_behalf_of_user_id": provider["id"],
    }, token=admin_tok)
    assert st == 201, (st, batch2)
    assert batch2["provider_id"] == provider["id"], "on_behalf_of should set provider"
    assert batch2["created_by_user_id"] == admin["id"], "created_by must be admin"
    assert batch2["acting_as_user_id"] == provider["id"], "acting_as must be target"
    print("PASS [8] admin on-behalf-of audit fields set")

    # [9] non-admin passing on_behalf_of -> 400.
    st, _ = api("POST", "/food-batches", {
        "title": "x", "quantity_total": 1, "pickup_location": "x",
        "pickup_start": (datetime.now(timezone.utc) + timedelta(hours=1)).isoformat(),
        "pickup_end": (datetime.now(timezone.utc) + timedelta(hours=2)).isoformat(),
        "on_behalf_of_user_id": provider["id"],
    }, token=provider_tok)
    assert st == 400, st
    print("PASS [9] non-admin on_behalf_of rejected (400)")

    print("\nALL AUTH TESTS PASSED")


if __name__ == "__main__":
    main()
