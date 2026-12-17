"""Shared pytest fixtures for the QA & feature test suites (Owner: Kephar Moses)."""

import os

import pytest
from sqlalchemy.engine import make_url

from app import create_app
from app.extensions import db as _db
from app.models import User


def _guard_test_database() -> None:
    """Refuse to point the destructive test suite at a non-test database."""
    url = (os.environ.get("TEST_DATABASE_URL") or "").strip()
    if not url:
        return
    if url.startswith("postgres://"):
        url = "postgresql+psycopg://" + url[len("postgres://") :]
    elif url.startswith("postgresql://"):
        url = "postgresql+psycopg://" + url[len("postgresql://") :]

    parsed = make_url(url)
    database = parsed.database or ""
    # In-memory SQLite is created and discarded per test, so it is always safe.
    if parsed.get_backend_name() == "sqlite" and database in ("", ":memory:"):
        return
    if "test" not in database.lower():
        raise RuntimeError(
            "TEST_DATABASE_URL must point to a test database "
            "(its name must contain 'test')."
        )


_guard_test_database()


@pytest.fixture()
def app():
    """Create a fresh Flask application configured for testing."""
    app = create_app("testing")
    with app.app_context():
        _db.create_all()
        yield app
        _db.session.remove()
        _db.drop_all()


@pytest.fixture()
def client(app):
    """Return a Flask test client."""
    return app.test_client()


@pytest.fixture()
def db(app):
    """Return the SQLAlchemy database instance inside the active app context."""
    return _db


@pytest.fixture()
def make_user(db):
    """Create and persist a user with a known password."""

    def _make(
        email: str = "alice@example.com",
        username: str | None = "alice",
        password: str = "Password123!",
    ) -> User:
        user = User(
            email=email.strip().lower(),
            username=username.strip().lower() if username else None,
        )
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        return user

    return _make


@pytest.fixture()
def login(client):
    """Log a user in through the real login route."""

    def _login(identifier: str, password: str = "Password123!"):
        return client.post(
            "/auth/login",
            data={"identifier": identifier, "password": password},
            follow_redirects=False,
        )

    return _login
