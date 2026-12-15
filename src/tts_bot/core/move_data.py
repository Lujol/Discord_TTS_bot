"""기존 JSON / 녹음 폴더 데이터를 SQLite(bot.db)로 옮기는 1회성 스크립트.

실행: poetry run python -m tts_bot.core.move_data
(Docker: docker compose exec <서비스명> python -m tts_bot.core.move_data)

- 여러 번 실행해도 안전함 (이미 있는 행은 건너뜀, 기존 DB 값을 덮어쓰지 않음)
- tts 채널의 guild_id는 Discord API로 조회하므로 봇 토큰이 필요함 (게이트웨이 접속 없이 REST만 사용)
"""

import asyncio
import json
import wave
from pathlib import Path

import aiosqlite
import discord

from tts_bot.common import settings
from tts_bot.common.log import get_logger, setting_logs

from .sqlite_init import init_db

logger = get_logger(__name__)

SETTINGS_JSON = settings.DATA_DIR / settings.settings
CUSTOM_VOICE_JSON = settings.DATA_DIR / settings.custom_voice_list
TTS_CHANNEL_JSON = settings.DATA_DIR / settings.target_channel_list


def load_json(path: Path, default):
    if not path.exists():
        logger.warning(f"[skip] {path} 파일이 없습니다.")
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        logger.warning(f"[skip] {path} 파일이 비어있거나 JSON 형식이 아닙니다.")
        return default


def get_wav_duration(path: Path) -> float:
    try:
        with wave.open(str(path), "rb") as f:
            return f.getnframes() / f.getframerate()
    except Exception:
        return 0.0


# ---------------------------------------------------------------- user_settings
async def move_user_settings(db: aiosqlite.Connection) -> int:
    data: dict = load_json(SETTINGS_JSON, {})
    count = 0

    for guild_id, users in data.items():
        for user_id, s in users.items():
            cur = await db.execute(
                "INSERT INTO user_settings (guild_id, user_id, language, gender, type, voice, speed) "
                "VALUES (?, ?, ?, ?, ?, ?, ?) "
                "ON CONFLICT (guild_id, user_id) DO NOTHING",
                (
                    int(guild_id),
                    int(user_id),
                    s.get("language", "ko-KR"),
                    s.get("gender", "neutral"),
                    s.get("type", "default"),
                    s.get("voice"),
                    float(s.get("speed", 1.0)),
                ),
            )
            count += cur.rowcount

    return count


# ---------------------------------------------------------------- custom_voice
async def move_custom_voices(db: aiosqlite.Connection) -> int:
    data: dict = load_json(CUSTOM_VOICE_JSON, {})
    count = 0

    for guild_id, voices in data.items():
        for label, v in voices.items():
            if not v.get("voice_id"):
                logger.warning(f"[skip] voice_id 없음: guild={guild_id}, label={label}")
                continue

            cur = await db.execute(
                "INSERT INTO custom_voice (guild_id, label, voice_id, model, provider) "
                "VALUES (?, ?, ?, ?, ?) "
                "ON CONFLICT (guild_id, label) DO NOTHING",
                (
                    int(guild_id),
                    v.get("label", label),
                    v["voice_id"],
                    v.get("model") or settings.DEFAULT_ELEVENLABS_MODEL,
                    v.get("provider", "elevenlabs"),
                ),
            )
            count += cur.rowcount

    return count


# ---------------------------------------------------------------- tts_channel
async def move_tts_channels(db: aiosqlite.Connection) -> int:
    channel_ids: list = load_json(TTS_CHANNEL_JSON, [])
    if not channel_ids:
        return 0

    token = settings.TEST_TOKEN if settings.ENV == "dev" else settings.TOKEN
    if not token:
        logger.error("[skip] 봇 토큰이 없어 tts 채널을 옮기지 못했습니다.")
        return 0

    count = 0
    client = discord.Client(intents=discord.Intents.none())
    try:
        await client.login(token)  # REST 로그인만 (게이트웨이 접속 X)

        for channel_id in channel_ids:
            try:
                channel = await client.fetch_channel(int(channel_id))
            except (discord.NotFound, discord.Forbidden) as e:
                logger.warning(f"[skip] 채널 조회 실패 {channel_id}: {e}")
                continue

            guild = getattr(channel, "guild", None)
            if guild is None:
                logger.warning(f"[skip] 서버 채널이 아님: {channel_id}")
                continue

            cur = await db.execute(
                "INSERT INTO tts_channel (channel_id, guild_id) VALUES (?, ?) "
                "ON CONFLICT (channel_id) DO NOTHING",
                (channel.id, guild.id),
            )
            count += cur.rowcount
    finally:
        await client.close()

    return count


# ---------------------------------------------------------------- recording
async def move_recordings(db: aiosqlite.Connection) -> int:
    record_dir = settings.RECORD_DIR
    if not record_dir.exists():
        logger.warning(f"[skip] {record_dir} 폴더가 없습니다.")
        return 0

    count = 0
    for path in sorted(record_dir.glob("*.wav")):
        # verify_{user_id}.wav 등 학습용이 아닌 파일 제외
        if path.name.startswith("verify_"):
            continue

        # 파일명 구조: {user.name}_{user_id}_{timestamp}.wav  (user.name에 _가 들어갈 수 있으니 뒤에서부터)
        parts = path.stem.split("_")
        if len(parts) < 3:
            logger.warning(f"[skip] 파일명 형식이 다름: {path.name}")
            continue

        try:
            user_id = int(parts[-2])
            created_at = int(parts[-1])
        except ValueError:
            logger.warning(f"[skip] 파일명에서 user_id/시각을 읽지 못함: {path.name}")
            continue

        # wave는 동기 I/O라 스레드에서 계산
        duration = await asyncio.to_thread(get_wav_duration, path)

        cur = await db.execute(
            "INSERT INTO recording (user_id, file_name, duration, created_at) "
            "VALUES (?, ?, ?, ?) "
            "ON CONFLICT (file_name) DO NOTHING",
            (user_id, path.name, duration, created_at),
        )
        count += cur.rowcount

    return count


# ---------------------------------------------------------------- main
async def main() -> None:
    settings.DATA_DIR.mkdir(parents=True, exist_ok=True)
    db = await init_db(settings.DB_PATH_STR, settings.SCHEMA_PATH)

    try:
        results = {
            "user_settings": await move_user_settings(db),
            "custom_voice": await move_custom_voices(db),
            "tts_channel": await move_tts_channels(db),
            "recording": await move_recordings(db),
        }
        # 전부 성공했을 때만 한 번에 반영
        await db.commit()
    except Exception:
        await db.rollback()
        logger.exception("이전 중 오류 발생 — 변경 사항을 모두 되돌렸습니다.")
        raise
    finally:
        await db.close()

    for table, n in results.items():
        logger.info(f"{table}: {n}건 추가")


if __name__ == "__main__":
    setting_logs()
    asyncio.run(main())
