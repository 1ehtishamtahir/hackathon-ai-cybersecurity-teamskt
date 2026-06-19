"""
helpers.py — Shared helper functions for AI Cybersecurity Guardian.

General-purpose utilities (file I/O, date formatting, sanitisation, etc.)
used by agents and other modules.
"""

import os
import re
import json
from datetime import datetime


def sanitize_filename(name: str) -> str:
    """
    Removes characters that are unsafe for filenames.

    :param name: Raw string (e.g. company name or email)
    :return: Sanitized filename-safe string
    """
    safe = re.sub(r"[^\w\s\-]", "", name)
    safe = re.sub(r"\s+", "_", safe.strip())
    return safe[:64]  # Limit length


def ensure_dir(path: str) -> str:
    """
    Creates a directory (and parent directories) if it doesn't exist.

    :param path: Directory path to ensure exists
    :return: The path string (unchanged)
    """
    os.makedirs(path, exist_ok=True)
    return path


def timestamp_str(fmt: str = "%Y%m%d_%H%M%S") -> str:
    """
    Returns the current datetime as a formatted string.

    :param fmt: strftime format string
    :return: Formatted datetime string
    """
    return datetime.now().strftime(fmt)


def safe_json_loads(text: str, default=None):
    """
    Safely parses JSON text, stripping markdown fences if present.

    :param text: Raw string (may have ```json ... ``` wrapping)
    :param default: Value to return on parse failure
    :return: Parsed Python object or `default`
    """
    if default is None:
        default = {}
    try:
        # Strip markdown code fences
        clean = re.sub(r"^```[a-zA-Z]*\s*", "", text.strip())
        clean = re.sub(r"\s*```$", "", clean).strip()
        return json.loads(clean)
    except (json.JSONDecodeError, AttributeError):
        return default


def truncate_text(text: str, max_chars: int = 3000, suffix: str = "...") -> str:
    """
    Truncates text to a maximum number of characters.

    :param text: Input string
    :param max_chars: Maximum character length
    :param suffix: Appended when text is truncated
    :return: Truncated string
    """
    if len(text) <= max_chars:
        return text
    return text[:max_chars - len(suffix)] + suffix


def risk_level_to_emoji(risk: str) -> str:
    """
    Maps a risk level string to a status emoji for display.

    :param risk: Risk string (critical, high, medium, low, etc.)
    :return: Emoji string
    """
    mapping = {
        "critical": "🔴",
        "high": "🟠",
        "medium": "🟡",
        "moderate": "🟡",
        "low": "🟢",
        "secure": "✅",
    }
    return mapping.get(risk.lower().strip(), "⚪")


def format_list_markdown(items: list, bullet: str = "-") -> str:
    """
    Formats a list of strings as a markdown bullet list.

    :param items: List of strings
    :param bullet: Bullet character
    :return: Multi-line markdown string
    """
    if not items:
        return "_None identified._"
    return "\n".join(f"{bullet} {item}" for item in items)
