import discord
from discord import app_commands
from discord.ext import commands

from tts_bot.common.ui import toast

from ..service import TTSGenService
from ..view import VoiceSettingView


class VoiceSelectCog(commands.Cog):
    
    def __init__(self, bot):
        self.bot = bot
        self.tts_gen_service : TTSGenService = self.bot.container.tts_gen_service
    
    @app_commands.command(name="목소리", description="tts 목소리 설정")
    async def voice(self, interaction: discord.Interaction):
        # 1. 서버에서만 사용 가능
        if interaction.guild is None :
            return await toast("서버에서만 사용 가능합니다!", interaction= interaction)
        
        view = VoiceSettingView(self.tts_gen_service)
        await interaction.response.send_message("tts 설정은 개인별로 저장됩니다.",view=view,ephemeral=True)


        
    @app_commands.command(name="속도", description="tts 속도 설정, 개인별로 저장됩니다")
    @app_commands.choices(
        speed=[app_commands.Choice(name=f"{i * 0.25}배", value=i * 0.25) for i in range(2, 9)]
    )
    @app_commands.describe(speed = 'tts 속도')
    async def voice_speed(self, interaction: discord.Interaction, speed:float):

        # 1. 서버에서만 사용 가능
        if interaction.guild is None :
            return await toast("서버에서만 사용 가능합니다!", interaction= interaction)
        
        server_id: int = interaction.guild.id
        user_id : int = interaction.user.id
        
        # 2. 속도 저장
        await self.tts_gen_service.set_user_voice_speed(server_id= server_id, 
                                                       user_id= user_id, 
                                                       speed= speed )
        # 3. 완료 메세지    
        return await toast("설정이 완료 되었습니다!", interaction= interaction)
       
        
async def setup(bot):
    await bot.add_cog(VoiceSelectCog(bot))