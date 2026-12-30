# Gustavo

Gustavo is a desktop social media toolkit, starting with Threads and designed to grow into a social media Swiss knife. The first screen is a terminal-inspired Tkinter login shell.

## Run

Requires Python 3.10+ and Tkinter (often packaged separately by Linux distributions).

```sh
python3 main.py
```

The current login screen is a UI shell. It does not authenticate accounts or store passwords yet. The next step is to add a small HTTPS backend that verifies credentials and talks to Neon. A desktop client should not contain a production database password or connect to Neon with a privileged credential.

## Neon

Neon is hosted PostgreSQL, so Gustavo can use it for user profiles, connected social accounts, drafts, and scheduling metadata. Put the Neon connection string in the backend's environment as `DATABASE_URL`, with SSL required. Do not put it in the Tkinter app or commit it to Git. `.env.example` is a placeholder only.

For login, use a backend authentication flow (with password hashing and session/token handling) or a managed identity provider; keep Threads OAuth tokens encrypted on the backend. Neon stores application data but is not itself a complete end-user authentication service.

## Project shape

- `main.py` — Tkinter terminal-inspired sign-in screen
- `gustavo/` — app package and future backend/API integration boundary
