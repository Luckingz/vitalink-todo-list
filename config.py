import os
from datetime import timedelta

from dotenv import load_dotenv

# Load .env before the config classes read environment variables. Flask's CLI
# does this too, but `python run.py` and gunicorn import config.py directly.
load_dotenv()

DEFAULT_SECRET_KEY = "dev-only-insecure-secret-key-change-me"
PLACEHOLDER_SECRET_KEYS = frozenset(
    {DEFAULT_SECRET_KEY, "replace-with-a-random-secret-key"}
)


def _normalize_database_url(url: str | None) -> str | None:
    """Ensure PostgreSQL URLs use the psycopg v3 SQLAlchemy dialect."""
    if not url:
        return None
    if url.startswith("postgres://"):
        return url.replace("postgres://", "postgresql+psycopg://", 1)
    if url.startswith("postgresql://"):
        return url.replace("postgresql://", "postgresql+psycopg://", 1)
    return url


class BaseConfig:
    """Shared configuration defaults across all environments."""

    SECRET_KEY = os.environ.get("SECRET_KEY", DEFAULT_SECRET_KEY)
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {"pool_pre_ping": True, "pool_recycle": 300}
    MAX_CONTENT_LENGTH = 1 * 1024 * 1024

    # Session & cookie security
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    _secure_flag = os.environ.get(
        "SESSION_COOKIE_SECURE",
        os.environ.get("COOKIE_SECURE", "0"),
    ).lower()
    SESSION_COOKIE_SECURE = _secure_flag in ("1", "true", "yes")
    REMEMBER_COOKIE_HTTPONLY = True
    REMEMBER_COOKIE_SAMESITE = "Lax"
    REMEMBER_COOKIE_SECURE = SESSION_COOKIE_SECURE
    REMEMBER_COOKIE_DURATION = timedelta(days=7)
    PERMANENT_SESSION_LIFETIME = timedelta(days=7)
    SESSION_REFRESH_EACH_REQUEST = True

    # CSRF & rate limiting
    WTF_CSRF_ENABLED = True
    RATELIMIT_HEADERS_ENABLED = True
    # In-memory is fine for a single local process. Set a shared backend
    # (for example Redis) in production when running multiple workers.
    RATELIMIT_STORAGE_URI = os.environ.get("RATELIMIT_STORAGE_URI", "memory://")


class DevelopmentConfig(BaseConfig):
    """Local development configuration (PostgreSQL by default, SQLite fallback)."""

    DEBUG = True
    SQLALCHEMY_DATABASE_URI = (
        _normalize_database_url(os.environ.get("DATABASE_URL"))
        or "sqlite:///vitalink_dev.db"
    )


class TestingConfig(BaseConfig):
    """Automated QA/pytest configuration."""

    TESTING = True
    WTF_CSRF_ENABLED = False
    RATELIMIT_ENABLED = False
    SQLALCHEMY_DATABASE_URI = (
        _normalize_database_url(os.environ.get("TEST_DATABASE_URL"))
        or "sqlite:///:memory:"
    )


class ProductionConfig(BaseConfig):
    """Production HTTPS deployment configuration."""

    DEBUG = False
    # No fallback: production refuses to boot without a real secret (checked in create_app).
    SECRET_KEY = os.environ.get("SECRET_KEY")
    SESSION_COOKIE_SECURE = True
    REMEMBER_COOKIE_SECURE = True
    PREFERRED_URL_SCHEME = "https"
    SQLALCHEMY_DATABASE_URI = _normalize_database_url(
        os.environ.get("DATABASE_URL") or os.environ.get("POSTGRES_URL")
    )


config_by_name = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
}
