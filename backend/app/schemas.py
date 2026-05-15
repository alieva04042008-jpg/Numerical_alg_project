from pydantic import BaseModel


class point(BaseModel):
    x: int
    y: int


class satellite(BaseModel):
    id: str
    x: int
    y: int


class nuevogameresponse(BaseModel):
    game_id: str
    satellites: list[satellite]
    distances: list[float]