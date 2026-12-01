# API Contract

## Connection and authentication

The default API base URL is `http://127.0.0.1:8000`. Interactive documentation is at `/docs` and the live schema is at `/openapi.json`. To export a schema file from the backend directory, run `python -m scripts.export_openapi` after installing the dependencies and configuring the environment.

Register a student or provider, then call `POST /users/login` with `role`, `email` and `password`. Protected requests require `Authorization: Bearer <access_token>`. The API derives the actor from this token. Publication and reservation bodies do not supply an actor's `provider_id` or `student_id`.

```json
{
  "role": "student",
  "email": "alice@demo.com",
  "password": "demopass123"
}
```

The login response contains `access_token`, `token_type: "bearer"` and a safe `user` object. The frontend clears its local session and returns to login after an HTTP 401 response.

## Endpoints

| Method | Path | Access and request |
| --- | --- | --- |
| GET | `/health` | Public; API process health |
| POST | `/users` | Public student/provider registration |
| POST | `/users/login` | Public; role, email and password |
| GET | `/users` | Administrator; optional `role` filter |
| GET | `/users/{id}` | The account itself or an administrator |
| POST | `/food-batches` | Provider or administrator; publication body |
| GET | `/food-batches` | Authenticated; provider list restricted to own batches |
| GET | `/food-batches/{id}` | Authenticated batch detail |
| POST | `/food-batches/{id}/close` | Owning provider or administrator; body `{}` |
| POST | `/reservations` | Student; body `{"food_batch_id": 1}` |
| GET | `/reservations` | Authenticated; results restricted by role and ownership |
| GET | `/reservations/{id}` | Owning student, owning provider or administrator |
| POST | `/reservations/{id}/collect` | Owning provider; body `{"pickup_code": "ABC234"}` |

User registration requires `email`, `full_name`, `password` and `role`. A password must contain 8 to 128 characters. Public registration rejects the `admin` role with HTTP 400. Account listing is restricted, but the registration endpoint itself is public.

### Publication example

```json
{
  "title": "Surplus lunch boxes",
  "description": "Collect from the main canteen counter.",
  "quantity_total": 20,
  "unit": "box",
  "pickup_location": "Main Canteen Counter A",
  "pickup_start": "2030-01-01T12:00:00+08:00",
  "pickup_end": "2030-01-01T13:00:00+08:00"
}
```

Use appropriate current dates when demonstrating collection. `description` is optional and `unit` defaults to `serving`. An administrator must also supply `on_behalf_of_user_id` identifying an existing provider. Non-administrators cannot use that field. The API requires explicit timezone information and normalizes both datetimes to UTC. The end must be after the start, and total quantity must be between 1 and 100000.

### Query parameters

| Endpoint | Parameters | Ownership behavior |
| --- | --- | --- |
| `/users` | `role` | Administrator only |
| `/food-batches` | `status`, `provider_id`, `available_only` | Providers always receive their own batches; their `provider_id` filter does not override ownership |
| `/reservations` | `student_id`, `provider_id`, `status` | Filters narrow the role-restricted results and cannot broaden access |

Batch results are ordered by pickup start and ID. Reservation results are ordered by creation time and ID in descending order. The current endpoints return arrays without pagination.

## Types and response rules

| Type | Values |
| --- | --- |
| User role | `student`, `provider`, `admin` |
| Batch status | `available`, `exhausted`, `closed` |
| Reservation status | `reserved`, `collected`, `expired` |

`ReservationRead.pickup_code` is `string | null`: only the owning student receives the code. Provider and administrator responses, including successful collection responses, contain NULL. Both batch and reservation read objects include nullable `created_by_user_id` and `acting_as_user_id` fields.

A reservation is always one portion. No quantity or cancellation parameter is accepted as part of the supported reservation contract. Collection is permitted only during the pickup window and only while the reservation is `reserved`. Closing a batch stops new reservations but allows existing reservations to be collected within their original window.

## Errors

| Status | Meaning |
| --- | --- |
| 400 | Unsupported operation, such as public administrator registration or invalid delegation |
| 401 | Missing, invalid or expired authentication |
| 403 | Insufficient permission, incorrect provider or incorrect pickup code |
| 404 | Record missing or hidden by ownership rules |
| 409 | Duplicate reservation, unavailable inventory, closed batch or invalid collection state/window |
| 422 | Invalid request fields or query parameters |

Business errors normally use `{"detail": "message"}`. Validation errors use a `detail` array with field locations and messages. The frontend converts that array to readable text. The service has no reservation-cancellation, account-deletion, business-record-editing or password-reset-email endpoint.
