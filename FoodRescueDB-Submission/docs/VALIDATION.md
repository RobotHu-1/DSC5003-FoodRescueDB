# Validation Results

## SQL and application checks on 1 December 2026

Two fresh databases on one dedicated PostgreSQL 17.12 instance (64-bit Windows) were initialized independently. The backend used Python 3.14 and the pinned requirements. The [SQL lab](../sql/README.md) contains the reproduction commands.

| Check | Observed result |
| --- | --- |
| Eight live migrations versus standalone DDL | Public schema dumps matched. Adding a test index caused the comparator to exit 1 and name the extra index. Removing it restored the match. Stamping the verified standalone database and running upgrade head left it at `a1b2c3d4e5f6`. |
| Single-session SQL walkthrough | First reservation committed. The duplicate insert raised 23505 on `uq_reservation_student_batch`. ROLLBACK left one available portion and one reservation. |
| Two-session SQL and query checks | All 16 checks passed, including an observed blocking PID, zero rows returned by the waiting UPDATE, and one reservation for the last portion. The reconciliation query also detected a deliberately introduced extra portion. |
| [Two-terminal psql walkthrough](../sql/README.md#two-psql-sessions-for-the-last-portion) | Two independent psql processes ran the documented statements. B blocked on A before COMMIT, then updated zero rows. The final query returned `0 / exhausted / 1` for stock, batch status and reservation count. The [verification transcript](sql-regression-output.txt) includes the result and the batch-to-provider history check. |
| API and database regression | Two seed runs retained 200 demo batches. Smoke (32 printed checks), authorization (9), concurrency (5) and core (45) suites passed. Final reconciliation returned zero inconsistent batches. [Run output](sql-regression-output.txt) |
| Build and API schema | Backend sources compiled, OpenAPI exposed 13 operations, TypeScript and Vite production build passed. Vite issued its bundle-size advisory. Interactive browser acceptance was outside this run. |

### Status-filtered reservation history

The [benchmark](../sql/benchmark.sql) generated 1,001 users, 100 batches and 100,000 reservations. Every thousandth reservation was collected. This gives 100 matches (0.1%) spread over the table. The other 99,900 were expired. Each condition used the same SELECT, statistics and rows. Only the existing B-tree on `(status, created_at DESC)` changed. Each series below omits one warm-up. The server used 128 MB of shared buffers and 8 KiB blocks. [Full plans including warm-ups](index-plans.txt)

| Status/time index | Plan | Five execution times (ms) | Median (ms) | Shared hits / reads per measured run |
| --- | --- | --- | ---: | ---: |
| Absent | Sequential scan, then sort | 4.011, 4.056, 3.856, 3.599, 3.565 | 3.856 | 1,031 / 0 |
| Present | Index scan, then incremental sort | 0.070, 0.063, 0.049, 0.039, 0.050 | 0.050 | 103 / 0 |

The sequential scan visited all reservations and discarded 99,900. The index located the 100 qualifying rows and provided creation-time order. PostgreSQL still sorted for the ID tie-break. Buffer counts are inclusive execution-node accesses, separate from planning. These warm, single-client timings measure one selective read on synthetic data. Status distributions, cache conditions, write costs and concurrent API latency require separate measurements. The API also performs expiry maintenance when listing reservations.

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

## Earlier PostgreSQL integration evidence

The earlier [integration log](validation-output.txt) records an execution against PostgreSQL 17.12 with the pinned backend requirements and an HTTP API connected to the same database. The November package review retained the following results. The December rerun is reported above.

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

The API suites exercise the specified flows and small concurrent workloads. The application has no SQL View, scheduled expiry worker, complete action log, reservation-cancellation flow or advanced analytics. Historical creator information that was overwritten cannot be recovered from the current schema. Review any active batch owned by a non-provider account before acceptance testing.
