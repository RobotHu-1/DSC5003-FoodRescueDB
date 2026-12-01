# FoodRescueDB Backend

The backend uses FastAPI, Pydantic, SQLAlchemy 2, PostgreSQL and Alembic. It provides JWT authentication, provider-owned food batches, one-portion reservations and pickup-code collection.

Follow the [root README](../README.md) for database creation, environment configuration, installation and demonstration accounts.

## Run

From this directory, after activating the backend virtual environment and configuring `.env`:

```bash
python -m alembic upgrade head
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Optional commands:

```bash
python -m scripts.seed_demo_data
python -m scripts.export_openapi
python -m scripts.create_admin --email admin@example.com --password YOUR_PASSWORD
```

The seed command is intended for a demonstration database. Administrator registration is not public. The export command writes `openapi.json` from the running code's schemas without starting an HTTP service.

## Configuration

| Variable | Meaning |
| --- | --- |
| `DATABASE_URL` | SQLAlchemy URL using the `postgresql+psycopg` driver |
| `JWT_SECRET` | Secret used to sign and verify HS256 access tokens |
| `JWT_EXPIRE_MINUTES` | Token lifetime; default 480 minutes |
| `CORS_ORIGINS` | JSON array of permitted frontend origins |

Protected endpoints require `Authorization: Bearer <JWT>`. Actor identity is obtained from the token and confirmed in the database. Atomic reservation and collection updates enforce business-state transitions; database constraints provide final inventory and uniqueness safeguards.

See the [API contract](../docs/API.md), [database design](../docs/DESIGN.md), [testing guide](../docs/TESTING.md) and [validation results](../docs/VALIDATION.md).
