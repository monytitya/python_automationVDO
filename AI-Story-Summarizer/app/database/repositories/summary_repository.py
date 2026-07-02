"""Summary repository."""
from __future__ import annotations

from typing import List, Optional

from sqlalchemy.orm import Session

from app.core.interfaces.i_repository import IRepository
from app.database.models.summary_model import SummaryORM
from config.constants import ContentType, SummaryType, Language


class SummaryRepository(IRepository[SummaryORM, int]):
    def __init__(self, session: Session):
        self._session = session

    def get_by_id(self, entity_id: int) -> Optional[SummaryORM]:
        return self._session.get(SummaryORM, entity_id)

    def get_all(self) -> List[SummaryORM]:
        return self._session.query(SummaryORM).order_by(SummaryORM.created_at.desc()).all()

    def add(self, entity: SummaryORM) -> SummaryORM:
        self._session.add(entity)
        self._session.commit()
        self._session.refresh(entity)
        return entity

    def update(self, entity: SummaryORM) -> SummaryORM:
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
        return self._session.query(SummaryORM).count()

    def get_favorites(self) -> List[SummaryORM]:
        return (
            self._session.query(SummaryORM)
            .filter(SummaryORM.is_favorite == True)  # noqa: E712
            .order_by(SummaryORM.created_at.desc())
            .all()
        )

    def search(self, query: str) -> List[SummaryORM]:
        like = f"%{query}%"
        return (
            self._session.query(SummaryORM)
            .filter(
                SummaryORM.title.ilike(like) |
                SummaryORM.output_text.ilike(like)
            )
            .order_by(SummaryORM.created_at.desc())
            .all()
        )

    def get_recent(self, limit: int = 10) -> List[SummaryORM]:
        return (
            self._session.query(SummaryORM)
            .order_by(SummaryORM.created_at.desc())
            .limit(limit)
            .all()
        )
