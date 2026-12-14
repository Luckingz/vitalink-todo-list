
from sqlalchemy import text
from app import create_app
from app.extensions import db

app = create_app()

with app.app_context():

    try:
        result = db.session.execute(
            text("SELECT current_database(), version()")
            )

        database_name, database_version = result.fetchone()

        print("Database connection successful!")
        print("Database:", database_name)
        print("PostgreSQL:", database_version)

    except Exception as error:
        db.session.rollback()

        print("Database connection failed!")
        print("Error:", error)
