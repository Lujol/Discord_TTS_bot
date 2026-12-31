from datetime import date as Date
from datetime import datetime, time, timedelta

from tts_bot.common import BotError, settings
from tts_bot.database.model import (
    Meridiem,
    PartyCreateReq,
    PartyDetail,
    PartyEditReq,
    PartyState,
)
from tts_bot.database.repository import PartyRepository


class PartyService:
    def __init__(self, party_repository : PartyRepository):
        self.party_repository = party_repository

    async def get_unix_time(self, date :str| None ,meridiem:Meridiem ,hour:int,minute:int) -> int:

        now = datetime.now(settings.time_zone)
        calc_hour = hour

        # 오후인데 12시가 아니면 +12시간 (예: 오후 1시 -> 13시)
        if meridiem == Meridiem.PM and hour != 12:
            calc_hour += 12
        # 오전 12시는 밤 00시로 처리
        elif meridiem == Meridiem.AM and hour == 12:
            calc_hour = 0

        # 날짜를 입력 받은경우
        if date is not None:
            try:
                # str로 되어있는 date를 date타입으로 파싱
                target_date = Date.fromisoformat(date)
            except ValueError:
                raise BotError("잘못된 날짜 입력입니다. 목록에서 골라주세요") from None
            
            target_time = datetime.combine(target_date, time(calc_hour,minute), tzinfo=settings.time_zone)

            if target_time < now:
                raise BotError("이미 지난 시간입니다.")

        # 아닌 경우(시간만)
        else:    
            target_time = now.replace(hour=calc_hour, minute=minute, second=0, microsecond=0)

            # 시간이 이미 지났다면 '내일'로 인식
            if target_time < now:
                target_time += timedelta(days=1)
        
        
        unix_time = int(target_time.timestamp())

        return unix_time

    async def add_party(self, req : PartyCreateReq) -> int:
        """ 파티 추가 후 party_id 반환 """
        party_id = await self.party_repository.add_party(party_info= req)

        await self.party_repository.add_member(party_id,req.leader_id)

        return party_id

    async def edit_party(self,party_id : int, req: PartyEditReq):
        
        now_unix = int(datetime.now(settings.time_zone).timestamp())

        if req.start_at < now_unix:
            raise BotError("이미 지난 시간입니다.")

        now_mem_count = await self.party_repository.count_member(party_id=party_id)

        if req.max_person < now_mem_count:
            raise BotError("현재 인원보다 적은 인원은 설정할 수 없습니다.")
        
        await self.party_repository.edit_party(party_id= party_id, party_info= req)
        

    async def get_members(self,party_id :int ) -> list[int]:
        return await self.party_repository.get_members(party_id)

    async def add_member(self, party_id :int, user_id :int):
        if not await self.party_repository.add_member(party_id, user_id):
            raise BotError("이미 참가해있거나 가득 찬 파티입니다.")

    async def add_members(self, party_id :int, user_ids :list[int]):
        affected_row = await self.party_repository.add_members(party_id, user_ids)
        if affected_row == 0:
            raise BotError("초대에 실패했습니다.")

    async def delete_member(self, party_id :int, user_id :int):
        if not await self.party_repository.delete_member(party_id,user_id):
            raise BotError("파티에 가입되어있지 않습니다.")

    async def disband_party(self, party_id: int, user_id : int):
        party_info = await self.party_repository.get_party_info(party_id=party_id)
        if party_info is None:
            raise BotError("존재하지 않는 파티입니다.")
        
        if party_info.leader_id != user_id:
            raise BotError("파티장만 가능합니다.")

        await self.party_repository.update_party_status(party_id= party_id, party_status= PartyState.DISBANDED)

    async def get_remaining_slots(self, party_id : int)->int:
        """ 남은 자리 수 반환 """
        
        return (await self.get_party_detail(party_id)).remaining_slots


    async def get_party_detail(self, party_id : int) -> PartyDetail:
        
        party_info = await self.party_repository.get_party_info(party_id)
        if not party_info:
            raise BotError("존재하지 않는 파티입니다")
        
        member_info = await self.party_repository.get_members(party_id)

        return PartyDetail.from_dto(party_info, member_info)


    async def close_party(self, party_id:int):
        await self.party_repository.update_party_status(party_id, PartyState.CLOSE)


    async def set_message_id(self, party_id:int, message_id:int):
        try:
            await self.party_repository.set_message_id(party_id,message_id)

        except Exception as e :
            raise BotError("파티 생성 중 에러가 발생했습니다") from e

    async def get_party_list(self, guild_id: int):
        return await self.party_repository.get_party_list(guild_id= guild_id)

