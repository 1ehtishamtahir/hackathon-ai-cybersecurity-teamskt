"""
logger.py — Centralised logging configuration for AI Cybersecurity Guardian.

Provides consistent, colour-coded log output across all modules using the
standard library logging module (no extra dependencies required).
"""

import logging
import sys

# ANSI colour codes for terminal output
_COLOURS = {
    "DEBUG": "\033[94m",    # Blue
    "INFO": "\033[92m",     # Green
    "WARNING": "\033[93m",  # Yellow
    "ERROR": "\033[91m",    # Red
    "CRITICAL": "\033[95m", # Magenta
    "RESET": "\033[0m",
}


class ColouredFormatter(logging.Formatter):
    """Adds ANSI colour coding to log level names in terminal output."""

    def format(self, record: logging.LogRecord) -> str:
        colour = _COLOURS.get(record.levelname, _COLOURS["RESET"])
        reset = _COLOURS["RESET"]
        record.levelname = f"{colour}{record.levelname}{reset}"
        return super().format(record)


def setup_logger(name: str = "ai_cybersecurity_guardian", level: int = logging.INFO) -> logging.Logger:
    """
    Creates and configures a named logger with coloured console output.

    :param name: Logger name (used to namespace log messages)
    :param level: Minimum logging level (default: INFO)
    :return: Configured Logger instance
    """
    logger = logging.getLogger(name)

    # Avoid adding duplicate handlers if already configured
    if logger.handlers:
        return logger

    logger.setLevel(level)

    handler = logging.StreamHandler(sys.stdout)
    handler.setLevel(level)

    formatter = ColouredFormatter(
        fmt="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    handler.setFormatter(formatter)
    logger.addHandler(handler)
    logger.propagate = False

    return logger


def get_logger(name: str = "ai_cybersecurity_guardian") -> logging.Logger:
    """
    Returns (or creates) a configured logger by name.

    :param name: Logger name
    :return: Logger instance
    """
    existing = logging.getLogger(name)
    if existing.handlers:
        return existing
    return setup_logger(name)
