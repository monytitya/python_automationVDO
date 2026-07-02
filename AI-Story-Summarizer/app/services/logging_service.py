"""
Logging service: writes structured logs to the database and Python's logging module.
"""
from __future__ import annotations

import logging
import traceback
from datetime import datetime
from typing import Optional

from app.database.models.log_model import LogORM
from config.constants import LogLevel

logger = logging.getLogger("ai_story_summarizer")
logging.basicConfig(
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    level=logging.DEBUG,
)


class LoggingService:
    """Service for structured application logging to DB and console."""

    def __init__(self, log_repository=None):
        self._repo = log_repository  # Can be None during startup

    def _write(self, level: str, message: str, source: str, details: Optional[str]) -> None:
        if self._repo:
            try:
                entry = LogORM(
                    level=level,
                    source=source,
                    message=message,
                    details=details,
                    created_at=datetime.utcnow(),
                )
                self._repo.add(entry)
            except Exception:
                pass  # Never crash on logging failure

    def info(self, message: str, source: str = "app", details: Optional[str] = None) -> None:
        logger.info(f"[{source}] {message}")
        self._write(LogLevel.INFO, message, source, details)

    def warning(self, message: str, source: str = "app", details: Optional[str] = None) -> None:
        logger.warning(f"[{source}] {message}")
        self._write(LogLevel.WARNING, message, source, details)

    def error(self, message: str, source: str = "app", details: Optional[str] = None, exc: Optional[Exception] = None) -> None:
        detail_str = details or ""
        if exc:
            detail_str += "\n" + traceback.format_exc()
        logger.error(f"[{source}] {message}")
        self._write(LogLevel.ERROR, message, source, detail_str.strip() or None)

    def success(self, message: str, source: str = "app", details: Optional[str] = None) -> None:
        logger.info(f"[{source}] ✓ {message}")
        self._write(LogLevel.SUCCESS, message, source, details)

    def debug(self, message: str, source: str = "app") -> None:
        logger.debug(f"[{source}] {message}")

    def set_repository(self, repo) -> None:
        self._repo = repo
