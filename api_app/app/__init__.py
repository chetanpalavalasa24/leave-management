from flask import Flask, jsonify, request

from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_jwt_extended import JWTManager
from flask_caching import Cache


db = SQLAlchemy()
migrate = Migrate()
jwt = JWTManager()
cache = Cache()


def create_app(config_override=None):

    app = Flask(__name__)

    from .config import Config

    app.config.from_object(Config)

    if config_override:
        app.config.update(config_override)

    missing_secrets = [
        key
        for key in ("SECRET_KEY", "JWT_SECRET_KEY")
        if not app.config.get(key)
    ]

    if missing_secrets:
        raise RuntimeError(
            "Set the required API secrets: "
            + ", ".join(missing_secrets)
        )

    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    cache.init_app(app)

    # Import database models
    from . import models

    # Import API blueprints
    from .routes.auth import auth_bp
    from .routes.leaves import leaves_bp

    # Register API blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(leaves_bp)

    # Configure application logging
    from .utils.logging_config import configure_logging

    configure_logging(app)

    # --------------------------------------
    # Home endpoint
    # --------------------------------------

    @app.route("/")
    def home():

        return jsonify({
            "message": "Employee Leave Management API",
            "status": "running"
        }), 200

    # --------------------------------------
    # Health check endpoint
    # --------------------------------------

    @app.route("/api/health")
    def health():

        return jsonify({
            "status": "success",
            "message": "API is working"
        }), 200

    # --------------------------------------
    # Missing JWT token
    # --------------------------------------

    @jwt.unauthorized_loader
    def missing_token(reason):

        app.logger.warning(
            "Unauthorized API access: path=%s",
            request.path
        )

        return jsonify({
            "message": "Authentication required",
            "error": reason
        }), 401

    # --------------------------------------
    # Invalid JWT token
    # --------------------------------------

    @jwt.invalid_token_loader
    def invalid_token(reason):

        app.logger.warning(
            "Invalid JWT token used: path=%s",
            request.path
        )

        return jsonify({
            "message": "Invalid authentication token"
        }), 422

    # --------------------------------------
    # Expired JWT token
    # --------------------------------------

    @jwt.expired_token_loader
    def expired_token(jwt_header, jwt_payload):

        app.logger.warning(
            "Expired JWT token used: path=%s",
            request.path
        )

        return jsonify({
            "message": "Authentication token has expired"
        }), 401

    # --------------------------------------
    # Revoked JWT token
    # --------------------------------------

    @jwt.revoked_token_loader
    def revoked_token(jwt_header, jwt_payload):

        app.logger.warning(
            "Revoked JWT token used: path=%s",
            request.path
        )

        return jsonify({
            "message": "Authentication token has been revoked"
        }), 401

    # --------------------------------------
    # Internal server errors
    # --------------------------------------

    @app.errorhandler(500)
    def internal_server_error(error):

        app.logger.error(
            "Internal server error at path=%s",
            request.path
        )

        return jsonify({
            "message": "An internal server error occurred"
        }), 500

    # --------------------------------------
    # Application initialization
    # --------------------------------------

    app.logger.info(
        "Employee Leave Management API initialized"
    )

    return app