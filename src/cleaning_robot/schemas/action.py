from pydantic import BaseModel


class Action(BaseModel):
    direction: str
    steps: int
