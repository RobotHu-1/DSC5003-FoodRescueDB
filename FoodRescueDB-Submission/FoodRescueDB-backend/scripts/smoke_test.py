"""End-to-end smoke test against a running FoodRescueDB API.

Creates uniquely named records, verifies the current JWT contract and removes
only those records afterward. Set API_BASE_URL and SMOKE_DATABASE_URL when the
defaults do not match the local environment.
"""

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.config import settings
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from uuid import uuid4

import psycopg


BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:8000")
DATABASE_URL = os.getenv(
    "SMOKE_DATABASE_URL",
    settings.database_url.replace("+psycopg", ""),
)
PASSWORD = "testpass123"


def request(method: str, path: str, payload=None, token=None, headers=None):
    body = None if payload is None else json.dumps(payload).encode()
    request_headers = {"Content-Type": "application/json", **(headers or {})}
    if token:
        request_headers["Authorization"] = f"Bearer {token}"
    req = Request(
        BASE_URL + path,
        data=body,
        method=method,
        headers=request_headers,
    )
    try:
        with urlopen(req, timeout=15) as response:
            raw = response.read()
            try:
                parsed = json.loads(raw or b"null")
            except json.JSONDecodeError:
                parsed = raw.decode() if raw else None
            return response.status, parsed, response.headers
    except HTTPError as error:
        raw = error.read()
        try:
            parsed = json.loads(raw or b"null")
        except json.JSONDecodeError:
            parsed = raw.decode()
        return error.code, parsed, error.headers


def expect(actual, expected, label):
    if actual != expected:
        raise AssertionError(f"{label}: expected {expected!r}, got {actual!r}")
    print(f"PASS {label}")


def register(email, full_name, role):
    status, user, _ = request(
        "POST",
        "/users",
        {
            "email": email,
            "full_name": full_name,
            "password": PASSWORD,
            "role": role,
        },
    )
    expect(status, 201, f"register {role} {full_name}")
    expect("password_hash" in user, False, "password hash hidden")
    return user


def login(email, role):
    status, response, _ = request(
        "POST",
        "/users/login",
        {"email": email, "password": PASSWORD, "role": role},
    )
    expect(status, 200, f"login {role}")
    return response["access_token"]


def cleanup(emails):
    with psycopg.connect(DATABASE_URL) as connection:
        with connection.cursor() as cursor:
            cursor.execute("SELECT id FROM users WHERE email = ANY(%s)", (emails,))
            user_ids = [row[0] for row in cursor.fetchall()]
            if not user_ids:
                return
            cursor.execute(
                "DELETE FROM reservations WHERE student_id = ANY(%s) "
                "OR food_batch_id IN ("
                "SELECT id FROM food_batches WHERE provider_id = ANY(%s))",
                (user_ids, user_ids),
            )
            cursor.execute(
                "DELETE FROM food_batches WHERE provider_id = ANY(%s)",
                (user_ids,),
            )
            cursor.execute("DELETE FROM users WHERE id = ANY(%s)", (user_ids,))


def main():
    marker = uuid4().hex[:12]
    provider_email = f"smoke-provider-{marker}@example.com"
    student_emails = [
        f"smoke-student-{index}-{marker}@example.com" for index in range(3)
    ]
    emails = [provider_email, *student_emails]

    try:
        status, body, _ = request("GET", "/health")
        expect((status, body), (200, {"status": "ok"}), "health check")

        provider = register(provider_email, "Smoke Provider", "provider")
        provider_token = login(provider_email, "provider")

        students = []
        student_tokens = []
        for index, email in enumerate(student_emails):
            students.append(register(email, f"Smoke Student {index}", "student"))
            student_tokens.append(login(email, "student"))

        status, _, _ = request("GET", "/users", token=student_tokens[0])
        expect(status, 403, "user directory blocked for student")

        now = datetime.now(timezone.utc)
        batch_payload = {
            "title": "Smoke Test Sandwiches",
            "description": "Automatically created and removed",
            "quantity_total": 3,
            "unit": "box",
            "pickup_location": "Test Counter",
            "pickup_start": (now - timedelta(minutes=5)).isoformat(),
            "pickup_end": (now + timedelta(hours=2)).isoformat(),
        }
        status, batch, _ = request(
            "POST", "/food-batches", batch_payload, token=provider_token
        )
        expect(status, 201, "food publication")
        expect(batch["provider_id"], provider["id"], "provider from JWT")
        expect(batch["quantity_available"], 3, "initial inventory")

        status, batches, _ = request(
            "GET",
            "/food-batches?available_only=true",
            token=student_tokens[0],
        )
        expect(status, 200, "food list")
        expect(
            any(item["id"] == batch["id"] for item in batches),
            True,
            "published batch listed",
        )

        status, reservation, _ = request(
            "POST",
            "/reservations",
            {"food_batch_id": batch["id"]},
            token=student_tokens[0],
        )
        expect(status, 201, "one-portion reservation")
        pickup_code = reservation["pickup_code"]
        expect(len(pickup_code), 6, "six-character pickup code")

        status, duplicate, _ = request(
            "POST",
            "/reservations",
            {"food_batch_id": batch["id"]},
            token=student_tokens[0],
        )
        expect(
            (status, duplicate["detail"]),
            (409, "Student already reserved this batch"),
            "lifetime duplicate blocked",
        )

        status, provider_list, _ = request(
            "GET", "/reservations", token=provider_token
        )
        expect(status, 200, "provider reservation list")
        provider_row = next(
            item for item in provider_list if item["id"] == reservation["id"]
        )
        expect(provider_row["pickup_code"], None, "code hidden in provider list")

        status, provider_detail, _ = request(
            "GET",
            f"/reservations/{reservation['id']}",
            token=provider_token,
        )
        expect(status, 200, "provider reservation detail")
        expect(provider_detail["pickup_code"], None, "code hidden in provider detail")

        status, collected, _ = request(
            "POST",
            f"/reservations/{reservation['id']}/collect",
            {"pickup_code": pickup_code},
            token=provider_token,
        )
        expect((status, collected["status"]), (200, "collected"), "collection")

        status, _, _ = request(
            "POST",
            f"/reservations/{reservation['id']}/collect",
            {"pickup_code": pickup_code},
            token=provider_token,
        )
        expect(status, 409, "pickup code single use")

        concurrent_payload = {
            **batch_payload,
            "title": "Concurrency Test",
            "quantity_total": 1,
        }
        status, concurrent_batch, _ = request(
            "POST",
            "/food-batches",
            concurrent_payload,
            token=provider_token,
        )
        expect(status, 201, "concurrency batch publication")

        def reserve_last(token):
            return request(
                "POST",
                "/reservations",
                {"food_batch_id": concurrent_batch["id"]},
                token=token,
            )[0]

        with ThreadPoolExecutor(max_workers=2) as executor:
            result_codes = sorted(executor.map(reserve_last, student_tokens[1:3]))
        expect(result_codes, [201, 409], "concurrent last-item reservation")

        status, final_batch, _ = request(
            "GET",
            f"/food-batches/{concurrent_batch['id']}",
            token=provider_token,
        )
        expect(
            (status, final_batch["quantity_available"], final_batch["status"]),
            (200, 0, "exhausted"),
            "concurrent inventory result",
        )

        status, _, cors_headers = request(
            "OPTIONS",
            "/users",
            headers={
                "Origin": "http://localhost:5173",
                "Access-Control-Request-Method": "POST",
            },
        )
        expect(
            (status, cors_headers.get("access-control-allow-origin")),
            (200, "http://localhost:5173"),
            "CORS preflight",
        )

        print("ALL SMOKE TESTS PASSED")
    finally:
        cleanup(emails)
        print("Cleaned up smoke-test records")


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(f"SMOKE TEST FAILED: {error}", file=sys.stderr)
        raise
