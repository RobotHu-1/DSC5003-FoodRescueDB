# Testing Guide

## Environment

Use a dedicated PostgreSQL test database. Install the pinned backend dependencies, configure `.env`, apply `python -m alembic upgrade head`, and start the API. The test scripts and API must use the same `DATABASE_URL`. Run scripts from `FoodRescueDB-backend`; set `API_BASE_URL` to override `http://127.0.0.1:8000`.

Some requests lazily update expired reservations. The core and smoke scripts delete their generated records, while the supplementary authorization and concurrency scripts leave records behind. Do not use a live business database for acceptance testing.

## Automated suites

| Command | Coverage | Preparation and cleanup |
| --- | --- | --- |
| `python -m scripts.verify_core` | 45 checks covering workflow, permissions, input validation, concurrent reservations/collection and a database CHECK constraint | Creates random accounts; removes its generated records |
| `python -m scripts.smoke_test` | Registration, login, publication, reservation, code visibility, collection, concurrency and CORS | Creates random records; removes them |
| `python -m scripts.auth_test` | 9 role, ownership and delegation cases | Requires seeded demonstration accounts; retains test records |
| `python -m scripts.concurrency_test` | 5 inventory, duplicate, deadline, single-use and expiry cases | Creates test records and retains them |

Initialize the demonstration accounts before running `auth_test`:

```bash
python -m scripts.seed_demo_data
```

Run the suites sequentially. A successful core run ends with `ALL 45 CORE CHECKS PASSED`. See [validation results](VALIDATION.md) for execution evidence and limits.

## Critical consistency scenarios

| Scenario | Expected result |
| --- | --- |
| 20 students compete for 3 portions | Exactly 3 successful reservations and 17 conflicts; stock is 0 |
| 10 simultaneous requests by one student | Exactly 1 reservation; stock decreases once |
| Duplicate attempt while stock remains | HTTP 409 and no additional stock reduction |
| 8 simultaneous collection attempts | Exactly 1 succeeds |
| Another provider tries to collect | HTTP 403 |
| Student or administrator tries to collect | HTTP 403 |
| Provider or administrator reads a reservation | Pickup code is NULL |
| Missing or forged token | HTTP 401 |
| Blank required text or missing timezone | HTTP 422 |
| Close an administrator-delegated batch | Original creator and delegated provider are preserved |
| Set remaining inventory below zero | PostgreSQL rejects the update |

## SQL reproductions

Follow the [SQL lab](../sql/README.md) to compare a freshly migrated database with a standalone installation, exercise a successful reservation and duplicate rollback, observe two real sessions competing for stock, and capture repeated index plans. Run `queries.sql` after the walkthrough to see one student-history row and an empty inventory-mismatch result. Each automated reservation check raises on unexpected state. The schema comparator exits with a diff when the two databases disagree.

## Frontend build

From `FoodRescueDB-frontend`:

```bash
npm ci
npm run build
```

This runs TypeScript checking and the Vite production build. A bundle-size warning is advisory and does not indicate a failed build. Build success does not replace interactive browser testing.

## Manual acceptance

| Step | Action | Expected result |
| --- | --- | --- |
| 1 | Register or sign in as a student/provider | Correct dashboard and role-specific navigation |
| 2 | Provider publishes a batch | Batch appears with full initial stock |
| 3 | Student reserves | One portion allocated; six-character code shown |
| 4 | Provider enters the student's code during the pickup window | Reservation becomes `collected`; repeated collection fails |
| 5 | Administrator publishes for a selected provider | Batch belongs to that provider and records administrator creation |
| 6 | Provider or administrator closes an available batch | New reservations stop; prior reservations remain collectable during their window |
| 7 | Try early or expired collection | Request rejected without a successful collection |
| 8 | Supply blank required fields or invalid quantities | Readable validation messages |

Also verify that an expired or collected reservation never allows the same student to reserve the batch again. The database unique index applies across all reservation statuses. No manual acceptance result should be recorded as passed until that scenario has actually been exercised.
