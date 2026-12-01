-- PostgreSQL application schema at Alembic revision a1b2c3d4e5f6.
-- Apply schema.sql and indexes.sql together in one empty database transaction.
CREATE TYPE user_role AS ENUM ('STUDENT', 'PROVIDER', 'ADMIN');
CREATE TYPE food_batch_status AS ENUM ('available', 'exhausted', 'closed');
CREATE TYPE reservation_status AS ENUM ('reserved', 'collected', 'expired');

CREATE TABLE users (
    id serial PRIMARY KEY,
    email varchar(255) NOT NULL,
    full_name varchar(100) NOT NULL,
    password_hash varchar(255) NOT NULL,
    role user_role NOT NULL,
    created_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE food_batches (
    id serial PRIMARY KEY,
    provider_id integer NOT NULL REFERENCES users ON DELETE RESTRICT,
    title varchar(120) NOT NULL,
    description text,
    quantity_total integer NOT NULL,
    quantity_available integer NOT NULL,
    unit varchar(30) NOT NULL,
    pickup_location varchar(255) NOT NULL,
    pickup_start timestamptz NOT NULL,
    pickup_end timestamptz NOT NULL,
    status food_batch_status NOT NULL,
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now(),
    created_by_user_id integer REFERENCES users ON DELETE SET NULL,
    acting_as_user_id integer REFERENCES users ON DELETE SET NULL,
    CONSTRAINT ck_food_batches_available_range CHECK (quantity_available >= 0 AND quantity_available <= quantity_total),
    CONSTRAINT ck_food_batches_total_positive CHECK (quantity_total > 0)
);

CREATE TABLE reservations (
    id serial PRIMARY KEY,
    food_batch_id integer NOT NULL REFERENCES food_batches ON DELETE CASCADE,
    student_id integer NOT NULL REFERENCES users ON DELETE RESTRICT,
    status reservation_status NOT NULL,
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now(),
    collected_at timestamptz,
    pickup_code varchar(16) NOT NULL CONSTRAINT uq_reservations_pickup_code UNIQUE,
    created_by_user_id integer REFERENCES users ON DELETE SET NULL,
    acting_as_user_id integer REFERENCES users ON DELETE SET NULL
);
