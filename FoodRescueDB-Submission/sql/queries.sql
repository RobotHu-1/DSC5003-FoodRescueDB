-- Student browse: only reservable batches, with provider names and stable pickup order.
SELECT b.id, b.title, p.full_name AS provider, b.quantity_available, b.pickup_end
FROM food_batches AS b JOIN users AS p ON p.id = b.provider_id
WHERE b.status = 'available' AND b.quantity_available > 0 AND b.pickup_end > now()
ORDER BY b.pickup_start, b.id;

-- Student history: trace each booking to the batch and the provider that owns it.
SELECT r.id, b.title, r.status, r.created_at, b.id AS batch_id, p.full_name AS provider
FROM reservations AS r
JOIN users AS s ON s.id = r.student_id
JOIN food_batches AS b ON b.id = r.food_batch_id
JOIN users AS p ON p.id = b.provider_id
WHERE s.email = 'lee@example.invalid'
ORDER BY r.created_at DESC, r.id DESC;

-- Inventory reconciliation: each reservation consumes one portion in any status.
-- LEFT JOIN retains batches with no reservations; a healthy database returns zero rows.
SELECT b.id, b.quantity_total, b.quantity_available, count(r.id) AS reserved_portions
FROM food_batches AS b LEFT JOIN reservations AS r ON r.food_batch_id = b.id
GROUP BY b.id
HAVING b.quantity_total - b.quantity_available <> count(r.id)
ORDER BY b.id;
