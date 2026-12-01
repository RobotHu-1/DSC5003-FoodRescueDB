# Database and Transaction Design

## Tables and integrity

The schema contains `users`, `food_batches` and `reservations`. Primary keys identify records; foreign keys link batches to providers and reservations to students and batches. Email addresses and pickup codes have uniqueness enforcement.

Database CHECK constraints require `quantity_total > 0` and `0 <= quantity_available <= quantity_total`. NOT NULL constraints protect required columns. PostgreSQL enums restrict role and status values. The database stores user roles as `STUDENT`, `PROVIDER` and `ADMIN`; the API exposes lowercase role values. Batch and reservation status values are lowercase in both layers.

Role membership, pickup-window ordering and required-text validation are enforced by the application. They are not additional database CHECK constraints. Creation-provenance foreign keys allow NULL. Provider and student owner references use `ON DELETE RESTRICT`; deleting a batch at database level cascades to its reservations. The API exposes no physical-delete operation.

## Atomic reservation

Reservation creation first executes a conditional `UPDATE ... RETURNING` on the batch. The conditions require an available status, at least one remaining portion and a future pickup deadline. The update subtracts one portion and marks the batch `exhausted` when inventory reaches zero.

The reservation is inserted in the same transaction. A successful insert commits both changes. A duplicate reservation, exhausted pickup-code retries or another failed transaction rolls back the inventory decrement. PostgreSQL coordinates concurrent updates on the same batch row; the implementation does not issue a separate `SELECT FOR UPDATE`.

`uq_reservation_student_batch` is a full unique index on `(student_id, food_batch_id)`. It applies to every reservation status, so collection and expiry do not permit a second reservation for the same batch.

## Pickup codes and collection

Pickup codes contain six characters drawn from `23456789ABCDEFGHJKMNPQRSTUVWXYZ`. The alphabet has 31 characters and excludes ambiguous symbols. The global unique constraint `uq_reservations_pickup_code` is the final collision safeguard. Insertion uses `ON CONFLICT DO NOTHING` for pickup-code collisions and retries at most three generated codes.

Collection uses an atomic conditional update that matches the reservation ID, code, `reserved` state, owning provider and pickup window. A successful update records `collected_at`. Concurrent attempts cannot both transition the same reservation from `reserved` to `collected`.

Provider and administrator responses mask pickup codes. Expiry is evaluated lazily during reservation listing and failed collection after the deadline. It does not restore stock or permit another reservation by the same student.

## Creation provenance

| Publication | `provider_id` | `created_by_user_id` | `acting_as_user_id` |
| --- | --- | --- | --- |
| Provider publishes | Provider | Provider | NULL |
| Administrator publishes for a provider | Selected provider | Administrator | Selected provider |

Reservations record the student as `created_by_user_id` and NULL as `acting_as_user_id`. Closing a batch preserves the original publication fields. These columns describe creation context, not a complete history of updates or administrative actions.

## Indexes

| Name | Columns or predicate | Purpose |
| --- | --- | --- |
| `ix_users_email` | Unique `email` | Account lookup and duplicate-email prevention |
| `uq_reservations_pickup_code` | Unique `pickup_code` | Global pickup-code uniqueness |
| `uq_reservation_student_batch` | Unique `(student_id, food_batch_id)` | One lifetime reservation per student per batch |
| `ix_batches_available_deadline` | `pickup_end` where `status = 'available'` | Deadline filtering within available batches |
| `ix_food_batches_status_pickup_end` | `(status, pickup_end)` | Status and deadline filtering |
| `ix_batches_provider_created` | `(provider_id, created_at DESC)` | Provider filtering and creation-time access |
| `ix_reservations_student_reserved` | `(student_id, created_at DESC)` | Student reservation history |
| `ix_reservations_status_reserved` | `(status, created_at DESC)` | Status-filtered reservation history |
| `ix_reservations_food_batch_id` | `food_batch_id` | Batch-to-reservation joins |

The provider and student composite indexes cover their leading owner columns, allowing redundant single-column indexes to be removed. Index names and definitions above match migration head `a1b2c3d4e5f6`. Their purpose describes the intended access pattern; no query-speed benchmark or universal index-use guarantee is claimed. The batch endpoint orders by pickup start, so its provider/creation index does not eliminate that sort.

## Migrations and compatibility

The eight Alembic migrations form one ordered chain. Keep the chain intact for a clean installation and supported upgrades. The `expired` enum migration retains the value on downgrade because PostgreSQL does not remove an individual enum member in place.

Back up existing data before migration. Historical migrations remove cancelled reservations and convert reservation representation. Previously overwritten creator data cannot be recovered from these tables. Review active batches whose owners are not providers before running acceptance tests; reassignment requires a confirmed business owner.
