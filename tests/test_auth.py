"""Authentication QA tests (Owners: Bernard & Kephar Moses).

Unskip and implement each test as authentication features land on `develop`.
"""

import pytest


@pytest.mark.skip(reason="Pending implementation by Bernard on feature/auth")
def test_signup_creates_user_with_hashed_password(client, db):
    """New user can sign up; password is never stored in plaintext."""


@pytest.mark.skip(reason="Pending implementation by Bernard on feature/auth")
def test_login_and_logout_session_persistence(client):
    """Registered user can log in, persist across requests, and log out."""


@pytest.mark.skip(reason="Pending implementation by Bernard on feature/auth")
def test_auth_validation_errors(client):
    """Clear errors shown for wrong credentials, duplicate accounts, and empty fields."""
