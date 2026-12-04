# Threat model

## Assets

- User entries and their ownership metadata.
- Session cookies and password hashes.
- Audit log integrity.
- The seeded demo accounts.

## Actors

- **Alice:** admin and entry owner.
- **Bob:** second user used to test cross-user access.
- **Attacker:** tries to read or modify another user's entries, or take over a session.

## Threats and mitigations

| Threat | Impact | Mitigation |
|---|---|---|
| IDOR on entry read | Another user's private entry leaked | Every query filters by `owner_id`; 404 on mismatch |
| IDOR on delete/analyze | Another user's entry changed or deleted | Same ownership-scoped query on POST routes |
| Session theft | Account takeover | HttpOnly cookie, SameSite=Lax, Secure + HSTS in production |
| CSRF | Unwanted create/delete | Per-session CSRF token on every POST |
| Credential stuffing | Account takeover | Argon2, generic login errors; rate limiting next |
| XSS | Session theft, UI manipulation | Jinja autoescape, CSP, no user HTML |
| SQL injection | Data disclosure/tampering | SQLAlchemy parameterised queries |
| Audit tampering | Lost accountability | Append-only app behavior; future hash chain |
| Secret leakage | Unauthorized AI/data access | No AI key in the browser; `.env` git-ignored |
| Enumeration | Discovery of valid users | Generic login error; no public registration |

## Residual risks

- No MFA on the app login yet.
- No rate limiting yet.
- Seeded passwords live in a local `.env`; change them before sharing the demo.
- No password reset flow.
- Audit log is append-only in the app but not cryptographically chained.
- The local analysis is a heuristic and can be wrong; it is labeled as such.

## Out of scope

- Multi-tenant organizations and team sharing.
- File attachments.
- Real LLM provider integration in the default demo.
- Compliance certification.
