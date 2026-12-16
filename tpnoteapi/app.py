"""Point d'entrée : assemble les morceaux de l'application."""
from flask import Flask

from .errors import register_error_handlers
from .repository import InMemoryRepository
from .routes import create_blueprint
from .services import SchoolService


def create_app() -> Flask:
    app = Flask(__name__)
    service = SchoolService(InMemoryRepository())
    app.register_blueprint(create_blueprint(service))
    register_error_handlers(app)
    return app