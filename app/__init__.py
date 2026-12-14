
from flask import Flask, render_template, jsonify

from config import Config

from app.extensions import (
    db,
    migrate,
    csrf
)


def create_app(test_config=None):

    app = Flask(__name__)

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

    # Homepage
    @app.get("/")
    def home():
        return render_template("base.html")

    # Health check
    @app.get("/health")
    def health():
        return jsonify({
            "status": "success",
            "message": "To-Do List application is running."
        }), 200

    return app