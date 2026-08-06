"""Structured logging configuration using Loguru."""

from __future__ import annotations

import sys
from typing import Any, Dict, Optional

from loguru import logger

from app.core.config import settings


def setup_logging(
    level: Optional[str] = None,
    json_mode: Optional[bool] = None,
    format: Optional[str] = None,
) -> None:
    """Configure the global Loguru logger.

    Args:
        level: The log level to use (defaults to settings.LOG_LEVEL).
        json_mode: Whether to output JSON logs (defaults to settings.LOG_JSON).
        format: A custom log format string.
    """
    log_level = (level or settings.LOG_LEVEL or "INFO").upper()
    log_format = format or settings.LOG_FORMAT or (
        "{time} | {level} | {name}:{function}:{line} | {message}"
    )
    json_output = json_mode if json_mode is not None else settings.LOG_JSON

    # Remove any existing handlers to avoid duplicates on re-configuration.
    logger.remove()

    if json_output:
        logger.add(
            sys.stdout,
            level=log_level,
            serialize=True,
            enqueue=True,
            backtrace=settings.DEBUG,
            diagnose=settings.DEBUG,
        )
    else:
        logger.add(
            sys.stdout,
            level=log_level,
            format=log_format,
            colorize=True,
            enqueue=True,
            backtrace=settings.DEBUG,
            diagnose=settings.DEBUG,
        )

    # Add a file handler in non-production environments for debugging.
    if settings.ENVIRONMENT != "production":
        logger.add(
            "logs/backend_{time:YYYY-MM-DD}.log",
            rotation="00:00",
            retention="30 days",
            level=log_level,
            encoding="utf-8",
            enqueue=True,
        )


def log_user_action(
    action: str,
    *,
    user_id: Optional[str] = None,
    resource: Optional[str] = None,
    status: str = "success",
    metadata: Optional[Dict[str, Any]] = None,
) -> None:
    """Log a contextual user action with structured metadata.

    Args:
        action: The action being performed (e.g., "LOGIN").
        user_id: The acting user's ID.
        resource: The resource being acted upon.
        status: The outcome status (success/error).
        metadata: Arbitrary additional context.
    """
    context: Dict[str, Any] = {
        "action": action,
        "user_id": user_id,
        "resource": resource,
        "status": status,
    }
    if metadata:
        context.update(metadata)
    logger.bind(**context).info(f"User action: {action}")


def log_app_event(message: str, *, level: str = "info", **context: Any) -> None:
    """Log an application event with bound context.

    Args:
        message: The log message.
        level: The log level (info, warning, error, debug).
        context: Additional key/value context to bind.
    """
    bound = logger.bind(event=context)
    getattr(bound, level.lower())(message)


def get_logger(name: str = ""):
    """Return a bound logger for the given module name.

    Args:
        name: The module/component name to bind to the logger.

    Returns:
        A Loguru logger instance.
    """
    if name:
        return logger.bind(name=name)
    return logger
