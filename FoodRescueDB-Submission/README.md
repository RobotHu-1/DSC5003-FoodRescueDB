# FoodRescueDB

FoodRescueDB is a campus surplus-food reservation system. Providers publish food batches, students reserve one portion and receive a pickup code, and the owning provider verifies collection during the pickup window. Administrators inspect records, publish on behalf of a selected provider, and close batches.

The application uses React, TypeScript and Ant Design for the interface, FastAPI and SQLAlchemy for the API, and PostgreSQL with Alembic for persistent storage and schema migrations.

## Database coursework

The [SQL lab](sql/README.md) includes the standalone schema, a reservation walkthrough, a two-session contention test and a reproducible index experiment. The default application setup below uses Alembic. See the [design notes](docs/DESIGN.md) for the mapping from business rules to tables and the [validation results](docs/VALIDATION.md) for measured evidence.

## Requirements

- Python 3.12 or later
- Node.js 18 or later and npm
- PostgreSQL 17, running locally or on an accessible server
- A PostgreSQL account allowed to create the application database and its schema

## Installation

### 1. Create the database

Use a PostgreSQL administration tool or run:

```bash
createdb -h localhost -U postgres foodrescue_db
```

### 2. Configure the backend

From `FoodRescueDB-backend`:

```bash
python -m venv .venv
```

Activate the environment using `.venv\Scripts\activate` on Windows or `source .venv/bin/activate` on Linux and macOS. Then install the pinned dependencies:

```bash
python -m pip install -r requirements.txt
```

Copy `.env.example` to `.env`. Set `DATABASE_URL` to the created database and replace `JWT_SECRET` with a random secret. A secret can be generated with:

```bash
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

Apply the database migrations, optionally initialize demonstration data, and start the API:

```bash
python -m alembic upgrade head
python -m scripts.seed_demo_data
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

The seed command creates missing demonstration accounts and 200 batches. Running it again preserves existing account passwords and does not duplicate demonstration batches. It is intended for a demonstration database.

### 3. Start the frontend

From `FoodRescueDB-frontend`, in a separate terminal:

```bash
npm ci
npm run dev
```

The frontend uses `http://127.0.0.1:8000` as the API address. To change it, copy the frontend `.env.example` to `.env` and set `VITE_API_BASE_URL`. Add the frontend origin to the backend `CORS_ORIGINS` setting when using a different host or port.

After completing installation, Windows users can run `start-all.bat` in the project root to start both services. PostgreSQL must already be running and migrations must already be applied. Stop the services with Ctrl+C in their terminal windows.

## Access

| Resource | Address |
| --- | --- |
| Web interface | http://localhost:5173 |
| Interactive API documentation | http://127.0.0.1:8000/docs |
| OpenAPI schema | http://127.0.0.1:8000/openapi.json |
| API process health | http://127.0.0.1:8000/health |

The health endpoint checks the API process. Use the verification scripts to check database connectivity and business operations.

### Demonstration accounts

| Role | Email | Password |
| --- | --- | --- |
| Student | alice@demo.com | demopass123 |
| Provider | canteen@demo.com | demopass123 |
| Administrator | admin@demo.com | adminpass123 |

Administrators cannot register publicly. An operator can provision an administrator from the backend directory:

```bash
python -m scripts.create_admin --email admin@example.com --password YOUR_PASSWORD
```

For an immediate collection demonstration, publish a batch with a pickup start a few minutes in the past and an end time in the future. Future pickup windows allow advance reservation, but collection must wait until the window starts. See [the user guide](docs/USER_GUIDE.md) for the complete demonstration sequence.

## Verification

With the API running and the backend `.env` configured, run these commands from `FoodRescueDB-backend`:

```bash
python -m scripts.verify_core
python -m scripts.smoke_test
python -m scripts.auth_test
python -m scripts.concurrency_test
```

The scripts and API must use the same `DATABASE_URL`. Set `API_BASE_URL` to test a different API address. Run the scripts against a dedicated test database: some scenarios update expired reservation statuses, and the supplementary authorization and concurrency scripts retain test records. The core and smoke scripts clean up their own generated records.

To build the frontend from `FoodRescueDB-frontend`:

```bash
npm run build
```

See [testing instructions](docs/TESTING.md) and [validation results](docs/VALIDATION.md) for coverage and execution limits.

## Project structure

| Path | Contents |
| --- | --- |
| `FoodRescueDB-backend/app` | Models, validation schemas, authentication and REST endpoints |
| `FoodRescueDB-backend/alembic` | Eight ordered database migrations |
| `FoodRescueDB-backend/scripts` | Demonstration data, administrator provisioning and verification |
| `FoodRescueDB-frontend/src` | Pages, role controls and API client |
| `docs` | Architecture, features, database design, API contract, user guide and testing |
| `start-all.bat` | Windows launcher for both services |

## Business rules and scope

Each student can reserve each batch once across all reservation statuses. A reservation always represents one portion. Inventory reduction and reservation insertion commit in one transaction; a failed insertion rolls back the inventory change. Only the owning provider can collect a reservation, using the student's code during the pickup window. Closing a batch stops new reservations while existing reservations remain collectable within their original pickup window.

The dashboard displays basic record counts and status distributions. Reservation cancellation, provider approval, moderation, password-reset email, allergen fields, an independent food-expiry field, complete action auditing and advanced analytics are outside the implemented scope. Creation provenance is recorded, but it is not a complete audit log.

Existing databases must be upgraded through Alembic. Back up an existing database before applying migrations: historical migrations change reservation representation and remove cancelled reservations. Historical creator information that has already been overwritten cannot be reconstructed from the current schema. Any active batch owned by a non-provider account requires a confirmed provider assignment before acceptance testing.
