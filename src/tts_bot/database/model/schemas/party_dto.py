from typing import Self

from pydantic import BaseModel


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

