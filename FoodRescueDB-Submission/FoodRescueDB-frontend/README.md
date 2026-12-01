# FoodRescueDB Frontend

The frontend uses React, TypeScript, Vite, Ant Design and Recharts. It calls the FastAPI REST API and never connects directly to PostgreSQL.

## Run and build

```bash
npm ci
npm run dev
npm run build
```

The interface is served at `http://localhost:5173`. The API defaults to `http://127.0.0.1:8000`; copy `.env.example` to `.env` and set `VITE_API_BASE_URL` to override it. Restart the Vite development server after changing environment values. For a production build, set the API address before running `npm run build`.

See the [root README](../README.md) for PostgreSQL, backend installation and demonstration accounts. `npm run preview` serves the generated build for local inspection; it is not a production hosting service.

## Behavior

Registration supports students and providers. Students reserve one portion and view their pickup codes. Providers publish and close their own batches and collect reservations using the student's code. Administrators inspect lists and select a provider when publishing. The dashboard shows basic counts and status distributions.

Pickup datetimes are sent with timezone information. Future windows allow advance reservation; collection must occur within the window. Validation errors are formatted as readable messages. The password-reset screen provides contact guidance and does not send email. There is no reservation-cancellation flow.

See the [user guide](../docs/USER_GUIDE.md), [permission matrix](../docs/FEATURES.md) and [API contract](../docs/API.md).
