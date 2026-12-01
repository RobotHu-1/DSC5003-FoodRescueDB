-- psql -X -v ON_ERROR_STOP=1 -d fresh_lab -f benchmark.sql
-- A new private schema and rollback keep existing application tables untouched.
BEGIN;
CREATE SCHEMA foodrescue_benchmark;
SET LOCAL search_path = foodrescue_benchmark;
\ir schema.sql
\ir indexes.sql
INSERT INTO users (email, full_name, password_hash, role)
SELECT 'user' || n || '@example.invalid', 'User ' || n, 'fixture',
       CASE WHEN n = 1 THEN 'PROVIDER' ELSE 'STUDENT' END::user_role
FROM generate_series(1, 1001) AS n ORDER BY n;

INSERT INTO food_batches (provider_id, title, quantity_total, quantity_available, unit,
                          pickup_location, pickup_start, pickup_end, status, created_by_user_id)
SELECT 1, 'Batch ' || n, 1000, 0, 'box', 'North counter',
       timestamptz '2026-01-01 10:00+00', timestamptz '2026-01-01 14:00+00', 'exhausted', 1
FROM generate_series(1, 100) AS n ORDER BY n;

INSERT INTO reservations (food_batch_id, student_id, status, created_at, updated_at,
                          collected_at, pickup_code, created_by_user_id)
SELECT 1 + (n-1)/1000, 2 + (n-1)%1000,
       CASE WHEN n%1000 = 0 THEN 'collected' ELSE 'expired' END::reservation_status,
       timestamptz '2025-12-25 00:00+00' + n * interval '1 second',
       CASE WHEN n%1000 = 0 THEN timestamptz '2026-01-01 11:00+00'
            ELSE timestamptz '2026-01-01 15:00+00' END,
       CASE WHEN n%1000 = 0 THEN timestamptz '2026-01-01 11:00+00' END,
       translate(lpad(n::text, 6, '0'), '01', 'AB'), 2 + (n-1)%1000
FROM generate_series(1, 100000) AS n ORDER BY n;

ANALYZE reservations;
SELECT version(), current_setting('block_size') AS block_bytes,
       current_setting('shared_buffers') AS shared_buffers;
SELECT status, count(*) FROM reservations GROUP BY status ORDER BY status;

-- Keep statistics, data, other indexes and planner settings fixed.
DROP INDEX ix_reservations_status_reserved;
\echo Without status index: warmup, then five measured runs
\ir benchmark_query.sql
\ir benchmark_query.sql
\ir benchmark_query.sql
\ir benchmark_query.sql
\ir benchmark_query.sql
\ir benchmark_query.sql
CREATE INDEX ix_reservations_status_reserved ON reservations (status, created_at DESC);
\echo With status index: warmup, then five measured runs
\ir benchmark_query.sql
\ir benchmark_query.sql
\ir benchmark_query.sql
\ir benchmark_query.sql
\ir benchmark_query.sql
\ir benchmark_query.sql
ROLLBACK;
