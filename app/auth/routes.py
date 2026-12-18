"""Authentication routes (Owner: Bernard).

Implements the scaffold's authentication contract:
1. Sign up with an email, optional username and password.
2. Log in and log out.
3. Persist the session across refreshes until logout or expiry.
4. Send signed-out visitors to the login page.
5. Show clear errors for invalid, duplicate or empty credentials.
"""

from urllib.parse import urlsplit

from email_validator import EmailNotValidError, validate_email
from flask import flash, redirect, render_template, request, session, url_for
from flask_login import current_user, login_required, login_user, logout_user
from sqlalchemy import func, or_, select
from sqlalchemy.exc import IntegrityError

from app.auth import auth_bp
from app.extensions import db, limiter
from app.models import User

MAX_EMAIL_LENGTH = 255
MAX_USERNAME_LENGTH = 80
MIN_PASSWORD_LENGTH = 8
MAX_PASSWORD_BYTES = 72  # bcrypt ignores anything beyond 72 bytes


def _safe_next_url(target: str | None) -> str | None:
    """Only allow same-site, absolute-path redirect targets."""
    if not target or "\\" in target:
        return None
    parsed = urlsplit(target)
    if parsed.scheme or parsed.netloc:
        return None
    if not target.startswith("/") or target.startswith("//"):
        return None
    return target


def _find_user(identifier: str) -> User | None:
    """Look a user up by email or username, case-insensitively."""
    needle = identifier.strip().lower()
    return db.session.scalar(
        select(User).where(
            or_(
                func.lower(User.email) == needle,
                func.lower(User.username) == needle,
            )
        )
    )


@auth_bp.route("/register", methods=["GET", "POST"])
@limiter.limit("5 per minute", methods=["POST"])
def register():
    """Render and handle user registration."""
    if current_user.is_authenticated:
        return redirect(url_for("lists.dashboard"))

    form = {"email": "", "username": ""}

    if request.method == "POST":
        raw_email = (request.form.get("email") or "").strip()
        raw_username = (request.form.get("username") or "").strip()
        password = request.form.get("password") or ""

        form = {"email": raw_email, "username": raw_username}
        errors: list[str] = []

        email = ""
        if not raw_email:
            errors.append("Email is required.")
        elif len(raw_email) > MAX_EMAIL_LENGTH:
            errors.append(f"Email must be at most {MAX_EMAIL_LENGTH} characters.")
        else:
            try:
                email = validate_email(
                    raw_email, check_deliverability=False
                ).normalized.lower()
            except EmailNotValidError:
                errors.append("Enter a valid email address.")

        username = raw_username.lower()
        if not username:
            errors.append("Username is required.")
        elif len(username) > MAX_USERNAME_LENGTH:
            errors.append(
                f"Username must be at most {MAX_USERNAME_LENGTH} characters."
            )
        elif any(character.isspace() for character in username):
            errors.append("Username cannot contain spaces.")

        if not password:
            errors.append("Password is required.")
        elif len(password) < MIN_PASSWORD_LENGTH:
            errors.append(
                f"Password must be at least {MIN_PASSWORD_LENGTH} characters."
            )
        elif len(password.encode("utf-8")) > MAX_PASSWORD_BYTES:
            errors.append("Password is too long (maximum 72 bytes).")

        if email and db.session.scalar(
            select(User.id).where(func.lower(User.email) == email)
        ):
            errors.append("An account with that email already exists.")
        if username and db.session.scalar(
            select(User.id).where(func.lower(User.username) == username)
        ):
            errors.append("That username is already taken.")

        if errors:
            for error in errors:
                flash(error, "error")
            return render_template("register.html", form=form), 200

        user = User(email=email, username=username)
        user.set_password(password)
        try:
            db.session.add(user)
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            flash("An account with that email or username already exists.", "error")
            return render_template("register.html", form=form), 200

        flash("Account created. Please log in.", "success")
        return redirect(url_for("auth.login"))

    return render_template("register.html", form=form)


@auth_bp.route("/login", methods=["GET", "POST"])
@limiter.limit("10 per minute", methods=["POST"])
def login():
    """Render and handle user login."""
    if current_user.is_authenticated:
        return redirect(url_for("lists.dashboard"))

    identifier_value = ""

    if request.method == "POST":
        identifier = (request.form.get("identifier") or "").strip()
        password = request.form.get("password") or ""
        identifier_value = identifier

        if not identifier or not password:
            flash("Enter your email or username and password.", "error")
            return render_template(
                "login.html", identifier=identifier_value
            ), 200

        user = _find_user(identifier)
        if user is None or not user.check_password(password):
            # Deliberately generic to avoid leaking which accounts exist.
            flash("Invalid email/username or password.", "error")
            return render_template(
                "login.html", identifier=identifier_value
            ), 200

        login_user(user, remember=True)
        session.permanent = True
        session.modified = True
        flash(f"Welcome back, {user.username or user.email}.", "success")

        destination = _safe_next_url(request.args.get("next"))
        return redirect(destination or url_for("lists.dashboard"))

    return render_template("login.html", identifier=identifier_value)


@auth_bp.route("/logout", methods=["POST"])
@login_required
def logout():
    """Log out the current user and redirect to login."""
    logout_user()
    flash("You have been logged out.", "info")
    return redirect(url_for("auth.login"))
