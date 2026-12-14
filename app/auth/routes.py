"""Authentication routes (Owner: Bernard).

Brief requirements to implement on your feature branch (`feature/auth`):
1. A new user can sign up with an email (or username) and password.
2. A registered user can log in and log out.
3. Session persists across page refreshes until logout or expiry (`session.permanent = True`).
4. Signed-out visitors cannot see or reach any list data; they are sent to login.
5. Login and sign-up show clear errors for wrong credentials, duplicate accounts, and empty fields.
"""

from flask import flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required, logout_user

from app.auth import auth_bp


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    """Render and handle user registration."""
    if current_user.is_authenticated:
        return redirect(url_for("lists.dashboard"))

    if request.method == "POST":
        # TODO(Bernard): Validate email/username & password (non-empty, valid format,
        # duplicate check), create User with user.set_password(password), commit to db,
        # log user in or redirect to login with clear error/success flash messages.
        flash("Registration handler is not implemented yet.", "warning")

    return render_template("register.html")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    """Render and handle user login."""
    if current_user.is_authenticated:
        return redirect(url_for("lists.dashboard"))

    if request.method == "POST":
        # TODO(Bernard): Validate non-empty fields, look up User by email or username,
        # verify password with user.check_password(password), call login_user(user, remember=True),
        # set session.permanent = True, and redirect to `next` (validated as local path) or dashboard.
        flash("Login handler is not implemented yet.", "warning")

    return render_template("login.html")


@auth_bp.route("/logout", methods=["POST"])
@login_required
def logout():
    """Log out the current user and redirect to login."""
    logout_user()
    flash("You have been logged out.", "info")
    return redirect(url_for("auth.login"))
