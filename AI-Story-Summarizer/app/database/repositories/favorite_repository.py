"""Favorites repository."""
from __future__ import annotations

from typing import List, Optional

from sqlalchemy.orm import Session

from app.core.interfaces.i_repository import IRepository
from app.database.models.favorite_model import FavoriteORM


class FavoriteRepository(IRepository[FavoriteORM, int]):
    def __init__(self, session: Session):
        self._session = session

    def get_by_id(self, entity_id: int) -> Optional[FavoriteORM]:
        return self._session.get(FavoriteORM, entity_id)

    def get_all(self) -> List[FavoriteORM]:
        return self._session.query(FavoriteORM).order_by(FavoriteORM.created_at.desc()).all()

    def add(self, entity: FavoriteORM) -> FavoriteORM:
        self._session.add(entity)
        self._session.commit()
        self._session.refresh(entity)
        return entity

    def update(self, entity: FavoriteORM) -> FavoriteORM:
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
        return self._session.query(FavoriteORM).count()

    def exists_by_summary_id(self, summary_id: int) -> bool:
        return (
            self._session.query(FavoriteORM)
            .filter(FavoriteORM.summary_id == summary_id)
            .first()
        ) is not None

    def delete_by_summary_id(self, summary_id: int) -> bool:
        obj = (
            self._session.query(FavoriteORM)
            .filter(FavoriteORM.summary_id == summary_id)
            .first()
        )
        if obj:
            self._session.delete(obj)
            self._session.commit()
            return True
        return False
