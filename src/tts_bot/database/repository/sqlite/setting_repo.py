import aiosqlite

from tts_bot.database.model import UserSettingsDTO, UserSettingsReq, UserSpeedReq

from ..db_interface import SettingRepository


class SqliteSettingRepository(SettingRepository):
    def __init__(self, db: aiosqlite.Connection ):
        self.db = db

    async def get_user_settings(self, guild_id :int ,user_id :int) -> UserSettingsDTO:

        async with self.db.execute(
            "SELECT language, gender, type, voice, speed FROM user_settings "
            "WHERE guild_id=? AND user_id=?",
            (guild_id, user_id,)
        ) as cur:
            row = await cur.fetchone()

        # 조회 된 데이터가 없을 경우 기본값 반환
        if row is None:
            return UserSettingsDTO()
        
        return UserSettingsDTO(**dict(row))
    

    async def add_user_settings(self, guild_id :int, user_id :int, data : UserSettingsReq) -> None:
        # enum → 문자열 값
        fields = data.model_dump(exclude_none=True, mode="json")   

        if not fields:
            return

        cols = ", ".join(fields)                                        # language, voice
        marks = ", ".join("?" * len(fields))                            # ?, ?
        updates = ", ".join(f"{c} = excluded.{c}" for c in fields)      # language = excluded.language, ...

        await self.db.execute(
            f"INSERT INTO user_settings (guild_id, user_id, {cols}) VALUES (?, ?, {marks}) "
            f"ON CONFLICT (guild_id, user_id) DO UPDATE SET {updates}",
            (guild_id, user_id, *fields.values()),
        )
        await self.db.commit()
    

    async def add_user_play_speed(self, guild_id :int, user_id :int, data : UserSpeedReq) -> None:

        await self.db.execute(
            "INSERT INTO user_settings (guild_id, user_id, speed) VALUES (?, ?, ?) "
            "ON CONFLICT (guild_id, user_id) DO UPDATE SET speed = excluded.speed",
            (guild_id, user_id, data.speed),
        )
        await self.db.commit()
    
    