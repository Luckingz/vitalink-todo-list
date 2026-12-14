import os
from datetime import timedelta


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

    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-only-insecure-secret-key-change-me")
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Session & cookie security
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = os.environ.get("SESSION_COOKIE_SECURE", "0") == "1"
    REMEMBER_COOKIE_HTTPONLY = True
    REMEMBER_COOKIE_SAMESITE = "Lax"
    REMEMBER_COOKIE_SECURE = SESSION_COOKIE_SECURE
    PERMANENT_SESSION_LIFETIME = timedelta(days=7)

    # CSRF & rate limiting
    WTF_CSRF_ENABLED = True
    RATELIMIT_HEADERS_ENABLED = True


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
    SESSION_COOKIE_SECURE = True
    REMEMBER_COOKIE_SECURE = True
    SQLALCHEMY_DATABASE_URI = _normalize_database_url(os.environ.get("DATABASE_URL"))


config_by_name = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
}
