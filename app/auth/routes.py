
from flask import render_template, redirect, url_for, flash, request
from sqlalchemy import or_
from sqlalchemy.exc import IntegrityError

from app.auth import auth
from app.extensions import db
from app.models.user import User

from flask_login import login_user, logout_user, login_required
from datetime import timedelta



@auth.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        # Collect form data
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        # Validate required fields
        if not username or not email or not password or not confirm_password:
            flash("All fields are required.", "danger")
            return render_template("auth/register.html")

        # Validate password confirmation
        if password != confirm_password:
            flash("Passwords do not match.", "danger")
            return render_template("auth/register.html")

        # Validate password length
        if len(password) < 8:
            flash("Password must contain at least 8 characters.", "danger")
            return render_template("auth/register.html")

        # Check whether username or email already exists
        existing_user = db.session.scalar(
            db.select(User).where(
                or_(
                    User.username == username,
                    User.email == email
                )
            )
        )

        if existing_user:
            if existing_user.username == username:
                flash("Username already exists.", "danger")
            else:
                flash("Email address already exists.", "danger")

            return render_template("auth/register.html")

        # Create new user
        user = User(
            username=username,
            email=email
        )

        # Hash password before storing it
        user.set_password(password)

        try:
            db.session.add(user)
            db.session.commit()

            flash(
                "Registration successful. You can now log in.",
                "success"
            )

            return redirect(url_for("auth.login"))

        except IntegrityError:
            db.session.rollback()
            flash(
                "Username or email already exists.",
                "danger"
            )

    return render_template("auth/register.html")





@auth.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        remember_me = request.form.get("remember_me") == "on"

        if not email or not password:
            flash("Email and password are required.", "danger")
            return render_template("auth/login.html")

        user = db.session.scalar(
            db.select(User).where(User.email == email)
        )

        if user is None or not user.check_password(password):
            flash("Invalid email address or password.", "danger")
            return render_template("auth/login.html")

        login_user(
            user,
            remember=remember_me,
            duration=timedelta(days=7)
        )

        flash("Login successful. Welcome back!", "success")

        return redirect(url_for("home"))

    return render_template("auth/login.html")




@auth.route("/logout", methods=["POST"])
@login_required
def logout():

    logout_user()

    flash("You have successfully logged out.", "success")

    return redirect(url_for("auth.login"))