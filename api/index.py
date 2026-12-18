"""Vercel serverless WSGI entrypoint for the Vitalink To-Do web app."""

from app import create_app

app = create_app()
