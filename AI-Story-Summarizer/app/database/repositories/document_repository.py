"""Document repository."""
from __future__ import annotations

from typing import List, Optional

from sqlalchemy.orm import Session

from app.core.interfaces.i_repository import IRepository
from app.database.models.document_model import DocumentORM


class DocumentRepository(IRepository[DocumentORM, int]):
    def __init__(self, session: Session):
        self._session = session

    def get_by_id(self, entity_id: int) -> Optional[DocumentORM]:
        return self._session.get(DocumentORM, entity_id)

    def get_all(self) -> List[DocumentORM]:
        return self._session.query(DocumentORM).order_by(DocumentORM.created_at.desc()).all()

    def add(self, entity: DocumentORM) -> DocumentORM:
        self._session.add(entity)
        self._session.commit()
        self._session.refresh(entity)
        return entity

    def update(self, entity: DocumentORM) -> DocumentORM:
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
        return self._session.query(DocumentORM).count()
