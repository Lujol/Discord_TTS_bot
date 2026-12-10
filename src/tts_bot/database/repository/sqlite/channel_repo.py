import aiosqlite

from tts_bot.common import get_logger

from ..db_interface import ChannelRepository

logger = get_logger(__name__)

class SqliteChannelRepository(ChannelRepository):

    def __init__(self, db: aiosqlite.Connection ):
        self.db = db

    async def get_all_tts_channels(self) -> set[int]:

        async with self.db.execute("SELECT channel_id FROM tts_channel") as cur:
            rows = await cur.fetchall()

        return {row["channel_id"] for row in rows}


    async def add_tts_channel(self, channel_id: int, guild_id: int) -> None:

        await self.db.execute(
            "INSERT INTO tts_channel(channel_id, guild_id) VALUES (?,?)", 
            (channel_id, guild_id),
        )
        await self.db.commit()

    async def delete_tts_channels(self, channel_id: int) -> None:
        await self.db.execute(
            "DELETE FROM tts_channel WHERE channel_id = ?", 
            (channel_id,),
        )
        await self.db.commit()

