from pydantic import BaseModel


class StartLocation(BaseModel):
    x: int
    y: int
