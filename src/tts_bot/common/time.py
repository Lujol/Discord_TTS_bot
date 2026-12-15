from datetime import datetime, timedelta

from .config import settings

DAY = timedelta(days=1)
MONTH = timedelta(days=30)

def format_time(target_unix_time:int, now : datetime|None = None)-> str:
    now = now or datetime.now(settings.time_zone)
    ts = target_unix_time
    remaining = timedelta(seconds=target_unix_time - now.timestamp())

    if remaining < DAY:                       # 1. 하루 미만
        return f"<t:{ts}:R>"                  #    → x시간 후
    if remaining < MONTH:                     # 2. 하루 이상
        return f"<t:{ts}:R> <t:{ts}:t>"       #    → 19일 후 오후 6:05
    return f"<t:{ts}:s>"                      # 3. 한 달 이상 → 2027. 01. 15. 오후 6:05

