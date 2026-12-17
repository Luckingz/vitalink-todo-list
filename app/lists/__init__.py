"""Lists blueprint (Owner: LuckyME!)."""

from flask import Blueprint

lists_bp = Blueprint("lists", __name__)

from app.lists import routes  # noqa: E402, F401
