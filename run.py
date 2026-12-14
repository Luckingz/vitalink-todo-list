"""WSGI entrypoint for local development and gunicorn production servers."""

from app import create_app

app = create_app()

if __name__ == "__main__":
    app.run()
