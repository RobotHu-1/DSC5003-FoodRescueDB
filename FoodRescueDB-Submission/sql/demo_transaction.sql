-- Run in one psql session on the fresh sample fixture. Leaves one committed reservation.
\set ON_ERROR_STOP on
\ir reserve_portion.sql
\ir insert_reservation.sql
SELECT id AS batch FROM food_batches WHERE title = 'Rice boxes' \gset
SELECT id AS student FROM users WHERE email = 'lee@example.invalid' \gset
BEGIN;
EXECUTE reserve_portion(:batch) \gset
EXECUTE insert_reservation(:batch, :student, 'DEMA22') \gset
COMMIT;

BEGIN;
EXECUTE reserve_portion(:batch) \gset
-- Accept exactly one expected statement error and save its SQLSTATE before rollback.
\set ON_ERROR_STOP off
EXECUTE insert_reservation(:batch, :student, 'DEMB22');
\set duplicate_state :SQLSTATE
\set ON_ERROR_STOP on
ROLLBACK;
SELECT 1 / (:'duplicate_state' = '23505')::int AS duplicate_rejected;
SELECT 1 / (count(*) = 1 AND min(quantity_available) = 1 AND bool_and(b.status = 'available'))::int
       AS rollback_restored_stock
FROM food_batches b JOIN reservations r ON b.id = r.food_batch_id
WHERE b.id = :batch;
DEALLOCATE reserve_portion;
DEALLOCATE insert_reservation;
