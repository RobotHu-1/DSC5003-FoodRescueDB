# User Guide

## Start the application

Complete installation in the [root README](../README.md), including PostgreSQL, the backend environment, migrations and frontend dependencies. Start the API and frontend in separate terminals, or use the root `start-all.bat` on Windows after installation. Open `http://localhost:5173`.

Use the demonstration accounts listed in the README, or register student and provider accounts. Administrator accounts are provisioned by the backend script.

## Demonstrate publication and collection

1. Sign in as a provider and open **Publish batch**. Enter the title, quantity, unit, pickup location and pickup window. For immediate collection, choose a start a few minutes in the past and an end in the future.
2. Sign out and sign in as a student. Open **Food batches** and select **Reserve** on an available batch. Each reservation allocates one portion. Save the six-character pickup code.
3. Open **Reservations** as that student to view the code and reservation status again.
4. Sign in as the provider who owns the batch. Open **Reservations**, select **Collect**, and enter the student's code. Successful collection changes the status to `collected`. A second collection attempt is rejected.
5. Sign in as an administrator to inspect records. Publishing requires selecting a provider. Closing an available batch stops new reservations; existing reservations remain collectable within their original pickup window.

A future pickup window allows advance reservation, but collection is rejected before its start. After the deadline, new reservations and collection are rejected. Expired uncollected reservations are updated lazily when reservations are listed or collection is attempted.

## Role behavior

| Role | Available actions |
| --- | --- |
| Student | Browse batches, reserve one portion, view own reservations and pickup codes |
| Provider | Publish and close own batches, inspect their reservations and verify collection |
| Administrator | Inspect all lists, create ordinary accounts, publish for a selected provider and close batches |

Identity comes from the login token. Users do not manually enter an acting student or provider ID. Provider and administrator reservation responses hide pickup codes; the student must supply the code at collection.

The dashboard shows basic counts and status distributions. The **Users** screens are administrator-only. **Reset password** provides contact guidance and does not send an email. A **Cancel** button on a creation form returns to the list; it does not cancel an existing reservation.

## Common responses

| Response | Action |
| --- | --- |
| 400 | Check the selected role or provider delegation |
| 401 | Sign in again |
| 403 | Use an authorized account and verify the pickup code |
| 404 | Check that the record exists and belongs to the account where required |
| 409 | Check stock, duplicate reservations, batch state and pickup window |
| 422 | Correct the field identified in the validation message |

If the interface cannot reach the API, check that the backend is running and that `VITE_API_BASE_URL` and `CORS_ORIGINS` agree with the chosen host and port.
