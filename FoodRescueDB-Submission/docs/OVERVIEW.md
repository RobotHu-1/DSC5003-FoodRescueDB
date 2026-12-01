# System Overview

FoodRescueDB coordinates campus surplus-food publication, reservation and collection. Its main workflow is a provider-owned batch, a student reservation for one portion, and a single collection verified by the provider.

## Architecture

The React browser application calls a FastAPI REST service. The service authenticates users with JWTs and accesses PostgreSQL through SQLAlchemy. Alembic manages the schema. The browser never connects directly to the database.

| Component | Technology | Responsibility |
| --- | --- | --- |
| Interface | React, TypeScript, Vite, Ant Design, Recharts | Forms, role-specific navigation, lists and basic dashboard charts |
| API | FastAPI, Pydantic, SQLAlchemy | Input validation, permissions and transactional business operations |
| Database | PostgreSQL 17 | Related records, constraints, indexes and durable storage |
| Migrations | Alembic | Ordered schema installation and upgrades |
| Authentication | PyJWT, Argon2id through pwdlib | Signed access tokens and password hashing |

## Data model

| Table | Purpose | Main attributes |
| --- | --- | --- |
| `users` | Accounts and roles | Email, name, password hash, role, creation time |
| `food_batches` | Provider-owned food offers | Provider, title, inventory, unit, location, pickup window, status |
| `reservations` | Student allocations and collection | Batch, student, pickup code, status, creation and collection times |

```mermaid
erDiagram
    USERS ||--o{ FOOD_BATCHES : provides
    USERS ||--o{ RESERVATIONS : reserves
    FOOD_BATCHES ||--o{ RESERVATIONS : contains
```

`food_batches.provider_id` identifies the provider and `reservations.student_id` identifies the student. Both business tables also contain optional `created_by_user_id` and `acting_as_user_id` references for creation provenance. Role membership is checked by the API; a foreign key alone does not enforce a user's role.

## State rules

| Record | Initial state | Transition | Trigger |
| --- | --- | --- | --- |
| Batch | `available` | `exhausted` | The last portion is reserved |
| Batch | `available` | `closed` | The owning provider or an administrator closes it |
| Reservation | `reserved` | `collected` | The owning provider verifies the code during the pickup window |
| Reservation | `reserved` | `expired` | A list request or collection attempt detects the elapsed pickup deadline |

Expiry is evaluated lazily; there is no scheduled expiry worker. Expired pickup windows prevent reservation and collection even if a batch still stores `available`. Reservation expiry does not restore inventory. Closing a batch does not cancel its existing reservations.

## Consistency and access

The API combines an atomic inventory update with a reservation insert in the same transaction. A unique student/batch index enforces one reservation per student per batch, including collected and expired reservations. A globally unique pickup code supports collection verification, while an atomic status transition prevents collection twice.

JWT identity and role checks restrict write operations. Student reservation queries remain restricted to that student, and provider reservation queries remain restricted to batches they own. Administrators can inspect records and publish for a selected provider, but cannot reserve or collect. Pickup codes are returned only to the owning student.

## Documentation

| Document | Purpose |
| --- | --- |
| [README](../README.md) | Installation, configuration, launch and demonstration accounts |
| [Features](FEATURES.md) | Permissions and supported behavior |
| [Database design](DESIGN.md) | Constraints, indexes, transactions and provenance |
| [API contract](API.md) | Endpoints, request examples and response rules |
| [User guide](USER_GUIDE.md) | Role-based demonstration steps |
| [Testing](TESTING.md) | Automated and manual acceptance procedures |
| [Validation](VALIDATION.md) | Executed checks and their limits |
