from datetime import datetime, timedelta

import discord
from discord import app_commands
from discord.ext import commands

from tts_bot.common import NotInServerError, get_logger, settings
from tts_bot.core import TTSBot
from tts_bot.database.model import Meridiem, PartyCreateReq, PartyDTO
from tts_bot.common.ui import toast

from ..view import PartyView, PartyListView


logger = get_logger(__name__)

WEEKDAYS = "월화수목금토일"
class PartyCog(commands.Cog):
    
    def __init__(self, bot: TTSBot):
        self.bot = bot 
        self.party_service = self.bot.container.party_service
        
    @app_commands.command(name="파티모집", description="함께 모험을 떠날 파티원을 찾아보세요")
    @app_commands.choices(meridiem=[
        app_commands.Choice(name="오전", value="am"),
        app_commands.Choice(name="오후", value="pm")
    ],
        # 1부터 12까지 1시간 단위
        hour=[app_commands.Choice(name=f"{i}시", value=i) for i in range(1, 13)], # type: ignore
        # 0부터 50까지 5분 단위
        minute=[app_commands.Choice(name=f"{i:02d}분", value=i) for i in range(0, 60, 5)] # type: ignore
    )
    @app_commands.describe(game = '할거',person = '모집 인원',meridiem = '오전/오후', hour='시',minute='분' ,detail='상세내용', date='날짜 (생략 시 가장 가까운 시간)')
    async def party(self, interaction: discord.Interaction,game:str,person:int,meridiem:Meridiem ,hour:int,minute:int  ,detail:str|None=None, date:str|None=None):
        
        if not isinstance(interaction.user , discord.Member) or  interaction.guild is None:
            raise NotInServerError()

        logger.info(f"test: {date}")
        # date 출력 예시 : 2026-12-10
        
        target_unix_time = await self.party_service.get_unix_time(date,meridiem, hour, minute)

        # time_stamp = self.party_service.format_time(target_unix_time)

        party_req : PartyCreateReq = PartyCreateReq(
                        guild_id= interaction.guild.id ,
                        channel_id= interaction.channel_id,
                        leader_id= interaction.user.id ,
                        game= game,
                        max_person= person,
                        start_at= target_unix_time,
                        detail= detail
                    )
        party_id = await self.party_service.add_party(party_req)

        party_info = await self.party_service.get_party_detail(party_id)
        
        view = PartyView(data= party_info)

        msg = await interaction.response.send_message(view=view)

        await self.party_service.set_message_id(party_id, msg.message_id)

    # date 자동완성 
    @party.autocomplete("date")
    async def date_autocomplete(self,interaction: discord.Interaction, current: str ):
        today = datetime.now(settings.time_zone).date()
        choices = []
        for i in range(90):                      # 90일 이내
            d = today + timedelta(days=i)
            prefix = {0: "오늘 ", 1: "내일 "}.get(i, "")
            name = f"{prefix}{d.month}월 {d.day}일 ({WEEKDAYS[d.weekday()]})"
            search = f"{name} {d.month}/{d.day} {d:%m%d}"
            if current.strip() in search:
                choices.append(app_commands.Choice(name=name, value=d.isoformat()))
            if len(choices) == 25:
                break
        return choices

    @app_commands.command(name="파티목록", description="현재 서버의 열려있는 파티를 조회")
    async def get_party_list(self,interaction: discord.Interaction):
        if not isinstance(interaction.user , discord.Member) or  interaction.guild is None:
            raise NotInServerError()

        party_list: list[PartyDTO] = await self.party_service.get_party_list(interaction.guild.id)

        if not party_list:
            return await toast(messege="열려있는 파티가 없어요.", interaction=interaction)
        party_list = party_list[:25]

        view = PartyListView(party_list= party_list, party_service= self.party_service)
        await interaction.response.send_message(content="이 서버의 파티 목록입니다. 선택하면 맨 아래로 끌어내려집니다!", view= view, ephemeral= True)


async def setup(bot):
    await bot.add_cog(PartyCog(bot))