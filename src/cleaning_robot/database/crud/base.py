from __future__ import annotations

from typing import Any, Generic, Optional, Type, TypeVar

from sqlalchemy import func
from sqlmodel import SQLModel, Session, select

ModelType = TypeVar("ModelType", bound=SQLModel)


class CRUDBase(Generic[ModelType]):
    def __init__(self, model: Type[ModelType]) -> None:
        self.model = model

    def get(self, session: Session, id: Any) -> Optional[ModelType]:
        return session.get(self.model, id)

    def list(
        self, session: Session, *, offset: int = 0, limit: int = 100
    ) -> list[ModelType]:
        stmt = select(self.model).offset(offset).limit(limit)
        return session.exec(stmt).all()

    def count(self, session: Session) -> int:
        stmt = select(func.count()).select_from(self.model)
        return session.exec(stmt).one()

    def create(self, session: Session, obj_in: dict | ModelType) -> ModelType:
        if isinstance(obj_in, self.model):
            db_obj = obj_in
        else:
            db_obj = self.model(**obj_in)
        session.add(db_obj)
        session.commit()
        session.refresh(db_obj)
        return db_obj

    def update(self, session: Session, db_obj: ModelType, obj_in: dict) -> ModelType:
        for k, v in obj_in.items():
            if hasattr(db_obj, k):
                setattr(db_obj, k, v)
        session.add(db_obj)
        session.commit()
        session.refresh(db_obj)
        return db_obj

    def delete(self, session: Session, id: Any) -> bool:
        db_obj = session.get(self.model, id)
        if not db_obj:
            return False
        session.delete(db_obj)
        session.commit()
        return True
