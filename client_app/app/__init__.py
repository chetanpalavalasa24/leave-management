import os

from pathlib import Path
from datetime import timedelta

from flask import Flask
from flask_wtf.csrf import CSRFProtect
from flask_session import Session
from dotenv import load_dotenv


csrf = CSRFProtect()
sessions = Session()


def create_app(test_config=None):

    # --------------------------------------
    # Load environment variables
    # --------------------------------------

    BASE_DIR = Path(__file__).resolve().parents[2]

    load_dotenv(BASE_DIR / ".env")

    # --------------------------------------
    # Create Flask application
    # --------------------------------------

    app = Flask(__name__)

    # --------------------------------------
    # Application configuration
    # --------------------------------------

    app.config.update(

        SECRET_KEY=os.getenv("CLIENT_SECRET_KEY"),

        SESSION_TYPE="filesystem",

        SESSION_FILE_DIR=str(
            Path(__file__).resolve().parents[1] / "session_data"
        ),

        SESSION_PERMANENT=False,

        SESSION_USE_SIGNER=True,

        SESSION_COOKIE_HTTPONLY=True,

        SESSION_COOKIE_SAMESITE="Lax",

        SESSION_COOKIE_SECURE=(
            os.getenv(
                "COOKIE_SECURE",
                "false"
            ).lower() == "true"
        ),

        PERMANENT_SESSION_LIFETIME=timedelta(hours=1),

        API_BASE_URL=os.getenv(
            "API_BASE_URL",
            "http://127.0.0.1:5000"
        ),

        WTF_CSRF_ENABLED=True,

        WTF_CSRF_TIME_LIMIT=3600
    )

    # --------------------------------------
    # Apply testing configuration
    # --------------------------------------

    if test_config:
        app.config.update(test_config)

    if not app.config.get("SECRET_KEY"):
        raise RuntimeError(
            "Set CLIENT_SECRET_KEY before starting the client application."
        )

    # --------------------------------------
    # Create session directory
    # --------------------------------------

    session_directory = Path(
        app.config["SESSION_FILE_DIR"]
    )

    session_directory.mkdir(
        parents=True,
        exist_ok=True
    )

    # --------------------------------------
    # Initialize server-side sessions
    # --------------------------------------

    sessions.init_app(app)

    # --------------------------------------
    # Initialize CSRF protection
    # --------------------------------------

    csrf.init_app(app)

    # --------------------------------------
    # Configure frontend logging
    # --------------------------------------

    from .logging_config import configure_logging

    configure_logging(app)

    # --------------------------------------
    # Import and register client routes
    # --------------------------------------

    from .routes import bp

    app.register_blueprint(bp)

    # --------------------------------------
    # Application startup log
    # --------------------------------------

    app.logger.info(
        "CLV Chetan Leave Management client initialized"
    )

    return app