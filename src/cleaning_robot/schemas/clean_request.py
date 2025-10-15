from __future__ import annotations

from typing import List, Optional
from pydantic import BaseModel
from enum import Enum
from src.cleaning_robot.schemas.action import Action
from src.cleaning_robot.schemas.start_location import StartLocation


class Tile(BaseModel):
    x: int
    y: int


class CleanRequest(BaseModel):
    start: StartLocation
    actions: List[Action]
    previously_clean: Optional[List[Tile]] = None


class CleanModel(str, Enum):
    base = "base"
    premium = "premium"
