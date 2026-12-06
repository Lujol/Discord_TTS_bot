from datetime import date as Date
from datetime import datetime, time, timedelta

from tts_bot.common import BotError, settings
from tts_bot.database.model import Meridiem


class PartyService:
    def __init__(self):
        pass

    async def get_date_time(self, date :str| None ,meridiem:Meridiem ,hour:int,minute:int):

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
        
        
        # unix_time = int(target_time.timestamp())

        # return unix_time
        return target_time