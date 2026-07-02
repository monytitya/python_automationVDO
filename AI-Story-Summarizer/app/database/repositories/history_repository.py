"""History repository."""
from __future__ import annotations

from typing import List, Optional

from sqlalchemy.orm import Session

from app.core.interfaces.i_repository import IRepository
from app.database.models.history_model import HistoryORM


class HistoryRepository(IRepository[HistoryORM, int]):
    def __init__(self, session: Session):
        self._session = session

    def get_by_id(self, entity_id: int) -> Optional[HistoryORM]:
        return self._session.get(HistoryORM, entity_id)

    def get_all(self) -> List[HistoryORM]:
        return self._session.query(HistoryORM).order_by(HistoryORM.created_at.desc()).all()

    def add(self, entity: HistoryORM) -> HistoryORM:
        self._session.add(entity)
        self._session.commit()
        self._session.refresh(entity)
        return entity

    def update(self, entity: HistoryORM) -> HistoryORM:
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
        return self._session.query(HistoryORM).count()

    def search(self, query: str) -> List[HistoryORM]:
        like = f"%{query}%"
        return (
            self._session.query(HistoryORM)
            .filter(HistoryORM.title.ilike(like))
            .order_by(HistoryORM.created_at.desc())
            .all()
        )

    def clear_all(self) -> int:
        count = self._session.query(HistoryORM).delete()
        self._session.commit()
        return count
