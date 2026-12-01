# Running the SQL lab

Use PostgreSQL 17 and its command-line tools. Run the shell commands from this directory after setting the connection host, port and user for your local test cluster. The examples use two new databases named `fr_migrated` and `fr_sql`. Install the backend requirements for the Python checks.

## Two initialization paths

The default for the application is `python -m alembic upgrade head` from the backend directory, with `DATABASE_URL` and `JWT_SECRET` configured there. Keep using migrations for existing databases. For an **empty** database the following alternative installs the application objects at revision `a1b2c3d4e5f6` in one transaction.

```sh
createdb fr_sql
psql -X -v ON_ERROR_STOP=1 -1 -d fr_sql -f schema.sql -f indexes.sql
```

For comparison, create `fr_migrated`, point the backend at it and run the default migration command. Return here and run:

```sh
python compare_schema.py fr_migrated fr_sql
```

The comparison uses PostgreSQL's normalized schema dumps, including enums, columns, defaults, sequences and ownership by table columns, keys, constraints and index definitions. It omits privileges, object owners and the Alembic tracking table. To adopt an **already verified** SQL-initialized database into the migration workflow, point the backend at that database and run `python -m alembic stamp a1b2c3d4e5f6`, then `python -m alembic upgrade head`. Stamping only records a revision. It cannot repair an existing schema.

## Booking and rollback

Load the sample once, then run the walkthrough in a fresh psql session. The first reservation commits. The second attempt decrements the same batch and uses a new pickup code for the same student. The expected duplicate-key message identifies `uq_reservation_student_batch`. The script checks SQLSTATE 23505, explicitly rolls back and checks the resulting stock, status and reservation count. The fixture's password placeholders are for SQL demonstrations. For usable application accounts run the backend demo seed in its own database.

```sh
psql -X -v ON_ERROR_STOP=1 -1 -d fr_sql -f sample_data.sql
psql -X -v ON_ERROR_STOP=1 -d fr_sql -f demo_transaction.sql
psql -X -v ON_ERROR_STOP=1 -d fr_sql -f queries.sql
```

Set `DATABASE_URL` to a disposable database connection URL in the shell. The following test creates a uniquely named schema with fresh fixtures, opens two independent connections and removes the schema when finished.

```sh
python check_reservations.py
```

Both sessions use READ COMMITTED and the same prepared SQL as the walkthrough. A decrements the last portion, then inserts. B attempts the same UPDATE for a different student. The driver observes A in B's blocking-PID list before allowing A to commit. B wakes, rechecks the updated row, gets zero rows and rolls back without inserting. A missing wait, wrong constraint, extra reservation or incorrect balance fails the test. The fixed pickup codes make collision handling reproducible. The application generates random codes and tries at most three inserts after one successful decrement.

### Two psql sessions for the last portion

Use the same disposable database in two terminals. The single-session walkthrough uses the rice boxes, so the separate `Last portion` fixture is still available. Start `psql -X -v ON_ERROR_STOP=1 -d fr_sql` from this directory in both terminals. Run this setup in each session while the fixture's pickup window is open.

```sql
\i reserve_portion.sql
\i insert_reservation.sql
SELECT id AS batch FROM food_batches WHERE title = 'Last portion' \gset
```

1. In A, reserve the portion for Lee and keep the transaction open.

   ```sql
   SELECT id AS student FROM users WHERE email = 'lee@example.invalid' \gset
   BEGIN ISOLATION LEVEL READ COMMITTED;
   EXECUTE reserve_portion(:batch);
   EXECUTE insert_reservation(:batch, :student, 'DEMC22');
   ```

2. In B, start Pat's request. The stock update waits on A before the request reaches the student-specific insert.

   ```sql
   BEGIN ISOLATION LEVEL READ COMMITTED;
   EXECUTE reserve_portion(:batch);
   ```

3. In A, run `COMMIT;`. B's update now returns zero rows. In B, take the application's out-of-stock branch and check the committed result.

   ```sql
   ROLLBACK;
   SELECT b.quantity_available, b.status, count(r.id) AS reservations
   FROM food_batches b LEFT JOIN reservations r ON r.food_batch_id = b.id
   WHERE b.id = :batch
   GROUP BY b.id;
   ```

The result is `0 | exhausted | 1`. Each run consumes this fixture. For repeated demonstrations, start with a freshly initialized and seeded lab database or run `check_reservations.py`, which creates its own fixtures.

## Index experiment

```sh
psql -X -v ON_ERROR_STOP=1 -d fr_sql -f benchmark.sql
```

The script creates a private schema in a transaction, loads deterministic fixtures, runs ANALYZE and rolls back at the end. If that schema name already exists the script stops. The workload retrieves collected reservations for the admin list using the same ordering as the API. The experiment removes and restores only its status/time index. Each condition runs one warm-up and five measurements using the same query file. Read execution time and shared buffer hits/reads from the top plan node without adding child counts. The query measures database retrieval alone.
