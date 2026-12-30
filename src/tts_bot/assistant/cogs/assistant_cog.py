from discord import Embed, Member, Message
from discord.ext import commands

from tts_bot.common import get_logger
from tts_bot.common.error_handler import BotError
from tts_bot.core import TTSBot

logger = get_logger(__name__)
class AssistantCog(commands.Cog):
    def __init__(self, bot : TTSBot):
        self.bot = bot
        self.assistant_service = self.bot.container.assistant_service

    @commands.Cog.listener()
    async def on_message(self, message: Message):

        # 1. 봇이 보낸 메시지는 무시
        if message.author == self.bot.user or message.author.bot:
            return

        # 2. 길드 여부
        if message.guild is None or not isinstance(message.author , Member):
            return 

        # 3. 호출 여부
        called = (
            self.bot.user in message.mentions
            or message.content.startswith(("안녕로봇아","안녕로봇" ,"안녕봇", "이력서","이력서야"))
        )
        
        if not called:
            return

        # reply = await message.reply(content="생각 중..", mention_author= False)
        reply = await message.channel.send(content="생각 중..")
        try:
            res = await self.assistant_service.handle(message=message)
            embed = Embed(description=res, color=0x66dd66)
            await reply.edit(content= None, embed=embed)  
            # await message.reply(content= res, mention_author= False) #1번
            # await message.channel.send(embed=embed) #2번
            # await message.channel.send(content= res) #3번
            
        except  BotError as e:
            await reply.edit(content = str(e))
            logger.info(f"{message.author.id}: {e}")
            
        except Exception as e:
            await reply.edit(content = "처리 중 에러가 발생했습니다. 봇 관리자에게 문의해주세요")
            logger.error(f"{message.author.id}",exc_info=e)

async def setup(bot):
    await bot.add_cog(AssistantCog(bot))