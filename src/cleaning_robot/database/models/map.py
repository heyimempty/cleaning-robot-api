from __future__ import annotations
from typing import Optional
from sqlmodel import SQLModel, Field
from sqlalchemy import LargeBinary, Column


class Map(SQLModel, table=True):
    __tablename__ = "maps"
    id: Optional[int] = Field(default=None, primary_key=True, index=True)
    data: bytes = Field(sa_column=Column(LargeBinary))
    rows: int
    cols: int
