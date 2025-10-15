from __future__ import annotations

from typing import Optional

from sqlmodel import Session, select

from src.cleaning_robot.database.crud.base import CRUDBase
from src.cleaning_robot.database.models.map import Map


class MapCRUD(CRUDBase[Map]):
    def __init__(self) -> None:
        super().__init__(Map)

    def get_latest(self, session: Session) -> Optional[Map]:
        stmt = select(Map).order_by(Map.id.desc()).limit(1)
        return session.exec(stmt).first()


maps = MapCRUD()
