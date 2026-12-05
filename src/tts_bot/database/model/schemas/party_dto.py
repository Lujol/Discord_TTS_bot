from pydantic import BaseModel

from ..enums import Meridiem


class PartyInfoDTO(BaseModel):
    game:str
    person:int
    meridiem: Meridiem
    time:str 
    detail:str|None=None