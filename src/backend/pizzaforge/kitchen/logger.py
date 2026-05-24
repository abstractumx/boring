"""
Logging configuration for PizzaForge.

Centralizes all logging setup so errors are visible in production.
"""

import logging
import sys
from pathlib import Path
from datetime import datetime

# Log directory
LOG_DIR = Path.home() / ".pizzaforge" / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)

# Create loggers for different modules
def setup_logger(name: str, level=logging.INFO) -> logging.Logger:
    """Setup a logger with file and console handlers."""
    logger = logging.getLogger(name)
    logger.setLevel(level)

    # Remove existing handlers to avoid duplicates
    logger.handlers.clear()

    # File handler - all messages
    log_file = LOG_DIR / f"{name.split('.')[-1]}.log"
    file_handler = logging.FileHandler(log_file)
    file_handler.setLevel(logging.DEBUG)
    file_formatter = logging.Formatter(
        "%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    file_handler.setFormatter(file_formatter)
    logger.addHandler(file_handler)

    # Console handler - errors and above
    console_handler = logging.StreamHandler(sys.stderr)
    console_handler.setLevel(logging.ERROR)
    console_formatter = logging.Formatter(
        "[%(levelname)s] %(message)s"
    )
    console_handler.setFormatter(console_formatter)
    logger.addHandler(console_handler)

    return logger


# Module-level loggers
dashboard_logger = setup_logger("pizzaforge.dashboard", logging.DEBUG)
cli_logger = setup_logger("pizzaforge.cli", logging.DEBUG)
bake_logger = setup_logger("pizzaforge.bake", logging.DEBUG)
watch_logger = setup_logger("pizzaforge.watch", logging.DEBUG)


def log_exception(logger: logging.Logger, exception: Exception, context: str = ""):
    """Log an exception with context."""
    logger.error(
        f"{context}: {type(exception).__name__}: {str(exception)}",
        exc_info=True
    )


def rotate_logs(max_age_days=7):
    """Remove old log files."""
    import time
    now = time.time()
    max_age_sec = max_age_days * 86400

    for log_file in LOG_DIR.glob("*.log"):
        if now - log_file.stat().st_mtime > max_age_sec:
            log_file.unlink()
