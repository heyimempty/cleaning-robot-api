from __future__ import annotations

from datetime import datetime
from typing import Optional

from sqlmodel import Session, select

from src.cleaning_robot.database.crud.base import CRUDBase
from src.cleaning_robot.database.models.cleaning_session import CleaningSession


class CleaningSessionCRUD(CRUDBase[CleaningSession]):
    def __init__(self) -> None:
        super().__init__(CleaningSession)

    def get_latest(self, session: Session) -> Optional[CleaningSession]:
        stmt = (
            select(CleaningSession).order_by(CleaningSession.start_time.desc()).limit(1)
        )
        return session.exec(stmt).first()

    def list_active(self, session: Session) -> list[CleaningSession]:
        stmt = select(CleaningSession).where(CleaningSession.final_state.is_(None))
        return session.exec(stmt).all()

    def list_by_date_range(
        self,
        session: Session,
        *,
        start: Optional[datetime] = None,
        end: Optional[datetime] = None,
        offset: int = 0,
        limit: int = 100,
    ) -> list[CleaningSession]:
        stmt = select(CleaningSession)
        if start is not None:
            stmt = stmt.where(CleaningSession.start_time >= start)
        if end is not None:
            stmt = stmt.where(CleaningSession.start_time <= end)
        stmt = stmt.offset(offset).limit(limit)
        return session.exec(stmt).all()


cleaning_sessions = CleaningSessionCRUD()
