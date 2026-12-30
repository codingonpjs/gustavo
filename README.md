# Gustavo

Gustavo is a desktop social media toolkit, starting with Threads and designed to grow into a social media Swiss knife. The first screen is a terminal-inspired Tkinter login shell.

## Run locally

Requires Python 3.10+ and Tkinter (often packaged separately by Linux distributions).

```sh
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env and replace the DATABASE_URL example with your Neon connection string.
uvicorn backend.app:app --host 127.0.0.1 --port 8000
```

In another terminal, from the same project directory:

```sh
source .venv/bin/activate
python3 main.py
```

Use **CREATE ACCOUNT** once to register, then **SIGN IN**. The local API creates the 
`gustavo_users` table in Neon on startup and stores salted PBKDF2 password hashes.
The desktop app talks only to the local API; it never receives the Neon connection string.

## Neon

Neon is hosted PostgreSQL, so Gustavo can use it for user profiles, connected social accounts, drafts, and scheduling metadata. Put the Neon connection string in the backend's environment as `DATABASE_URL`, with SSL required. Do not put it in the Tkinter app or commit it to Git. `.env.example` is a template.

This first local login proves credentials against Neon. It does not yet issue persistent sessions or connect Threads accounts. For a distributed app, deploy the API over HTTPS, add session/token handling, and keep Threads OAuth tokens encrypted on the backend. Neon stores application data but is not itself a complete end-user authentication service.

## Project shape

- `main.py` — Tkinter terminal-inspired sign-in screen
- `backend/app.py` — local authentication API backed by Neon
- `gustavo/` — app package and future backend/API integration boundary

