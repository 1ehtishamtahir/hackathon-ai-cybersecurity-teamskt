"""
config.py — Application configuration loader for AI Cybersecurity Guardian.

Reads environment variables (via python-dotenv) and exposes a typed Settings
dataclass for use across the codebase.
"""

import os
from dataclasses import dataclass, field
from dotenv import load_dotenv

load_dotenv()


@dataclass
class Settings:
    """Typed application settings loaded from environment variables."""

    # OpenAI
    openai_api_key: str = field(default_factory=lambda: os.getenv("OPENAI_API_KEY", ""))
    openai_model: str = field(default_factory=lambda: os.getenv("OPENAI_MODEL", "gpt-4o-mini"))

    # ElevenLabs
    elevenlabs_api_key: str = field(default_factory=lambda: os.getenv("ELEVENLABS_API_KEY", ""))
    elevenlabs_voice_id: str = field(default_factory=lambda: os.getenv("ELEVENLABS_VOICE_ID", "EXAVITQu4vr4xnSDxMaL"))

    # HaveIBeenPwned (optional)
    hibp_api_key: str = field(default_factory=lambda: os.getenv("HIBP_API_KEY", ""))

    # Output paths
    output_dir: str = field(default_factory=lambda: os.getenv("OUTPUT_DIR", "outputs/reports"))

    def validate(self) -> list:
        """
        Returns a list of error messages for missing critical config values.
        Empty list means the configuration is valid.
        """
        errors = []
        if not self.openai_api_key:
            errors.append("OPENAI_API_KEY is not set in environment or .env file.")
        return errors

    def is_valid(self) -> bool:
        """Returns True if all critical config values are present."""
        return len(self.validate()) == 0


# Singleton settings instance for use across the codebase
settings = Settings()
