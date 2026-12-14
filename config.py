

import os
from pathlib import Path
from datetime import timedelta


from dotenv import load_dotenv

# Locate the project directory
BASE_DIR = Path(__file__).resolve().parent

# Load environment variables from the project root
load_dotenv(BASE_DIR / ".env")

class Config:
    # Security configuration
    SECRET_KEY = os.getenv("SECRET_KEY")

    # Database configuration
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL")

    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Database connection health
    SQLALCHEMY_ENGINE_OPTIONS = {
    "pool_pre_ping": True
    }

# Session configuration
PERMANENT_SESSION_LIFETIME = timedelta(days=7)

SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SECURE = (
os.getenv("COOKIE_SECURE", "False").lower() == "true"
)

SESSION_COOKIE_SAMESITE = "Lax"

# Application settings
DEBUG = os.getenv("FLASK_DEBUG", "False").lower() == "true"
