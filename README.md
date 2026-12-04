# Journal 2.0

A secure multi-user journal built as the product layer on top of the Journal API capstone.
FastAPI, PostgreSQL or SQLite, a server-rendered UI, per-user ownership checks, audit logging,
and an IDOR regression suite.

> **Demo only.** Use made-up entries. The local analysis is a deterministic heuristic, not an
> AI provider call.

## Why this project exists

The capstone API proved I could build and deploy a backend. Journal 2.0 answers the next
question: **what happens when real users share the app?**

- Every entry has an `owner_id`.
- Every read, analyze, and delete is scoped to the current user.
- User B gets a 404 when requesting User A's entry by ID.
- Logins and entry changes are written to an audit log.

## Features

- Login/logout with Argon2 password hashing.
- Signed HttpOnly session cookie, `SameSite=Lax`, CSRF token on every POST.
- Private entry list, create, detail, delete.
- Local analysis panel: sentiment, topics, word count, summary.
- Admin audit page.
- Security headers and a restrictive CSP.
- SQLite for local demos; PostgreSQL via Docker Compose.
- Tests for auth, CSRF, IDOR, and analysis.

## Quick start

```bash
cp .env.example .env
# Set SECRET_KEY, ALICE_PASSWORD, and BOB_PASSWORD
uv sync
uv run uvicorn app.main:app --reload --host 127.0.0.1 --port 8081
```

Open <http://127.0.0.1:8081> and sign in with the `ALICE_EMAIL` / `ALICE_PASSWORD` from
`.env`. The `BOB_*` account exists for the IDOR demo.

The first startup creates both users and three sample entries.

## IDOR demo

1. Sign in as Alice.
2. Create an entry. Note the `/entries/<id>` URL.
3. Sign out, sign in as Bob.
4. Open Alice's `/entries/<id>` URL directly.
5. You get **404**, and Alice's entry is absent from Bob's list.
6. Try `POST /entries/<id>/delete` as Bob — also 404.
7. Sign back in as Alice; the entry is still there.
8. Open **Audit** as Alice and show the login/create events.

The regression test is in `tests/test_idor.py`; it covers read and delete attempts.

## Architecture

```mermaid
flowchart LR
    user["Browser"] -->|"session + CSRF"| web["FastAPI + Jinja UI"]
    web --> auth["Auth / ownership checks"]
    auth --> db[("PostgreSQL / SQLite")]
    web --> analysis["Local analysis heuristic"]
    web --> audit["Audit log"]
```

## Security controls

| Control | Implementation |
|---|---|
| Password storage | Argon2 |
| Session | Signed HttpOnly cookie, `SameSite=Lax`, Secure + HSTS in production |
| CSRF | Per-session token on every state-changing form |
| Authorization | `owner_id` filter on list, read, analyze, and delete |
| IDOR regression | Read and delete attempts return 404 |
| XSS | Jinja autoescape, CSP, no user HTML |
| SQL injection | SQLAlchemy parameterised queries |
| Audit | Login, create, analyze, delete |
| Secrets | `.env` local, git-ignored; no key in the browser |

## Docker Compose

```bash
docker compose up --build
```

The app uses Postgres on host port `5435` and listens on `8081`.

## Tests

```bash
uv run pytest
uv run ruff check .
uv run pip-audit
```

## Relationship to the capstone

The original `journal-starter` repo remains the deployed API capstone. Journal 2.0 is the
product/security layer: it focuses on users, ownership, sessions, and audit rather than
reproducing the deployment pipeline. The same Postgres schema ideas apply; this demo uses its
own database so it can run without AWS.

## Roadmap

- Cognito/OIDC login instead of seeded local users.
- Entry search and pagination.
- Rate limiting on login and analysis.
- Soft delete and restore.
- Export entries as Markdown.
- Real LLM analysis behind a server-side key, with a local fallback.

## Disclaimer

This is a learning project. Do not store real secrets, customer data, or sensitive personal
entries. The local analysis is intentionally simple and should not be presented as an LLM.
