"""
Application logging configuration. Called once at startup from main.py.

Uses stdlib logging configured for structured, timestamped output. In
production (APP_ENV=production) this could be swapped for JSON-formatted
logs (structlog is already a dependency) without touching call sites, since
every module gets its logger via `get_logger(__name__)`.
"""
import logging
import sys

from config.settings import get_settings

settings = get_settings()

_LOG_FORMAT = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"
_DATE_FORMAT = "%Y-%m-%d %H:%M:%S"


def configure_logging() -> None:
    root = logging.getLogger()
    root.setLevel(settings.LOG_LEVEL)

    # Avoid duplicate handlers on reload.
    if root.handlers:
        return

    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(logging.Formatter(_LOG_FORMAT, datefmt=_DATE_FORMAT))
    root.addHandler(handler)

    # Quiet noisy third-party loggers unless we're in debug mode.
    if not settings.APP_DEBUG:
        logging.getLogger("sqlalchemy.engine").setLevel(logging.WARNING)
        logging.getLogger("uvicorn.access").setLevel(logging.WARNING)


def get_logger(name: str) -> logging.Logger:
    return logging.getLogger(name)
