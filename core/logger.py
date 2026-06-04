"""Centralized logging module.

Provides a configured logger that writes to both console and a rotating
log file under the ``reports/`` directory.
"""

import logging
import sys
from logging.handlers import RotatingFileHandler
from pathlib import Path

_REPORTS_DIR = Path(__file__).resolve().parent.parent / "reports"
_REPORTS_DIR.mkdir(exist_ok=True)
_LOG_FILE = _REPORTS_DIR / "test_run.log"
_LOG_FORMAT = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"

_initialized = False


def get_logger(name: str = "framework", level: str = "DEBUG") -> logging.Logger:
    """Return a named logger with console + file handlers."""
    global _initialized
    logger = logging.getLogger(name)

    if not _initialized:
        logger.setLevel(getattr(logging, level.upper(), logging.DEBUG))

        # Console handler
        console = logging.StreamHandler(sys.stdout)
        console.setFormatter(logging.Formatter(_LOG_FORMAT))
        logger.addHandler(console)

        # Rotating file handler (5 MB, keep 3 backups)
        file_handler = RotatingFileHandler(
            _LOG_FILE, maxBytes=5 * 1024 * 1024, backupCount=3, encoding="utf-8"
        )
        file_handler.setFormatter(logging.Formatter(_LOG_FORMAT))
        logger.addHandler(file_handler)

        _initialized = True

    return logger
