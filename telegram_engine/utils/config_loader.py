"""Configuration loader – reads and validates YAML config files."""

from pathlib import Path
from typing import Any

import yaml


class ConfigError(Exception):
    """Raised when the configuration is invalid or missing."""


def load_config(config_path: str = "config/default_config.yaml") -> dict[str, Any]:
    """Load and validate the YAML configuration file.

    Args:
        config_path: Path to the YAML config file.

    Returns:
        Parsed configuration dictionary.

    Raises:
        ConfigError: If the file is missing or contains invalid data.
    """
    path = Path(config_path)
    if not path.exists():
        raise ConfigError(f"Configuration file not found: {path}")

    with open(path, "r", encoding="utf-8") as fh:
        data = yaml.safe_load(fh)

    if not isinstance(data, dict):
        raise ConfigError(
            "Configuration file must contain a YAML mapping at the top level."
        )

    _validate_config(data)
    return data


def _validate_config(cfg: dict[str, Any]) -> None:
    """Perform basic validation on required config keys."""
    required_keys = ["api_id", "api_hash", "accounts"]
    for key in required_keys:
        if key not in cfg:
            raise ConfigError(f"Missing required config key: '{key}'")

    if not isinstance(cfg["accounts"], list) or len(cfg["accounts"]) == 0:
        raise ConfigError("'accounts' must be a non-empty list.")

    for i, account in enumerate(cfg["accounts"]):
        if "session_name" not in account:
            raise ConfigError(f"Account #{i} is missing 'session_name'.")
        if "phone" not in account:
            raise ConfigError(f"Account #{i} is missing 'phone'.")

    # Validate posting settings
    posting = cfg.get("posting", {})
    if posting.get("enabled", False):
        if "messages" not in cfg or not cfg["messages"]:
            raise ConfigError("'messages' list is required when posting is enabled.")
        if "target_groups" not in cfg or not cfg["target_groups"]:
            raise ConfigError(
                "'target_groups' list is required when posting is enabled."
            )
        mode = posting.get("mode", "random")
        if mode not in ("random", "sequential"):
            raise ConfigError(
                f"Invalid posting mode: '{mode}'. Must be 'random' or 'sequential'."
            )
