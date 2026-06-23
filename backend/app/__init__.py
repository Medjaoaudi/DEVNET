import logging
from pathlib import Path

from flask import Flask, jsonify, redirect, send_from_directory
from flask_cors import CORS
from flasgger import Swagger
from werkzeug.exceptions import HTTPException

from app.config import Config
from app.exceptions import AppError
from app.extensions import init_db
from app.routes.auth import auth_bp
from app.routes.holidays import holidays_bp
from app.routes.patients import patients_bp
from app.routes.rendezvous import rendezvous_bp
from app.swagger import SWAGGER_CONFIG, SWAGGER_TEMPLATE

logger = logging.getLogger(__name__)


def create_app(config_overrides: dict | None = None) -> Flask:
    app = Flask(__name__)
    app.config.from_object(Config)
    if config_overrides:
        app.config.update(config_overrides)

    Path(app.config["UPLOAD_FOLDER"]).mkdir(parents=True, exist_ok=True)

    CORS(app)
    init_db(app)

    app.register_blueprint(auth_bp)
    app.register_blueprint(holidays_bp)
    app.register_blueprint(patients_bp)
    app.register_blueprint(rendezvous_bp)

    Swagger(app, config=SWAGGER_CONFIG, template=SWAGGER_TEMPLATE)

    @app.get("/")
    def health_check():
        return jsonify({"message": "API gestion rendez-vous active"})

    @app.get("/docs")
    def docs_redirect():
        return redirect("/docs/")

    @app.get("/uploads/<path:filename>")
    def serve_upload(filename):
        return send_from_directory(app.config["UPLOAD_FOLDER"], filename)

    register_error_handlers(app)
    return app


def register_error_handlers(app: Flask) -> None:
    @app.errorhandler(AppError)
    def handle_app_error(error: AppError):
        return jsonify({"message": error.message}), error.status_code

    @app.errorhandler(HTTPException)
    def handle_http_exception(error: HTTPException):
        return jsonify({"message": error.description}), error.code

    @app.errorhandler(Exception)
    def handle_unexpected_error(error: Exception):
        logger.exception("Unhandled server error: %s", error)
        return jsonify({"message": "Erreur interne du serveur."}), 500
