-- Run once on empty application tables. Password placeholders are for SQL-only fixtures.
INSERT INTO users (email, full_name, password_hash, role) VALUES
    ('kitchen@example.invalid', 'Campus Kitchen', 'fixture', 'PROVIDER'),
    ('lee@example.invalid', 'Lee', 'fixture', 'STUDENT'),
    ('pat@example.invalid', 'Pat', 'fixture', 'STUDENT');

INSERT INTO food_batches (provider_id, title, quantity_total, quantity_available,
                          unit, pickup_location, pickup_start, pickup_end, status, created_by_user_id)
SELECT id, title, portions, portions, 'box', 'North counter',
       now() - interval '1 hour', now() + interval '1 day', 'available', id
FROM users CROSS JOIN (VALUES ('Rice boxes', 2), ('Last portion', 1)) AS menu(title, portions)
WHERE email = 'kitchen@example.invalid';
