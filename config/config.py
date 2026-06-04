"""Configuration management module.

Loads environment-specific settings from YAML files and exposes them
as a singleton Config object used throughout the framework.
"""

import os
from pathlib import Path

import yaml


_ENV_DIR = Path(__file__).parent / "environments"
_DEFAULT_ENV = "dev"


class Config:
    """Read-only configuration loaded from a YAML environment file."""

    def __init__(self, env: str | None = None):
        env = env or os.getenv("TEST_ENV", _DEFAULT_ENV)
        config_file = _ENV_DIR / f"{env}.yaml"
        if not config_file.exists():
            raise FileNotFoundError(f"Config file not found: {config_file}")
        with open(config_file, encoding="utf-8") as f:
            self._data: dict = yaml.safe_load(f)
        self._env = env

    # --- core properties ---------------------------------------------------
    @property
    def env(self) -> str:
        return self._env

    @property
    def base_url(self) -> str:
        return self._data["base_url"]

    @property
    def timeout(self) -> int:
        return self._data.get("timeout", 10)

    @property
    def retry_count(self) -> int:
        return self._data.get("retry_count", 2)

    @property
    def log_level(self) -> str:
        return self._data.get("log_level", "INFO")

    @property
    def verify_ssl(self) -> bool:
        return self._data.get("verify_ssl", True)

    def get(self, key: str, default=None):
        """Get an arbitrary config value by key."""
        return self._data.get(key, default)

    def __repr__(self) -> str:
        return f"Config(env={self._env!r})"
