# The AI Times — Vercel deployment

Flask application configured for Vercel Functions and hosted PostgreSQL.

## Included deployment changes

- Keeps the existing Flask routes, models, services, templates, and UI.
- Uses Vercel's automatic Flask detection through the root `app.py`.
- Serves frontend assets from `public/static/` while retaining `/static/...` URLs.
- Uses PostgreSQL through SQLAlchemy and psycopg 3.
- Adds a protected `/api/cron/fetch-news` endpoint for daily news collection and personalized email notifications.
- Adds `/api/health` for a basic deployment check.
- Excludes local secrets, the SQLite database, and Python cache files from deployment.

## 1. Create a hosted PostgreSQL database

Create a PostgreSQL database with a provider of your choice. Copy its connection URL. Prefer a provider's pooled connection URL if it supplies one. The URL must be reachable from Vercel and should include SSL settings when required by the provider.

## 2. Configure Vercel environment variables

In Vercel: Project → Settings → Environment Variables, add these variables for Production (and Preview if needed):

| Name | Value |
| --- | --- |
| `SECRET_KEY` | A long, random secret used to sign Flask sessions |
| `DATABASE_URL` | Your hosted PostgreSQL connection URL |
| `MAIL_EMAIL` | Gmail address used to send OTP/news emails |
| `MAIL_PASSWORD` | Gmail App Password (not your normal account password) |
| `NEWSAPI_KEY` | Your NewsAPI key |
| `CRON_SECRET` | A separate long, random secret for the scheduled endpoint |

For PostgreSQL URLs beginning with `postgres://` or `postgresql://`, the app converts them to the psycopg 3 SQLAlchemy driver automatically.

Generate separate random values for `SECRET_KEY` and `CRON_SECRET`. Do not put real credentials in GitHub or in this ZIP.

## 3. Initialize PostgreSQL tables once

Set `DATABASE_URL` in your local shell (or copy `.env.example` to `.env` and fill it in locally), install dependencies, then run:

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS/Linux:
# source .venv/bin/activate
pip install -r requirements.txt
python scripts/init_db.py
```

This creates the `users` and `article` tables if they do not exist. `create_all()` does not migrate existing table structures; use a migration tool such as Alembic if your production schema later changes.

## 4. Deploy

1. Push this project to a private or public Git repository. Confirm `.env` and `instance/database.db` are not tracked.
2. Import the repository at https://vercel.com/new.
3. Vercel should detect Flask from `app.py` and `requirements.txt`; leave the Build Command and Output Directory at their defaults.
4. Add the environment variables listed above.
5. Deploy, then open `https://YOUR-PROJECT.vercel.app/api/health` and confirm it returns a successful status with `"database":"connected"`.

## 5. Daily news task

`vercel.json` schedules `/api/cron/fetch-news` once per day at 03:00 UTC (08:30 India Standard Time). Vercel sends the configured cron authorization token; the route rejects requests without the matching `CRON_SECRET`.

The job calls NewsAPI and sends personalized emails. Its execution time depends on NewsAPI response times and the number of subscribed users. If the job exceeds your Vercel function duration limit, move news fetching/email delivery to a dedicated background worker or queue rather than starting APScheduler inside a serverless function.

## Local development

Copy `.env.example` to `.env`, fill in the variables, install requirements, initialize the database, and run:

```bash
python app.py
```

The local SQLite fallback is available only when `DATABASE_URL`/`DB_URL` is absent outside Vercel. For production, always configure hosted PostgreSQL.
