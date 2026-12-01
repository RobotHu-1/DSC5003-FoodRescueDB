"""Exercise the reservation SQL in a new private schema on a disposable PostgreSQL DB."""
from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import time
from uuid import uuid4

import psycopg
from psycopg import sql

ROOT = Path(__file__).resolve().parent


def source(name):
    return (ROOT / name).read_text(encoding="utf-8")


def require(condition, message):
    if not condition:
        raise AssertionError(message)
    print("PASS", message, flush=True)


def main():
    url = os.environ["DATABASE_URL"].replace("+psycopg", "")
    schema = "reservation_test_" + uuid4().hex
    with psycopg.connect(url, autocommit=True) as a, psycopg.connect(url, autocommit=True) as b:
        a.execute(f"CREATE SCHEMA {schema}")
        try:
            for db in (a, b):
                db.execute(f"SET search_path TO {schema}")
                db.execute("SET statement_timeout = '15s'")
            for name in ("schema.sql", "indexes.sql", "sample_data.sql"):
                a.execute(source(name))
            batches = dict(a.execute("SELECT title, id FROM food_batches"))
            students = dict(a.execute("SELECT full_name, id FROM users WHERE role = 'STUDENT'"))
            rice, last = batches["Rice boxes"], batches["Last portion"]
            lee, pat = students["Lee"], students["Pat"]
            for db in (a, b):
                db.execute(source("reserve_portion.sql"))
                db.execute(source("insert_reservation.sql"))

            def begin(db):
                db.execute("BEGIN ISOLATION LEVEL READ COMMITTED")

            def claim(db, batch):
                return db.execute(sql.SQL("EXECUTE reserve_portion({})").format(batch)).fetchone()

            def record(db, batch, student, code):
                stmt = sql.SQL("EXECUTE insert_reservation({}, {}, {})").format(batch, student, code)
                return db.execute(stmt).fetchone()

            def state(batch):
                return a.execute("""
                    SELECT quantity_available, status::text,
                           (SELECT count(*) FROM reservations WHERE food_batch_id = f.id)
                    FROM food_batches f WHERE id = %s
                """, (batch,)).fetchone()

            begin(a)
            require(claim(a, rice) == (rice,), "conditional UPDATE returns the batch")
            require(record(a, rice, lee, "DEMA22") is not None, "INSERT returns a reservation")
            a.execute("COMMIT")
            require(state(rice) == (1, "available", 1), "COMMIT persists stock and row")

            begin(a)
            require(claim(a, rice) == (rice,), "duplicate attempt provisionally consumes stock")
            try:
                record(a, rice, lee, "DEMB22")
            except psycopg.errors.UniqueViolation as error:
                require(error.diag.constraint_name == "uq_reservation_student_batch",
                        "distinct code hits lifetime student/batch uniqueness (23505)")
            else:
                raise AssertionError("database accepted duplicate reservation")
            a.execute("ROLLBACK")
            require(state(rice) == (1, "available", 1), "ROLLBACK restores quantity and status")

            begin(a)
            require(claim(a, last) == (last,), "session A claims the last portion")
            require(record(a, last, lee, "DEMA22") is None, "pickup-code collision returns no row")
            require(record(a, last, lee, "DEMC22") is not None, "fresh code succeeds without a second decrement")

            def compete():
                begin(b)
                result = claim(b, last)
                if result is not None:
                    record(b, last, pat, "DEMD22")
                    b.execute("COMMIT")
                else:
                    b.execute("ROLLBACK")
                return result

            with ThreadPoolExecutor(max_workers=1) as pool:
                waiting = pool.submit(compete)
                try:
                    deadline = time.monotonic() + 8
                    while not a.execute("SELECT pg_backend_pid() = ANY(pg_blocking_pids(%s))",
                                        (b.info.backend_pid,)).fetchone()[0]:
                        if waiting.done() or time.monotonic() >= deadline:
                            raise AssertionError("B did not block on A")
                        time.sleep(0.02)
                    print("PASS session B waits on session A", flush=True)
                finally:
                    a.execute("COMMIT")
                require(waiting.result() is None, "B rechecks the predicate and returns zero rows")
            require(state(last) == (0, "exhausted", 1), "one portion, one reservation, zero remaining")
            reports = a.execute(source("queries.sql"))
            require([row[1] for row in reports] == ["Rice boxes"], "browse excludes exhausted batch")
            history = reports.fetchall() if reports.nextset() else []
            require([(row[4], row[5]) for row in history] == [(last, "Campus Kitchen"), (rice, "Campus Kitchen")],
                    "student history traces both bookings to their batches and provider in order")
            require(reports.nextset() and reports.fetchall() == [], "inventory reconciliation has no mismatches")
            # Negative control: individually legal counts can still disagree across tables.
            begin(a)
            a.execute("UPDATE food_batches SET quantity_available = 2 WHERE id = %s", (rice,))
            reports = a.execute(source("queries.sql"))
            reports.nextset()
            reports.nextset()
            require([row[0] for row in reports] == [rice], "reconciliation detects an excess portion")
            a.execute("ROLLBACK")
        finally:
            for db in (a, b):
                if db.info.transaction_status != psycopg.pq.TransactionStatus.IDLE:
                    db.execute("ROLLBACK")
            a.execute(f"DROP SCHEMA {schema} CASCADE")


if __name__ == "__main__":
    main()
