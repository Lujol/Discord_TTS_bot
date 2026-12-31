from datetime import date as Date
from datetime import time as Time
from typing import Self

from discord import SelectOption
from pydantic import BaseModel, Field, field_validator


class PartyCreateReq(BaseModel):        # cog → service → repo
    guild_id: int
    channel_id: int
    leader_id: int
    game: str
    max_person: int
    start_at: int                        # unix timestamp
    detail: str | None = None

class PartyEditReq(BaseModel):
    game: str
    max_person: int
    start_at: int                        # unix timestamp
    detail: str | None = None

class PartyEditForm(BaseModel):
    game: str = Field(min_length=1, max_length=50)
    max_person: int = Field(ge=2, le=99)      # "5" → 5
    date: Date                                 # "2026-12-20" → date
    time: Time                                 # "19:30" → time
    detail: str | None = None

    @field_validator("detail")
    @classmethod
    def empty_to_none(cls, v: str | None):
        return v or None                       # 빈칸이면 None

PARTY_EDIT_FORM_ERROR = {
    "game":       "게임 이름은 1~50자로 입력해주세요.",
    "max_person": "모집 인원은 2~99 사이의 숫자로 입력해주세요.",
    "date":       "날짜는 2026-12-20 형식으로 입력해주세요.",
    "time":       "시간은 19:30 형식(24시간)으로 입력해주세요.",
}


class PartyDTO(BaseModel):               # db > repo 
    id: int
    guild_id: int
    channel_id: int
    message_id: int | None
    leader_id: int
    game: str
    max_person: int
    start_at: int
    detail: str | None
    status: str
    created_at: int

    def to_select_option(self) -> SelectOption:
        return SelectOption(
            label= self.game,
            value= str(self.id)
        )
                

class PartyDetail(BaseModel):           # 파티정보 + 멤버정보
    id: int
    guild_id: int
    channel_id: int
    message_id: int | None
    leader_id: int
    game: str
    max_person: int
    start_at: int
    detail: str | None

    members: list[int]

    @classmethod
    def from_dto(cls, party: PartyDTO, members: list[int]) -> Self:
        return cls(**party.model_dump(), members=members)

    @property
    def remaining_slots(self) -> int:
        return self.max_person - len(self.members)



