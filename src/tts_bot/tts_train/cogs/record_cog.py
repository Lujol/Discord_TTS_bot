import discord
from discord import app_commands
from discord.ext import commands

from tts_bot.common import get_logger
from tts_bot.common.ui import toast
from tts_bot.database.model.schemas import PageRequest, PageResponse

from ..service import RecordService
from ..view import RecordingView, RecordView


class RecordCog(commands.Cog):
    
    def __init__(self, bot):
        self.bot = bot

        self.record_service : RecordService = self.bot.container.record_service
        
        self.logger = get_logger(__name__)
    @app_commands.command(name="녹음",description="tts 학습 용 녹음")
    # @app_commands.describe(mode='개인/전체 녹음 골라주세요 전체 녹음으로도 각 사용자별로 따로 녹음 됩니다!')
    # @app_commands.choices(mode=[
    #     app_commands.Choice(name="개인 녹음", value="personal"),
    #     app_commands.Choice(name="전체 녹음", value="Public")
    # ])
    #async def record(self, interaction: discord.Interaction, mode: app_commands.Choice[str]):
    async def record(self, interaction: discord.Interaction):

        member = interaction.user

        if not isinstance(member, discord.Member) or interaction.guild is None:
            return await toast("서버에서만 사용 가능합니다.", interaction)

        await interaction.response.defer(ephemeral= True)

        await self.record_service.start_recording(member)

        view : RecordView = RecordView(record_service=self.record_service, member=member)


        view.message = await interaction.followup.send(
            "녹음 중 ...",
            view=view, 
            ephemeral=True,
            wait= True
        )

    @app_commands.command(name="녹음종료",description="녹음을 종료합니다")
    async def exit_record(self,  interaction: discord.Interaction):

        if not isinstance(interaction.user , discord.Member) or  interaction.guild is None:
            return await toast("서버에서만 사용 가능합니다.", interaction)

        recording_time = await self.record_service.stop_recording(interaction.user)
        
        if recording_time is None:
            self.logger.error(f"녹음 종료 중 문제 발생 : {interaction.user.id}")
            return await toast("녹음 종료 중 문제 발생", interaction=interaction)

        await interaction.response.send_message(
            f"녹음 완료 \n 총 녹음 시간: {recording_time}",
            ephemeral=True
        )

    @app_commands.command(name="녹음목록" , description="사용자의 녹음 된 파일 목록입니")
    async def recording_list(self,  interaction: discord.Interaction):

        member = interaction.user

        if not isinstance(member , discord.Member) or  interaction.guild is None:
            return await toast("서버에서만 사용 가능합니다.", interaction)

        # 첫 화면 제작
        res : PageResponse = await self.record_service.get_recording_data(user_id=member.id, page_req= PageRequest(page=1, page_size = 20))

        view = RecordingView(record_service=self.record_service, member=member, init_data= res)
        
        return  await interaction.response.send_message(
            f"**{member.display_name}**님의 녹음 기록입니다.", 
            view=view, 
            ephemeral=True
        )



    
async def setup(bot):
    await bot.add_cog(RecordCog(bot))