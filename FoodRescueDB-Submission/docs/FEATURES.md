# Features and Permissions

## Permission matrix

| Operation | Student | Provider | Administrator |
| --- | --- | --- | --- |
| Public registration | Allowed | Allowed | Unavailable |
| Login | Allowed | Allowed | Allowed |
| Publish a batch | Unavailable | Own account | Must select a provider |
| List batches | Authenticated list; UI requests available batches | Own batches | All batches |
| Read a batch by ID | Allowed | Allowed | Allowed |
| Close an available batch | Unavailable | Own batches | Any batch |
| Reserve one portion | Own account | Unavailable | Unavailable |
| List or read reservations | Own reservations | Reservations for own batches | All reservations |
| Collect a reservation | Unavailable | Own batches, with code | Unavailable |
| List users | Unavailable | Unavailable | Allowed |
| Create an ordinary account | Public registration | Public registration | Uses the same student/provider registration endpoint |

Public registration accepts `student` and `provider` only. Administrator provisioning uses the backend command-line script. The administrator user-creation screen does not provide a separate privileged account-management API.

## Accounts

Users register with an email address, name, password and role. Login returns a JWT and safe profile fields. The API derives actor identity from the bearer token and confirms the account in the database. Password hashes are never included in user responses.

## Food batches

Providers publish a title, optional description, total quantity, unit, pickup location and pickup window. Required text is trimmed and validated; datetimes require timezone information. Administrators publish using `on_behalf_of_user_id` to identify the provider responsible for the batch.

Batch lists support status and availability filters. Provider lists remain restricted to their own batches. Batch detail reads are available to authenticated users. Closing an available batch stops further reservations and preserves its creation provenance. An authorized repeat close returns the closed record; exhausted batches cannot be closed.

## Reservations and collection

Each reservation allocates one portion. Each student may reserve a batch only once, including after collection or expiry. A successful reservation returns a six-character code generated from digits and uppercase letters, excluding `0`, `1`, `O`, `I` and `L`.

Only the student who owns the reservation receives its pickup code. Provider and administrator responses contain `pickup_code: null`. The owning provider must enter the code supplied by the student to collect the reservation. Collection requires `pickup_start <= current time < pickup_end` and succeeds only once.

Reservations may be made before the pickup window starts. Requests after the deadline are rejected. Listing reservations or attempting collection after the deadline marks eligible uncollected reservations as `expired`. No cancellation or inventory restoration operation is provided.

## Administration and dashboard

Administrators inspect users, batches and reservations, create ordinary accounts, publish for a provider, and close batches. They cannot reserve, collect, edit or delete business records through the API. The dashboard shows basic counts and status distributions using data available to the signed-in role.

## Implemented scope

The application does not provide provider approval, moderation, account suspension, reservation cancellation, password-reset email, an independent food-expiry field, allergen tracking, complete action logs or advanced analytics. The password-reset screen directs users to an administrator. The provenance fields record creation context only.
