# Demo script — 2 minutes

## Setup

- Use the seeded Alice and Bob accounts.
- Have Alice's entry ID ready.
- Keep the audit page closed until the end.
- Use made-up entry text only.

## Script

### 0:00–0:15 — Context

“This is Journal 2.0. My capstone API had authentication-shaped problems: one user, no
ownership checks. This version adds real users, sessions, and per-entry authorization.”

### 0:15–0:35 — Alice creates an entry

- Sign in as Alice.
- Create an entry with work, struggle, and intention.
- Open the entry detail.
- Point out the local analysis panel.

### 0:35–1:00 — The IDOR attempt

- Copy the `/entries/<id>` URL.
- Sign out, sign in as Bob.
- Paste Alice's URL.
- Show the 404.
- Show that Bob's list does not contain Alice's entry.
- Try the delete form/endpoint as Bob; show 404.

### 1:00–1:20 — The regression test

- Open `tests/test_idor.py`.
- Show the read and delete assertions.
- Say: “This is the test that stops the bug from coming back.”

### 1:20–1:40 — Audit

- Sign back in as Alice.
- Open **Audit**.
- Show the login, create, and analyze events.

### 1:40–2:00 — Close

“The next step is rate limiting and Cognito/OIDC, but the core authorization boundary is
covered by tests. The repo has the threat model and the IDOR suite.”

## Interview talking points

- Authentication is not authorization.
- Scope every query by owner; return 404 rather than leaking existence.
- Test the negative case, not just the happy path.
- Keep the audit trail separate from the entry timeline.
- Do not ship a default admin password to a public demo.
