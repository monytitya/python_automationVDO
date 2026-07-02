"""Log repository."""
from __future__ import annotations

from typing import List, Optional

from sqlalchemy.orm import Session

from app.core.interfaces.i_repository import IRepository
from app.database.models.log_model import LogORM
from config.constants import LogLevel


class LogRepository(IRepository[LogORM, int]):
    def __init__(self, session: Session):
        self._session = session

    def get_by_id(self, entity_id: int) -> Optional[LogORM]:
        return self._session.get(LogORM, entity_id)

    def get_all(self) -> List[LogORM]:
        return self._session.query(LogORM).order_by(LogORM.created_at.desc()).all()

    def add(self, entity: LogORM) -> LogORM:
        self._session.add(entity)
        self._session.commit()
        self._session.refresh(entity)
        return entity

    def update(self, entity: LogORM) -> LogORM:
        self._session.merge(entity)
        self._session.commit()
        return entity

    def delete(self, entity_id: int) -> bool:
        obj = self.get_by_id(entity_id)
        if obj:
            self._session.delete(obj)
            self._session.commit()
            return True
        return False

    def count(self) -> int:
        return self._session.query(LogORM).count()

    def get_by_level(self, level: str) -> List[LogORM]:
        return (
            self._session.query(LogORM)
            .filter(LogORM.level == level)
            .order_by(LogORM.created_at.desc())
            .all()
        )

    def get_recent(self, limit: int = 100) -> List[LogORM]:
        return (
            self._session.query(LogORM)
            .order_by(LogORM.created_at.desc())
            .limit(limit)
            .all()
        )

    def clear_all(self) -> int:
        count = self._session.query(LogORM).delete()
        self._session.commit()
        return count
