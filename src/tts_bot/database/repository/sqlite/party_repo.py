import json

import aiosqlite

from tts_bot.database.model import PartyCreateReq, PartyDTO, PartyEditReq, PartyState

from ..db_interface import PartyRepository


class SqlitePartyRepository(PartyRepository):
    def __init__(self, db: aiosqlite.Connection ):
        self.db = db
    
    async def add_party(self, party_info :PartyCreateReq) -> int:
        cur = await self.db.execute(
            "INSERT INTO party(guild_id,channel_id,leader_id,"
            "game,max_person, start_at, detail)"
            "VALUES (?,?,?,?,?,?,?)",
            (party_info.guild_id, party_info.channel_id, party_info.leader_id, party_info.game, party_info.max_person, party_info.start_at, party_info.detail)
        )
        await self.db.commit() 
        return cur.lastrowid
    
    async def set_message_id(self, party_id : int, message_id : int) -> None:
        await self.db.execute(
            "UPDATE party "
            "SET message_id = ? "
            "WHERE id = ? ",
            (message_id, party_id)
        )
        await self.db.commit()

    async def get_party_info(self, party_id:int) -> PartyDTO | None:
        async with self.db.execute(
            "SELECT  * "
            "FROM party "
            "WHERE id = ? ",
            (party_id, )
        ) as cur:
            row = await cur.fetchone()

        return PartyDTO(**dict(row)) if row else None
    
    
    async def get_party_list(self, guild_id:int) -> list[PartyDTO]:
        async with self.db.execute(
            "SELECT  * "
            "FROM party "
            "WHERE guild_id =  ?  AND status = 'open' "
            "ORDER BY start_at ",
            (guild_id, )
        ) as cur:
            rows = await cur.fetchall()

        return [PartyDTO(**dict(row)) for row in rows]

    
    async def edit_party(self, party_id:int, party_info :PartyEditReq) -> None:
        await self.db.execute(
            "UPDATE party "
            "SET game = ?, max_person = ?, start_at =?, detail =? "
            "WHERE id = ? ",
            (party_info.game, party_info.max_person, party_info.start_at, party_info.detail, party_id)
        )
        await self.db.commit()

    
    async def delete_party(self, party_id:int) -> None:
        await self.db.execute(
            "DELETE FROM party "
            "WHERE id = ? ",
            (party_id, )
        )
        await self.db.commit()

    
    async def update_party_status(self, party_id:int, party_status: PartyState) -> None:
        await self.db.execute(
            "UPDATE party "
            "SET status = ? "
            "WHERE id = ? ",
            (party_status ,party_id, )
        )
        await self.db.commit()


    
    async def add_member(self, party_id:int, user_id: int) -> bool:
        cur = await self.db.execute(
            "INSERT INTO party_member (party_id, user_id) SELECT ?, ? "
            "WHERE (SELECT COUNT(*) FROM party_member WHERE party_id = ?) "
            "    < (SELECT max_person FROM party WHERE id = ? AND status = 'open') "
            "ON CONFLICT (party_id, user_id) DO NOTHING",
            (party_id, user_id, party_id, party_id),
        )
        await self.db.commit()

        return cur.rowcount == 1

    async def add_members(self, party_id: int, user_ids: list[int]) -> int:
        cur = await self.db.execute(
            "INSERT INTO party_member (party_id, user_id) "
            "SELECT p.id, new.value "
            "FROM party p, json_each(:ids) AS new "
            "WHERE p.id = :party_id "
            "  AND p.status = 'open' "
            "  AND new.value NOT IN (SELECT user_id FROM party_member WHERE party_id = :party_id) "
            "  AND (SELECT COUNT(*) FROM party_member WHERE party_id = :party_id) "
            "    + (SELECT COUNT(*) FROM json_each(:ids) "
            "       WHERE value NOT IN (SELECT user_id FROM party_member WHERE party_id = :party_id)) "
            "    <= p.max_person",
            {"party_id": party_id, "ids": json.dumps(user_ids)},
        )
        await self.db.commit()
        return cur.rowcount   
    
    async def get_members(self,party_id:int) -> list[int]:
        async with self.db.execute(
            "SELECT user_id "
            "FROM party_member "
            "WHERE party_id = ? "
            "ORDER BY joined_at, rowid ",
            (party_id, )
        ) as cur:
            rows = await cur.fetchall()

        return [row["user_id"] for row in rows]

    
    async def delete_member(self,party_id:int, user_id: int) -> bool:
        cur = await self.db.execute(
            "DELETE FROM party_member "
            "WHERE party_id = ? AND user_id = ? ",
            (party_id, user_id )
        )
        await self.db.commit()

        return cur.rowcount == 1


    async def count_member(self, party_id:int) -> int:
        async with self.db.execute(
            "SELECT COUNT(*) "
            "FROM party_member " 
            "WHERE party_id = ? ",
            (party_id, )
        ) as cur:
            row = await cur.fetchone()

        count = row[0]

        return count