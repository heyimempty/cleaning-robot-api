# src/cleaning_robot/database/models/cleaning_session.py
from __future__ import annotations

from datetime import datetime, timezone
from typing import Optional

from sqlmodel import SQLModel, Field


class CleaningSession(SQLModel, table=True):
    __tablename__ = "cleaning_sessions"

    id: Optional[int] = Field(default=None, primary_key=True, index=True)
    start_time: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    final_state: Optional[str] = Field(default=None, nullable=True)
    num_actions: int = Field(default=0)
    num_cleaned_tiles: int = Field(default=0)
    duration: int = Field(default=0)  # segundos (ou o que usares)
