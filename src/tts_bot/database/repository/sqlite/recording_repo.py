from datetime import datetime

import aiosqlite

from tts_bot.common.config import settings
from tts_bot.common.paging import make_page_response
from tts_bot.database.model import (
    PageRequest,
    PageResponse,
    UserRecordingDTO,
)

from ..db_interface import RecordingRepository


class SqliteRecordingRepository(RecordingRepository):

    def __init__(self, db: aiosqlite.Connection ):
        self.db = db


    async def get_user_recording_list(self, user_id:int, page_req:PageRequest) -> PageResponse:

        async with self.db.execute(
            "SELECT COUNT(*) FROM recording WHERE user_id = ?", (user_id,)
        ) as cur:
            (max_item,) = await cur.fetchone()

        offset = (page_req.page - 1) * page_req.page_size

        async with self.db.execute(
            "SELECT file_name, duration, created_at "
            "FROM recording "
            "WHERE user_id = ? "
            "ORDER BY created_at DESC, id DESC " 
            "LIMIT ? OFFSET ?",
            (user_id, page_req.page_size, offset),
        ) as cur:
            rows = await cur.fetchall()

        items = [
            UserRecordingDTO(
                file_name=row["file_name"],
                label=self._make_label(row["created_at"], row["duration"]),
                duration=row["duration"],
                time_stamp=row["created_at"],
            )
            for row in rows
        ]

        return make_page_response(items=items, max_item=max_item, page_req=page_req)


    @staticmethod
    def _make_label(created_at: int, duration: float) -> str:
        date_str = datetime.fromtimestamp(created_at, tz=settings.time_zone).strftime("%Y-%m-%d %H:%M:%S")
        return f"[{date_str}] ({duration:.1f}초)"

