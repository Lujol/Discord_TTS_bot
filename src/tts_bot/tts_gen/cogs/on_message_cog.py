import discord
from discord.ext import commands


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
        
        await self.tts_gen_service.on_message(message.channel.id, member, message.content)


async def setup(bot):
    await bot.add_cog(MessageCog(bot))