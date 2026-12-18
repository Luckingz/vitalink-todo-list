"""Application factory for the Vitalink To-Do List web app."""

import os

from dotenv import load_dotenv
from flask import Flask, jsonify, render_template
from flask_wtf.csrf import CSRFError
from werkzeug.middleware.proxy_fix import ProxyFix

from config import PLACEHOLDER_SECRET_KEYS, config_by_name
from app.extensions import bcrypt, csrf, db, limiter, login_manager, migrate


def create_app(config_name: str | None = None) -> Flask:
    """Create and configure the Flask application instance."""
    load_dotenv()

    app = Flask(__name__)
    default_env = (
        "production"
        if os.environ.get("VERCEL") == "1" or os.environ.get("VERCEL_ENV")
        else "development"
    )
    env_name = config_name or os.environ.get("FLASK_CONFIG") or default_env
    cfg = config_by_name.get(env_name, config_by_name["development"])
    app.config.from_object(cfg)

    if env_name == "production":
        secret_key = app.config.get("SECRET_KEY") or ""
        if secret_key in PLACEHOLDER_SECRET_KEYS or len(secret_key) < 32:
            raise RuntimeError(
                "SECRET_KEY must be a strong, random value of at least 32 characters "
                "in production."
            )
        if not app.config.get("SQLALCHEMY_DATABASE_URI"):
            raise RuntimeError("DATABASE_URL must be set in production.")
        # Respect X-Forwarded-* headers behind Render/Railway/Fly.io HTTPS proxies.
        app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1)

    _init_extensions(app)
    _register_blueprints(app)
    _register_error_handlers(app)
    _register_security_headers(app)

    @app.get("/health")
    def health_check():
        """Lightweight health endpoint for hosting platforms and smoke tests."""
        return jsonify({"status": "ok"}), 200

    return app


def _init_extensions(app: Flask) -> None:
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    bcrypt.init_app(app)
    csrf.init_app(app)
    limiter.init_app(app)

    # Import models so SQLAlchemy / Flask-Migrate discovers all tables.
    from app.models import Item, TodoList, User  # noqa: F401

    @login_manager.user_loader
    def load_user(user_id: str):
        try:
            return db.session.get(User, int(user_id))
        except (ValueError, TypeError):
            return None


def _register_blueprints(app: Flask) -> None:
    from app.auth import auth_bp
    from app.items import items_bp
    from app.lists import lists_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(lists_bp)
    app.register_blueprint(items_bp)


def _register_error_handlers(app: Flask) -> None:
    @app.errorhandler(400)
    @app.errorhandler(CSRFError)
    def bad_request(error):
        description = getattr(error, "description", None)
        return render_template("errors/400.html", reason=description), 400

    @app.errorhandler(403)
    def forbidden(_error):
        return render_template("errors/403.html"), 403

    @app.errorhandler(404)
    def not_found(_error):
        return render_template("errors/404.html"), 404

    @app.errorhandler(429)
    def rate_limited(_error):
        return render_template("errors/429.html"), 429

    @app.errorhandler(500)
    def internal_error(_error):
        db.session.rollback()
        return render_template("errors/500.html"), 500


def _register_security_headers(app: Flask) -> None:
    @app.after_request
    def add_security_headers(response):
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "DENY")
        response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        return response
