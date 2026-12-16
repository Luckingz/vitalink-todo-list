
from flask import Flask, render_template, jsonify

from config import Config
from app.extensions import db, migrate, csrf, login_manager
from flask_login import login_required, current_user


def create_app(test_config=None):

    app = Flask(__name__)

    # Load application configuration
    app.config.from_object(Config)

    if test_config:
        app.config.update(test_config)

    if not app.config.get("SECRET_KEY"):
        raise RuntimeError(
            "SECRET_KEY is missing. Configure it in your .env file."
        )

    if not app.config.get("SQLALCHEMY_DATABASE_URI"):
        raise RuntimeError(
            "DATABASE_URL is missing. Configure it in your .env file."
        )

    # Initialise extensions
    db.init_app(app)
    migrate.init_app(app, db)
    csrf.init_app(app)

    # Import User model
    from app.models.user import User

    # Configure Flask-Login
    login_manager.init_app(app)
    login_manager.login_view = "auth.login"
    login_manager.login_message = "Please log in to access this page."
    login_manager.login_message_category = "warning"

    # User loader
    @login_manager.user_loader
    def load_user(user_id):
        try:
            return db.session.get(User, int(user_id))
        except (ValueError, TypeError):
            return None

    # Register authentication Blueprint
    from app.auth import auth
    app.register_blueprint(auth)

    # Homepage
    @app.get("/")
    @login_required
    def home():
        return render_template("index.html", user=current_user)

    # Health check
    @app.get("/health")
    def health():
        return jsonify({
            "status": "success",
            "message": "To-Do List application is running."
        }), 200

    return app
