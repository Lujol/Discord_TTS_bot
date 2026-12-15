import discord
from discord import app_commands
from discord.ext import commands

from tts_bot.common.ui import toast
from tts_bot.tts_gen.service import TTSGenService


class TTSChannelCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.tts_gen_service : TTSGenService = self.bot.container.tts_gen_service
            
    @app_commands.command(name="tts채널등록", description="해당 채널의 채팅은 TTS가 말해줍니다")
    async def add_channel(self, interaction: discord.Interaction):
        
        # 1. 채널 존재 확인
        if interaction.channel is None:
            return await toast("채널을 찾을 수 없습니다",interaction)
        
        # 2. 상호작용이 발생한 채널의 ID 가져오기
        channel_id: int = interaction.channel.id 

        # 3. 채널 등록
        if not await self.tts_gen_service.add_tts_channel(channel_id):
            return await toast("이미 TTS 채널로 등록되어 있는 채널입니다.", interaction)
        else:
            return await interaction.response.send_message(f"<#{channel_id}> 채널이 TTS 채널로 성공적으로 등록되었습니다!", ephemeral=False)


    @app_commands.command(name="tts채널삭제", description="해당 채널을 TTS 리딩 범위에서 제거합니다")
    async def delete_channel(self, interaction: discord.Interaction):
        
        # 1. 채널 존재 확인
        if interaction.channel is None:
            return await toast("채널을 찾을 수 없습니다",interaction)

        # 2. 상호작용이 발생한 채널의 ID 가져오기
        channel_id: int = interaction.channel.id

        # 3. 채널 제거
        if await self.tts_gen_service.delete_tts_channel(interaction.channel.id):
            # 3.1 제거 성공 시 
            return await interaction.response.send_message(f"<#{channel_id}> 채널이 TTS 채널에서 제거되었습니다!", ephemeral=False)
            
        else:
            # 3.2 등록되어 있지 않으면
            return await toast("TTS채널로 등록되어 있지 않습니다.", interaction)

    # @TODO 현 서버의 TTS 채널 목록을 보여주는 기능 추가

async def setup(bot :commands.Bot):
    await bot.add_cog(TTSChannelCog(bot))