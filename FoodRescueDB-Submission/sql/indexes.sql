CREATE UNIQUE INDEX ix_users_email ON users (email);
CREATE UNIQUE INDEX uq_reservation_student_batch ON reservations (student_id, food_batch_id);

CREATE INDEX ix_food_batches_status_pickup_end ON food_batches (status, pickup_end);
CREATE INDEX ix_batches_available_deadline ON food_batches (pickup_end) WHERE status = 'available';
CREATE INDEX ix_batches_provider_created ON food_batches (provider_id, created_at DESC);

CREATE INDEX ix_reservations_food_batch_id ON reservations (food_batch_id);
CREATE INDEX ix_reservations_student_reserved ON reservations (student_id, created_at DESC);
CREATE INDEX ix_reservations_status_reserved ON reservations (status, created_at DESC);
