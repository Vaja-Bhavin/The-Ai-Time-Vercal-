import os
from datetime import timedelta
from dotenv import load_dotenv

load_dotenv()


def _database_url():
    """Resolve a PostgreSQL URL for deployment, with SQLite for local development."""
    url = os.environ.get("DATABASE_URL") or os.environ.get("DB_URL")

    if not url:
        if os.environ.get("VERCEL"):
            raise RuntimeError(
                "DATABASE_URL is missing. Configure your hosted PostgreSQL URL "
                "in Vercel Project Settings > Environment Variables."
            )
        os.makedirs(os.path.join(os.path.dirname(__file__), "instance"), exist_ok=True)
        return "sqlite:///instance/database.db"

    # Use psycopg 3 explicitly; hosted providers commonly supply postgres:// URLs.
    if url.startswith("postgres://"):
        url = url.replace("postgres://", "postgresql+psycopg://", 1)
    elif url.startswith("postgresql://"):
        url = url.replace("postgresql://", "postgresql+psycopg://", 1)

    return url


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY")
    SQLALCHEMY_DATABASE_URI = _database_url()
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {
        "pool_pre_ping": True,
        "pool_recycle": 300,
    }

    PERMANENT_SESSION_LIFETIME = timedelta(days=30)
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = bool(os.environ.get("VERCEL"))

    MAIL_EMAIL = os.environ.get("MAIL_EMAIL")
    MAIL_PASSWORD = os.environ.get("MAIL_PASSWORD")
    NEWSAPI_KEY = os.environ.get("NEWSAPI_KEY")
    CRON_SECRET = os.environ.get("CRON_SECRET")
