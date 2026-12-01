# Validation Results

## Package checks on 30 November 2026

| Check | Result |
| --- | --- |
| Install all pinned backend requirements in an isolated Python 3.12 environment | Passed |
| Python source compilation | Passed for all 28 backend Python files |
| Alembic migration-chain inspection | Eight revisions, one head: `a1b2c3d4e5f6` |
| PostgreSQL offline schema SQL generation | Passed through migration head |
| OpenAPI generation and documented route comparison | All 13 operations matched |
| Required-text, quantity and timezone validation | Passed the exercised valid and invalid inputs |
| Argon2id hashing, JWT round trip and forged-token rejection | Passed |
| Pickup-code generation and role-based response masking | Passed |
| Declared inventory and reservation-uniqueness constraints | Checked against the model definitions |
| Submission language, file layout and local documentation links | Passed |
| Frontend `npm ci` and `npm run build` | Passed TypeScript checking and the Vite production build |

Offline SQL generation validates migration rendering, not execution against a database. The frontend build emitted an advisory bundle-size warning. No interactive page-by-page browser acceptance or Windows launcher execution is recorded here.

## PostgreSQL integration evidence

The bundled [integration log](validation-output.txt) records an execution against PostgreSQL 17.12 with the pinned backend requirements and an HTTP API connected to the same database. The following results are retained from that run. The PostgreSQL integration suites were not rerun during package preparation because this environment does not permit the server sockets required to start PostgreSQL.

| Recorded check | Recorded result |
| --- | --- |
| Clean database and `python -m alembic upgrade head` | All eight migrations completed |
| Demonstration initialization run twice | 200 batches retained without duplication |
| `python -m scripts.smoke_test` | Passed; 32 printed assertions |
| `python -m scripts.auth_test` | Passed; 9 cases |
| `python -m scripts.concurrency_test` | Passed; 5 cases |
| `python -m scripts.verify_core` | Passed; 45 checks |
| Final inventory reconciliation | No inconsistent batches |

The log records three successful reservations from 20 students competing for three portions, one successful reservation from ten duplicate requests, and one successful collection from eight attempts. It also records inventory rollback for a duplicate attempt while stock remains, rejected role/ownership violations, invalid time and text inputs, preserved creation provenance, and rejection of negative inventory.

## Reproduction and limits

Follow the [root README](../README.md), start PostgreSQL and the API, then run the module commands in the [testing guide](TESTING.md) against a dedicated database. The API and scripts must use the same `DATABASE_URL`; use `API_BASE_URL` for a non-default HTTP address.

These checks cover the specified cases and small concurrent workloads. They are not a production load benchmark or a query-efficiency benchmark. The application has no SQL View, scheduled expiry worker, complete action log, reservation-cancellation flow or advanced analytics. Historical creator information that was overwritten cannot be recovered from the current schema; review any active batch owned by a non-provider account before acceptance testing.
