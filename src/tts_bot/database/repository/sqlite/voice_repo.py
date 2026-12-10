import aiosqlite

from tts_bot.common.paging import make_page_response
from tts_bot.database.model import (
    PageRequest,
    PageResponse,
    SaveCustomVoiceDTO,
    VoiceInfoDTO,
)

from ..db_interface import VoiceRepository


class SqliteVoiceRepository(VoiceRepository):
    def __init__(self, db: aiosqlite.Connection ):
        self.db = db


    async def get_custom_voice_list(self, guild_id: int, page_req: PageRequest) -> PageResponse:
        async with self.db.execute(
            "SELECT COUNT(*) FROM custom_voice WHERE guild_id = ?", (guild_id,)
        ) as cur:
            (max_item,) = await cur.fetchone()

        offset = (page_req.page - 1) * page_req.page_size
        
        async with self.db.execute(
            "SELECT label, voice_id, model, provider "
            "FROM custom_voice " 
            "WHERE guild_id = ? "
            "ORDER BY created_at, id " 
            "LIMIT ? OFFSET ? ;",
            (guild_id ,page_req.page_size, offset )
        ) as cur:
            rows = await cur.fetchall()

        items = [VoiceInfoDTO(**dict(row)) for row in rows]

        return make_page_response(items, max_item, page_req)
        


    async def find_custom_voice_info(self, guild_id :int, label: str | None) -> VoiceInfoDTO | None :

        async with self.db.execute(
            "SELECT label, voice_id, model, provider "
            "FROM custom_voice "
            "WHERE guild_id = ? AND label = ? ",
            (label ,)
        ) as cur:
            row = await cur.fetchone()

        return VoiceInfoDTO(**dict(row)) if row else None
    

    async def get_google_voice(self, page_req: PageRequest) -> PageResponse:
        async with self.db.execute(
            "SELECT COUNT(*) FROM google_voice "
        ) as cur:
            (max_item,) = await cur.fetchone()

        offset = (page_req.page - 1) * page_req.page_size
        
        async with self.db.execute(
            "SELECT voice_id, label, language, gender, model  "
            "FROM google_voice " 
            "ORDER BY label " 
            "LIMIT ? OFFSET ? ;",
            (page_req.page_size, offset )
        ) as cur:
            rows = await cur.fetchall()

        items = [VoiceInfoDTO(**dict(row)) for row in rows]

        return make_page_response(items, max_item, page_req)
    

    async def save_custom_voice(self, guild_id: int, data: SaveCustomVoiceDTO) -> None:

        await self.db.execute(
            "INSERT INTO custom_voice(guild_id, label, voice_id, model, provider ) "
            "VALUES (?, ?, ?, ?, ?)",
            (guild_id, data.label, data.voice_id, data.model, data.provider )
        )
        await self.db.commit()