-- Bind the authenticated student as both owner and creator.
PREPARE insert_reservation(integer, integer, varchar) AS
INSERT INTO reservations (food_batch_id, student_id, pickup_code, status, created_by_user_id)
VALUES ($1, $2, $3, 'reserved', $2)
ON CONFLICT (pickup_code) DO NOTHING
RETURNING id;
