"""CampusHire Flask application factory."""
import logging

from flask import Flask, jsonify, request
from flask_jwt_extended import get_jwt_identity
from sqlalchemy.exc import SQLAlchemyError
from werkzeug.exceptions import HTTPException

from .api import register_blueprints
from .config import Config
from .extensions import cors, db, jwt, migrate
from .utils.responses import ApiError, failure


def create_app(config_object=None):
    app = Flask(__name__)
    app.config.from_object(config_object or Config)
    if isinstance(config_object, dict):
        app.config.update(config_object)

    _configure_logging(app)
    _init_extensions(app)
    register_blueprints(app)
    _register_error_handlers(app)
    _register_jwt_callbacks(app)
    _register_cli(app)

    @app.get("/api/health")
    def health():
        return jsonify({"success": True, "data": {"status": "ok", "service": "campushire-api"}})

    return app


def _configure_logging(app):
    if app.config.get("TESTING"):
        return
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )


def _init_extensions(app):
    db.init_app(app)
    jwt.init_app(app)
    migrate.init_app(app, db)
    cors.init_app(
        app,
        resources={r"/api/*": {"origins": app.config["CORS_ORIGINS"]}},
        supports_credentials=False,
    )


def _register_error_handlers(app):
    @app.errorhandler(ApiError)
    def handle_api_error(error):
        db.session.rollback()
        return failure(error.message, error.status, error.code, error.details)

    @app.errorhandler(413)
    def handle_too_large(error):
        limit = app.config.get("MAX_CONTENT_LENGTH", 5 * 1024 * 1024)
        return failure(
            f"Uploaded file is too large. Maximum size is {limit // (1024 * 1024)} MB.",
            413,
            "file_too_large",
        )

    @app.errorhandler(HTTPException)
    def handle_http_error(error):
        return failure(error.description, error.code, error.name.lower().replace(" ", "_"))

    @app.errorhandler(SQLAlchemyError)
    def handle_db_error(error):
        db.session.rollback()
        app.logger.exception("Database error on %s %s", request.method, request.path)
        return failure("A database error occurred. Please try again.", 500, "database_error")

    @app.errorhandler(Exception)
    def handle_unexpected(error):
        db.session.rollback()
        app.logger.exception("Unhandled error on %s %s", request.method, request.path)
        if app.config.get("TESTING"):
            raise error
        return failure("An unexpected error occurred.", 500, "internal_error")


def _register_jwt_callbacks(app):
    @jwt.expired_token_loader
    def expired_token(_header, _payload):
        return failure("Your session has expired. Please sign in again.", 401, "token_expired")

    @jwt.invalid_token_loader
    def invalid_token(reason):
        return failure("Invalid authentication token.", 401, "invalid_token", {"reason": reason})

    @jwt.unauthorized_loader
    def missing_token(reason):
        return failure("Authentication required.", 401, "authorization_required", {"reason": reason})

    @jwt.user_lookup_loader
    def user_lookup(_header, payload):
        from .models import User

        identity = payload.get("sub")
        return db.session.get(User, int(identity)) if identity else None


def _register_cli(app):
    @app.cli.command("seed")
    def seed_command():
        """Populate the database with realistic demonstration data."""
        import click

        from .seed import seed_data

        summary = seed_data()
        click.echo(summary)

    @app.cli.command("seed-reset")
    def seed_reset_command():
        """Drop all tables, recreate the schema and reseed demo data."""
        import click

        from .seed import seed_data

        summary = seed_data(reset=True)
        click.echo(summary)

    @app.cli.command("init-db")
    def init_db_command():
        """Create tables without running migrations (useful for quick demos)."""
        db.create_all()
        print("Database tables created.")
