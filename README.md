# Flask App

A server-rendered Flask web application, structured with the application
factory pattern and blueprints so it's easy to grow. Includes user accounts,
a database-backed blog, a JSON API, and basic production hardening.

## Features

- **Pages** — Home, About, Contact (with server-side validation + flash messages)
- **Auth** — Register, log in, log out (Flask-Login + hashed passwords)
- **Blog** — Create/edit posts once logged in, public listing and detail pages
- **API** — `/api/v1/posts` and `/api/v1/posts/<slug>` (read-only JSON)
- **Health check** — `/health` for uptime/load-balancer probes
- **Hardening** — CSRF protection (Flask-WTF) on every form, security response
  headers, structured production logging, SECRET_KEY validation in prod

## Project structure

```
flask-app/
├── app/
│   ├── __init__.py          # App factory: extensions, blueprints, error handlers
│   ├── extensions.py        # db, login_manager, csrf singletons
│   ├── models.py            # User, Post (SQLAlchemy)
│   ├── main/                # Home / About / Contact / health check
│   ├── auth/                # Register / login / logout
│   ├── blog/                # Post list / detail / create / edit
│   ├── api/                 # Read-only JSON API (/api/v1)
│   ├── templates/
│   └── static/
│       ├── css/style.css
│       ├── js/main.js
│       └── img/
├── tests/
├── config.py                 # Environment-based configuration
├── wsgi.py                   # Entry point (flask run / gunicorn)
├── requirements.txt
├── requirements-dev.txt
├── .env.example
└── .gitignore
```

## Setup

```bash
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

pip install -r requirements-dev.txt   # includes test deps
cp .env.example .env                  # then edit SECRET_KEY
```

## Run

```bash
export FLASK_APP=wsgi.py
export FLASK_ENV=development
flask init-db      # creates app.db with the User/Post tables
flask run
```

Or directly:

```bash
python wsgi.py
```

Visit `http://127.0.0.1:5000`.

## Test

```bash
pytest
```

Tests run against an in-memory SQLite database (see `tests/conftest.py`).

## Production

Use gunicorn instead of the dev server, and set `FLASK_ENV=production`
with a real `SECRET_KEY` (the app raises on startup if it's missing):

```bash
export SECRET_KEY=$(python -c "import secrets; print(secrets.token_hex(32))")
export DATABASE_URL=postgresql://user:pass@host/dbname   # or leave unset for SQLite
flask init-db
gunicorn -w 4 -b 0.0.0.0:8000 wsgi:app
```

For schema changes beyond the first deploy, add `Flask-Migrate` (Alembic)
rather than relying on `init-db` / `create_all()`.

## Deploying to Vercel

This project uses Vercel's native Flask framework preset, which auto-detects
`wsgi.py` at the project root as the WSGI entrypoint — no `vercel.json` or
`api/` folder needed. (Don't add either: a custom rewrite/entrypoint fights
with the framework preset's own internal routing and breaks the deploy.)

1. In the Vercel project settings, set environment variables:
   - `SECRET_KEY` — required; the app refuses to boot without it in production.
   - `DATABASE_URL` — a managed Postgres URL (e.g. Vercel Postgres, Neon,
     Supabase). **Don't skip this**: without it, the app falls back to SQLite
     under `/tmp`, which is wiped on every cold start, so accounts and posts
     disappear unpredictably. Fine for a quick demo, not for real data.
2. Deploy: `vercel` (preview) or `vercel --prod` (production).

`wsgi.py` calls `db.create_all()` on cold start (when the `VERCEL` env var
is set) so tables exist without a separate migration step — acceptable for
this starter, but move to `Flask-Migrate` once the schema needs to evolve
without data loss.

## Adding a new page

1. Add a route in `app/main/routes.py` (or a new blueprint for a larger feature).
2. Add a template in `app/templates/` that extends `base.html`.
3. Add a link in `app/templates/base.html`'s nav if needed.

## Database

Models live in `app/models.py`. The `flask init-db` CLI command (registered
in `app/__init__.py`) creates tables via `db.create_all()` — fine for SQLite
and first deploys, but use `Flask-Migrate` for versioned schema changes in
a shared/production database.
