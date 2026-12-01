-- Admin reservation list filtered by status, with the API's full row shape and tie-break.
EXPLAIN (ANALYZE, BUFFERS)
SELECT * FROM reservations
WHERE status = 'collected'
ORDER BY created_at DESC, id DESC;
