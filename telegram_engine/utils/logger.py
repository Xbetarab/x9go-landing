"""Centralized logging utility with Rich console output."""

import logging
from pathlib import Path

from rich.console import Console
from rich.logging import RichHandler

console = Console()

_loggers: dict[str, logging.Logger] = {}


def setup_logger(
    name: str = "telegram_engine",
    level: str = "INFO",
    log_to_file: bool = True,
    log_file: str = "telegram_engine.log",
) -> logging.Logger:
    """Create or retrieve a named logger with Rich console and optional file output."""
    if name in _loggers:
        return _loggers[name]

    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, level.upper(), logging.INFO))
    logger.handlers.clear()

    # Rich console handler
    rich_handler = RichHandler(
        console=console,
        show_time=True,
        show_path=False,
        markup=True,
        rich_tracebacks=True,
    )
    rich_handler.setLevel(getattr(logging, level.upper(), logging.INFO))
    rich_fmt = logging.Formatter("%(message)s", datefmt="[%X]")
    rich_handler.setFormatter(rich_fmt)
    logger.addHandler(rich_handler)

    # File handler
    if log_to_file:
        log_path = Path(log_file)
        file_handler = logging.FileHandler(log_path, encoding="utf-8")
        file_handler.setLevel(logging.DEBUG)
        file_fmt = logging.Formatter(
            "%(asctime)s | %(name)s | %(levelname)-8s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
        file_handler.setFormatter(file_fmt)
        logger.addHandler(file_handler)

    _loggers[name] = logger
    return logger


def get_logger(name: str = "telegram_engine") -> logging.Logger:
    """Get an existing logger or create a default one."""
    if name in _loggers:
        return _loggers[name]
    return setup_logger(name)
