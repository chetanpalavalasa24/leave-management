import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path


class SensitiveDataFilter(logging.Filter):

    def filter(self, record):
        message = record.getMessage()

        sensitive_words = [
            "access_token",
            "password_hash",
            "JWT_SECRET_KEY",
            "API_SECRET_KEY",
            "CLIENT_SECRET_KEY"
        ]

        if any(word in message for word in sensitive_words):
            record.msg = "[Sensitive log message removed]"
            record.args = ()

        return True


def configure_logging(app):

    log_directory = (
        Path(__file__).resolve().parents[3] / "logs"
    )

    log_directory.mkdir(
        parents=True,
        exist_ok=True
    )

    log_file = log_directory / "api.log"

    handler = RotatingFileHandler(
        log_file,
        maxBytes=1024 * 1024,
        backupCount=5,
        encoding="utf-8"
    )

    handler.setLevel(logging.INFO)

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | "
        "%(name)s | %(message)s"
    )

    handler.setFormatter(formatter)
    handler.addFilter(SensitiveDataFilter())

    app.logger.setLevel(logging.INFO)

    if not any(
        isinstance(existing, RotatingFileHandler)
        and getattr(existing, "baseFilename", None)
        == str(log_file)
        for existing in app.logger.handlers
    ):
        app.logger.addHandler(handler)

    app.logger.info(
        "Employee Leave Management API logging initialized"
    )