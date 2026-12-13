import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path


def configure_logging(app):

    log_directory = (
        Path(__file__).resolve().parents[2] / "logs"
    )

    log_directory.mkdir(
        parents=True,
        exist_ok=True
    )

    log_file = log_directory / "client.log"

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

    app.logger.setLevel(logging.INFO)

    if not any(
        isinstance(existing, RotatingFileHandler)
        and getattr(existing, "baseFilename", None)
        == str(log_file)
        for existing in app.logger.handlers
    ):
        app.logger.addHandler(handler)

    app.logger.info(
        "CLV Chetan Leave Management client logging initialized"
    )