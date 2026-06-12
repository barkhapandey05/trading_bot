"""
Logging Configuration Module for the Binance Futures Trading Bot.

Sets up a rotating file logger and a colored console logger.
All modules import and use the logger created here to ensure
consistent log formatting across the entire application.

Log Levels Used:
- INFO    : Normal operations (API requests, order placed, etc.)
- WARNING : Recoverable issues (retries, missing optional fields)
- ERROR   : Failures that stop an operation (API errors, invalid input)
"""

import logging
import os
from logging.handlers import RotatingFileHandler

# ──────────────────────────────────────────────
# Constants
# ──────────────────────────────────────────────
LOG_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "logs")
LOG_FILE = os.path.join(LOG_DIR, "trading_bot.log")

# Maximum size per log file before rotation (5 MB)
MAX_LOG_SIZE_BYTES = 5 * 1024 * 1024  # 5 MB

# Number of rotated backup log files to keep
BACKUP_COUNT = 5

# Log format: timestamp | level | module | message
LOG_FORMAT = "%(asctime)s | %(levelname)-8s | %(name)-20s | %(message)s"
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"


def setup_logging(log_level: str = "INFO") -> logging.Logger:
    """
    Configure and return the root logger for the trading bot.

    Sets up two handlers:
    1. RotatingFileHandler → writes to logs/trading_bot.log
    2. StreamHandler       → prints to the console (WARNING+ only)

    Args:
        log_level (str): Minimum log level for file handler. Defaults to "INFO".

    Returns:
        logging.Logger: Configured logger instance named 'trading_bot'.
    """
    # ── Ensure log directory exists ───────────────────────────────
    os.makedirs(LOG_DIR, exist_ok=True)

    # ── Create the named logger ───────────────────────────────────
    logger = logging.getLogger("trading_bot")

    # Prevent duplicate handlers if this function is called multiple times
    if logger.handlers:
        return logger

    logger.setLevel(logging.DEBUG)  # Capture all levels; handlers filter independently

    # ── Formatter ─────────────────────────────────────────────────
    formatter = logging.Formatter(fmt=LOG_FORMAT, datefmt=DATE_FORMAT)

    # ── File Handler (Rotating) ────────────────────────────────────
    file_handler = RotatingFileHandler(
        filename=LOG_FILE,
        maxBytes=MAX_LOG_SIZE_BYTES,
        backupCount=BACKUP_COUNT,
        encoding="utf-8",
    )
    file_handler.setLevel(getattr(logging, log_level.upper(), logging.INFO))
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    # ── Console Handler (errors and warnings only) ─────────────────
    # The CLI module handles pretty printing; the console logger is
    # a fallback for unexpected errors only.
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.WARNING)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    logger.info("=" * 70)
    logger.info("Trading Bot Logger Initialized")
    logger.info("Log file: %s", LOG_FILE)
    logger.info("=" * 70)

    return logger


def get_logger(module_name: str) -> logging.Logger:
    """
    Return a child logger scoped to a specific module.

    Usage in any module:
        from bot.logging_config import get_logger
        logger = get_logger(__name__)

    Args:
        module_name (str): Typically __name__ of the calling module.

    Returns:
        logging.Logger: Child logger inheriting root handler configuration.
    """
    return logging.getLogger(f"trading_bot.{module_name}")
