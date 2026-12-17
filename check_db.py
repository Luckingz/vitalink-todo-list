from sqlalchemy import text

from app import create_app
from app.extensions import db

app = create_app()

with app.app_context():
    try:
        if db.engine.dialect.name == "sqlite":
            sqlite_version = db.session.execute(text("SELECT sqlite_version()")).scalar()
            print("Database connection successful!")
            print("Database:", db.engine.url.database or "sqlite")
            print("SQLite:", sqlite_version)
        else:
            result = db.session.execute(text("SELECT current_database(), version()"))
            database_name, database_version = result.fetchone()
            print("Database connection successful!")
            print("Database:", database_name)
            print("PostgreSQL:", database_version)
    except Exception as error:
        db.session.rollback()
        print("Database connection failed!")
        print("Error:", error)
