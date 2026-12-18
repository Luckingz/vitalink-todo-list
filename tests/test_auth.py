"""Authentication QA tests (Owners: Bernard & Kephar Moses)."""

from sqlalchemy import func, select

from app.models import User


def test_signup_creates_user_with_hashed_password(client, db):
    """New user can sign up; password is never stored in plaintext."""
    response = client.post(
        "/auth/register",
        data={
            "email": "  New.User@Example.COM  ",
            "username": "NewUser",
            "password": "Password123!",
        },
        follow_redirects=False,
    )

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/auth/login")

    user = db.session.scalar(
        select(User).where(User.email == "new.user@example.com")
    )
    assert user is not None
    assert user.username == "newuser"
    assert user.password_hash != "Password123!"
    assert user.check_password("Password123!")


def test_signup_rejects_duplicate_email_and_username(client, db, make_user):
    """Duplicate accounts are rejected with clear, field-specific errors."""
    make_user(email="alice@example.com", username="alice")

    duplicate_email = client.post(
        "/auth/register",
        data={
            "email": "alice@example.com",
            "username": "different",
            "password": "Password123!",
        },
    )
    assert duplicate_email.status_code == 200
    assert "email already exists" in duplicate_email.get_data(as_text=True)

    duplicate_username = client.post(
        "/auth/register",
        data={
            "email": "different@example.com",
            "username": "ALICE",
            "password": "Password123!",
        },
    )
    assert duplicate_username.status_code == 200
    assert "username is already taken" in duplicate_username.get_data(as_text=True)

    count = db.session.scalar(select(func.count()).select_from(User))
    assert count == 1


def test_signup_validation_errors(client):
    """Empty, malformed and weak registrations show clear errors."""
    empty = client.post("/auth/register", data={})
    empty_text = empty.get_data(as_text=True)
    assert empty.status_code == 200
    assert "Email is required" in empty_text
    assert "Password is required" in empty_text
    assert "Username is required" in empty_text

    bad_email = client.post(
        "/auth/register",
        data={"email": "not-an-email", "username": "someone", "password": "Password123!"},
    )
    assert "valid email address" in bad_email.get_data(as_text=True)

    short_password = client.post(
        "/auth/register",
        data={"email": "short@example.com", "username": "shorty", "password": "short"},
    )
    assert "at least 8 characters" in short_password.get_data(as_text=True)

    spaced_username = client.post(
        "/auth/register",
        data={
            "email": "space@example.com",
            "username": "two words",
            "password": "Password123!",
        },
    )
    assert "cannot contain spaces" in spaced_username.get_data(as_text=True)


def test_signup_rejects_overlong_password(client):
    """Passwords beyond bcrypt's 72-byte limit are rejected clearly."""
    response = client.post(
        "/auth/register",
        data={"email": "long@example.com", "username": "longpass", "password": "a" * 73},
    )
    assert response.status_code == 200
    assert "Password is too long" in response.get_data(as_text=True)


def test_login_and_logout_session_persistence(client, db, make_user):
    """Registered user can log in, persist across requests, and log out."""
    user = make_user(email="alice@example.com", username="alice")

    response = client.post(
        "/auth/login",
        data={"identifier": "alice@example.com", "password": "Password123!"},
        follow_redirects=False,
    )
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/")

    with client.session_transaction() as session:
        assert session.permanent is True
        assert session["_user_id"] == str(user.id)

    dashboard = client.get("/")
    assert dashboard.status_code == 200
    assert b"My To-Do Lists" in dashboard.data

    created = client.post(
        "/lists", data={"name": "Persisted list"}, follow_redirects=True
    )
    assert created.status_code == 200
    assert b"Persisted list" in created.data

    refreshed = client.get("/")
    assert b"Persisted list" in refreshed.data

    logged_out = client.post("/auth/logout", follow_redirects=False)
    assert logged_out.status_code == 302
    assert logged_out.headers["Location"].endswith("/auth/login")

    protected = client.get("/", follow_redirects=False)
    assert protected.status_code == 302
    assert "/auth/login" in protected.headers["Location"]


def test_login_rejects_wrong_password_and_unknown_user(client, make_user):
    """Login failures are clear but do not reveal whether an account exists."""
    make_user(email="alice@example.com", username="alice")

    wrong_password = client.post(
        "/auth/login",
        data={"identifier": "alice@example.com", "password": "WrongPassword!"},
    )
    assert wrong_password.status_code == 200
    assert "Invalid email/username or password" in wrong_password.get_data(
        as_text=True
    )

    unknown_user = client.post(
        "/auth/login",
        data={"identifier": "nobody@example.com", "password": "Password123!"},
    )
    assert unknown_user.status_code == 200
    assert "Invalid email/username or password" in unknown_user.get_data(
        as_text=True
    )


def test_login_accepts_username_case_insensitively(client, make_user):
    """Either email or username works, regardless of casing."""
    make_user(email="bob@example.com", username="bob")

    response = client.post(
        "/auth/login",
        data={"identifier": "BOB", "password": "Password123!"},
        follow_redirects=False,
    )
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/")


def test_login_requires_both_fields(client):
    """Empty login fields show a clear error."""
    response = client.post("/auth/login", data={"identifier": "", "password": ""})
    assert response.status_code == 200
    assert "Enter your email or username and password" in response.get_data(
        as_text=True
    )


def test_login_blocks_external_next_redirects(client, make_user):
    """The `next` parameter may only redirect to a local path."""
    make_user(email="alice@example.com", username="alice")

    external = client.post(
        "/auth/login?next=https://evil.example/steal",
        data={"identifier": "alice@example.com", "password": "Password123!"},
        follow_redirects=False,
    )
    assert external.status_code == 302
    assert "evil.example" not in external.headers["Location"]
    assert external.headers["Location"].endswith("/")
    client.post("/auth/logout")

    protocol_relative = client.post(
        "/auth/login?next=//evil.example/steal",
        data={"identifier": "alice@example.com", "password": "Password123!"},
        follow_redirects=False,
    )
    assert protocol_relative.status_code == 302
    assert "evil.example" not in protocol_relative.headers["Location"]
    client.post("/auth/logout")

    local = client.post(
        "/auth/login?next=/lists",
        data={"identifier": "alice@example.com", "password": "Password123!"},
        follow_redirects=False,
    )
    assert local.status_code == 302
    assert local.headers["Location"].endswith("/lists")


def test_signed_out_visitors_are_redirected_to_login(client):
    """A signed-out visitor cannot reach the dashboard."""
    response = client.get("/", follow_redirects=False)
    assert response.status_code == 302
    assert "/auth/login" in response.headers["Location"]
    assert "next=" in response.headers["Location"]

def test_signup_requires_username(client, db):
    """An email and password alone are not enough; a username is mandatory."""
    response = client.post(
        "/auth/register",
        data={"email": "nouser@example.com", "password": "Password123!"},
    )
    assert response.status_code == 200
    assert "Username is required" in response.get_data(as_text=True)
    assert db.session.scalar(select(func.count()).select_from(User)) == 0