import asyncio

from tts_bot.core import setting_logs, TTSBot, build_container
from tts_bot.common import settings
            

async def main() -> None:
    if settings.TOKEN is None:
            raise ValueError("환경변수에 DISCORD_TOKEN이 없습니다! .env 파일을 확인하세요.")
    
    # 데이터 저장 용 폴더. 없을 시 생성
    settings.DATA_DIR.mkdir(parents= True,exist_ok=True)
    settings.RECORD_DIR.mkdir(parents= True,exist_ok=True)
    settings.LOG_DIR.mkdir(parents= True, exist_ok=True)
    
    container = await build_container(settings)
    
    async with TTSBot(container) as bot:
        await bot.start(settings.TOKEN)
    
    

if __name__ == "__main__":

    # logging 세팅
    setting_logs()
    
    asyncio.run(main())
