-- Bound parameter: batch id. Capture the request time once, as the API does.
PREPARE reserve_portion(integer) AS
UPDATE food_batches
SET quantity_available = quantity_available - 1,
    status = CASE WHEN quantity_available = 1 THEN 'exhausted'
                  ELSE 'available' END::food_batch_status,
    updated_at = now()
WHERE id = $1 AND status = 'available'
  AND quantity_available >= 1 AND pickup_end > now()
RETURNING id;
