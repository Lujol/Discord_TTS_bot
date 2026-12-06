import discord
from discord import app_commands
from discord.ext import commands

from tts_bot.common import NotInServerError, get_logger
from tts_bot.core import TTSBot
from tts_bot.database.model import PageRequest
from tts_bot.tts_train.view import TrainPagedView

logger = get_logger(__name__)
class TTSTrainCog(commands.Cog):
    def __init__(self, bot: TTSBot):
        self.bot = bot
        self.tts_trint_service = self.bot.container.tts_trint_service
        
    @app_commands.command(name="tts빠른학습", description="본인 목소리 1~3분짜리 데이터로 학습합니다.(3분 이내로 맞출것)")
    @app_commands.describe(tts_name = '저장 할 tts의 이름')
    async def tts_fast_train(self, interaction: discord.Interaction, tts_name:str):
        
        if not isinstance(interaction.user , discord.Member) or  interaction.guild is None:
            raise NotInServerError()
        
        # 사용 가능한 이름인가
        await self.tts_trint_service.validate_voice_name(interaction.guild.id, tts_name)
        
        # 사용자의 녹음본 데이터 가져오기 
        recording_list = await self.tts_trint_service.get_recording_data(interaction.user.id, PageRequest(page=1, page_size=20))
        
        view = TrainPagedView(
            recording_list=recording_list,
            tts_trint_service=self.tts_trint_servic,
            
        )
    
        await interaction.response.send_message(
            f"**{interaction.user.display_name}**님의 학습 데이터 선택 화면입니다.\n원하는 파일을 체크하고 [학습 시작]을 눌러주세요. \n 합계 총 3분 이내로 골라주세요", 
            view=view, 
            ephemeral=True
        )
    

    
async def setup(bot):
    await bot.add_cog(TTSTrainCog(bot))