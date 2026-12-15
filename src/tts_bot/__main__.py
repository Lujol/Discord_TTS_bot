import asyncio

from tts_bot.common import settings
from tts_bot.common.log import setting_logs
from tts_bot.core import TTSBot, build_container


async def main() -> None:
    if settings.TOKEN is None:
            raise ValueError("환경변수에 DISCORD_TOKEN이 없습니다! .env 파일을 확인하세요.")
    
    # 데이터 저장 용 폴더. 없을 시 생성
    settings.DATA_DIR.mkdir(parents= True,exist_ok=True)
    settings.RECORD_DIR.mkdir(parents= True,exist_ok=True)
    settings.LOG_DIR.mkdir(parents= True, exist_ok=True)
    
    container = await build_container(settings) 

    if settings.ENV == 'dev':
        token  = settings.TEST_TOKEN
    else:
        token = settings.TOKEN
        
    async with TTSBot(container) as bot:
        await bot.start(token)
    
if __name__ == "__main__":

    # logging 세팅
    setting_logs()
    
    asyncio.run(main())
