from pathlib import Path

import aiosqlite


async def init_db(db_path: Path, schema_path: Path)-> aiosqlite.Connection:
    db = await aiosqlite.connect(db_path)
    # 조회 결과를 dict 형태로 출력가능하게 해줌
    # ('user1','data1') > ['user':'user1', 'data':'data1']
    db.row_factory = aiosqlite.Row

    await db.execute("PRAGMA foreign_keys = ON")
    await db.execute("PRAGMA journal_mode = WAL")

    # 테이블 update
    schema = (schema_path).read_text(encoding="utf-8")
    await db.executescript(schema)
    await db.commit()

    return db