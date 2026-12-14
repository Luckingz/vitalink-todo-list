
from flask import (render_template, request, redirect, url_for, flash)

from flask_login import (login_user, logout_user, login_required, current_user)

from sqlalchemy import or_

from werkzeug.security import check_password_hash

from app.extensions import db

from app.models.user import User

from app.auth import auth_bp

from flask import session


# USER LOGIN
@auth_bp.route("/login", methods=["GET", "POST"])
def login():

    # Redirect already authenticated users
    if current_user.is_authenticated:
        return redirect(url_for("lists.dashboard"))

    if request.method == "POST":

        # Get login credentials
        identifier = request.form.get(
            "identifier", ""
        ).strip()

        password = request.form.get(
            "password", ""
        )

        # Validate empty fields
        if not identifier or not password:

            flash(
                "Email/username and password are required.",
                "danger"
            )

            return render_template("login.html")

        # Find user using email OR username
        user = User.query.filter(
            or_(
                db.func.lower(User.email) == identifier.lower(),
                db.func.lower(User.username) == identifier.lower()
            )
        ).first()

        # Verify account and password
        if user is None or not check_password_hash(
            user.password_hash,
            password
        ):

            flash(
                "Invalid email/username or password.",
                "danger"
            )

            return render_template("login.html")

        # Establish authenticated session
        session.permanent = True
        
        login_user(user)

        flash(
            "Login successful. Welcome back!",
            "success"
        )

        # Redirect to dashboard
        return redirect(
            url_for("lists.dashboard")
        )

    return render_template("login.html")


# USER LOGOUT
@auth_bp.route("/logout", methods=["POST"])
@login_required
def logout():

    logout_user()

    flash(
        "You have successfully logged out.",
        "success"
    )

    return redirect(url_for("auth.login"))
