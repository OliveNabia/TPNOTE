"""Transforme chaque erreur en réponse JSON avec le bon code HTTP."""
from flask import Flask
from werkzeug.exceptions import HTTPException

from .routes import UnsupportedMediaType
from .services import NotFoundError
from .validation import ValidationError


def register_error_handlers(app: Flask) -> None:
    @app.errorhandler(ValidationError)
    def handle_validation(error):
        return {"error": "Unprocessable Content", "details": error.errors}, 422

    @app.errorhandler(NotFoundError)
    def handle_not_found(error):
        return {"error": "Not Found", "details": [str(error)]}, 404

    @app.errorhandler(UnsupportedMediaType)
    def handle_media_type(error):
        return {"error": "Unsupported Media Type",
                "details": ["Content-Type must be application/json"]}, 415

    @app.errorhandler(HTTPException)
    def handle_http(error):
        return {"error": error.name, "details": [error.description]}, error.code