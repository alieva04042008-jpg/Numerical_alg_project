from pydantic import BaseModel

class Point(BaseModel):
    x:int
    y:int
    
class Satellite(BaseModel):
    id: str
    x:int
    y:int
    
    
class nuevogameresponse(BaseModel):
    game_id: str
    satellites: list[Satellite]
    distances : list[float]
    