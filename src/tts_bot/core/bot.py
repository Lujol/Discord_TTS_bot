import discord
from discord.ext import commands

from tts_bot.common.config import settings
from tts_bot.common.error_handler import handle_interaction_error
from tts_bot.common.log import get_logger
from tts_bot.general.view.party_view import (
    PartyDisbandButton,
    PartyExitButton,
    PartyInviteButton,
    PartyJoinButton,
    PartyMentionButton,
    PartySettingButton,
    PartyResendButton
)

from .setup import Container

logger = get_logger(__name__)
class TTSBot(commands.Bot):
    def __init__(self, container: Container):
        intents = discord.Intents.default()
        intents.message_content = True 
        intents.members = True
        
        super().__init__(
            command_prefix="!",  
            intents=intents,
            help_command=None   
        )
        
        # 의존성 주입을 위함.
        # cog 생성시에는 Bot 객체만을 인자로 받는데(setup(bot)), 이를 우회하기 위해 Bot객체 내에 컨테이너를 넣어 전달하는 방식 
        self.container = container
        
            
    async def setup_hook(self):
        
        await self.load_extensions()

        logger.info("test server : 슬래시 커맨드 동기화 진행 중.. ")
        
        if settings.TEST_SERVER_Id:
            test_guild = discord.Object(id=settings.TEST_SERVER_Id)
                    
            self.tree.copy_global_to(guild=test_guild)
            
            await self.tree.sync(guild=test_guild)
            
        else:            
            logger.error("환경변수에 TEST_SERVER_Id가 없습니다! .env 파일을 확인하세요.")
            
        logger.info("test server : 슬래시 커맨드 동기화 완료 ")

        self.tree.on_error = handle_interaction_error
        

        
        # 전역 동기화 (전체 서버 적용, 디스코드 캐시 때문에 최대 1시간 소요될 수 있음)
        logger.info("all server : 슬래시 커맨드 동기화 진행 중.. ")
        await self.tree.sync() 
        logger.info("all server : 슬래시 커맨드 동기화 완료 ")

        #-------------------------------------------------------------------
        # dynamic item 추가 
        # -> 봇 재시작 시 기존에 있던 view, 버튼 등을 동기화
        self.add_dynamic_items(PartyJoinButton, PartyExitButton, PartyInviteButton,
                       PartyMentionButton, PartySettingButton, PartyDisbandButton, PartyResendButton)

    #  봇이 성공적으로 디스코드에 연결되었을 때
    async def on_ready(self):
        # 봇 상태 메시지 설정
        await self.change_presence(activity=discord.Game(name="TTS 봇"))

    # async def load_extensions(self):
    #     for filename in os.listdir('tts_bot/cogs'):
    #         if filename.endswith('.py'):
    #             extension = 'tts_bot.cogs.' + filename[:-3]
    #             self.logger.info(f"{extension} 모듈을 불러왔습니다.")
    #             await self.load_extension(extension)
            
    async def load_extensions(self):
        for path in sorted(settings.PACKAGE_DIR.glob("*/cogs/*.py")):
            if path.name.startswith("_"):
                continue
            relative = path.relative_to(settings.PACKAGE_DIR.parent).with_suffix("")
            extension = ".".join(relative.parts)
            await self.load_extension(extension)
            logger.info(f"{extension} 모듈을 불러왔습니다.")