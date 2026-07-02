"""Settings repository (single-row pattern)."""
from __future__ import annotations

from typing import Optional

from sqlalchemy.orm import Session

from app.database.models.settings_model import SettingsORM


class SettingsRepository:
    """Single-row settings table manager."""

    SETTINGS_ID = 1

    def __init__(self, session: Session):
        self._session = session

    def get(self) -> SettingsORM:
        """Return the settings row, creating it if it doesn't exist."""
        obj = self._session.get(SettingsORM, self.SETTINGS_ID)
        if obj is None:
            obj = SettingsORM(id=self.SETTINGS_ID)
            self._session.add(obj)
            self._session.commit()
            self._session.refresh(obj)
        return obj

    def save(self, settings: SettingsORM) -> SettingsORM:
        settings.id = self.SETTINGS_ID
        merged = self._session.merge(settings)
        self._session.commit()
        return merged

    def update_api_key(self, encrypted_key: str) -> None:
        obj = self.get()
        obj.openai_api_key_encrypted = encrypted_key
        self._session.commit()
