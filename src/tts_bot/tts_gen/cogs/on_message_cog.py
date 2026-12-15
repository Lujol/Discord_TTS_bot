import discord
from discord.ext import commands

from tts_bot.common import get_logger
from tts_bot.common.error_handler import BotError

logger = get_logger(__name__)
class MessageCog(commands.Cog):
    def __init__(self, bot):
        self.bot  = bot
        self.tts_gen_service = self.bot.container.tts_gen_service
    
    @commands.Cog.listener()
    async def on_message(self, message: discord.Message):
        
        # 1. 봇이 보낸 메시지는 무시
        if message.author == self.bot.user or message.author.bot:
            return

        # 2. 길드 여부
        if message.guild is None or not isinstance(message.author , discord.Member):
            return 
        
        member = message.author
        
        try:
            await self.tts_gen_service.on_message(message.channel.id, member, message.content)
            
        except Exception as e:
            if isinstance(e, BotError):
                await message.reply(str(e), delete_after=3)
                logger.info(f"{message.author.id}: {e}")
            else:
                await message.reply("처리 중 에러가 발생했습니다. 봇 관리자에게 문의해주세요", delete_after=3)
                logger.error(f"{message.author.id}",exc_info=e)

        


async def setup(bot):
    await bot.add_cog(MessageCog(bot))