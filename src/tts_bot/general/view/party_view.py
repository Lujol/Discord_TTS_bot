from datetime import datetime

import discord
from discord.ui import (
    ActionRow,
    Button,
    Container,
    DynamicItem,
    Label,
    TextDisplay,
    TextInput,
    UserSelect,
)
from pydantic import ValidationError

from tts_bot.common import BotError, format_time, handle_interaction_error, settings
from tts_bot.common.ui import (
    BaseLayoutView,
    BaseModal,
    refresh_view_interaction,
    refresh_view_with_id,
    resend_view,
    toast,
)
from tts_bot.database.model import (
    PARTY_EDIT_FORM_ERROR,
    PartyDetail,
    PartyEditForm,
    PartyEditReq,
)

from ..service import PartyService


class PartyView(BaseLayoutView):
    def __init__(self, data: PartyDetail):
        super().__init__(timeout=None)

        formated_time = format_time(target_unix_time=data.start_at)

        self.add_item(TextDisplay(f"**<@{data.leader_id}>**님의 파티"))
        
        self.container = PartyContainer(formated_time ,data)
        
        self.add_item(self.container)
        
       
class PartyContainer(Container):
    def __init__(self,formated_time:str ,data :PartyDetail,accent_color: discord.Color | int | None = discord.Color.brand_green()) -> None:
        super().__init__(accent_color=accent_color)

        self.data = data
        self.party_id = data.id
        self.formated_time = formated_time

        # 화면 생성
        self.build_container()

        
    def build_container(self):
        self.clear_items()
        
        detail_text = f"\n\n{self.data.detail}" if self.data.detail else ""
        
        self.add_item(TextDisplay(f" ## {self.data.game}\t\t\t\t{self.formated_time}  {detail_text}\n### 파티원\t\t\t\t\t\t{len(self.data.members)}/{self.data.max_person}\n"))
        
        member_text = "\n".join([f"• <@{member}>" for member in self.data.members])
 
        self.add_item(TextDisplay(f"{member_text}\n\n⠀"))
        
        button_row = ActionRow()
        button_row.add_item(PartyJoinButton(self.party_id))
        button_row.add_item(PartyInviteButton(self.party_id))
        button_row.add_item(PartyExitButton(self.party_id))

        button_row_2 = ActionRow()
        button_row_2.add_item(PartySettingButton(self.party_id))
        button_row_2.add_item(PartyMentionButton(self.party_id))
        button_row_2.add_item(PartyDisbandButton(self.party_id))

        button_row_3 = ActionRow()
        button_row_3.add_item(PartyResendButton(self.party_id))

        self.add_item(button_row)
        self.add_item(button_row_2)
        self.add_item(button_row_3)
        

# ===================================================================================
#   버튼 정의 
# ===================================================================================
class BasePartyButton(DynamicItem[Button], template=r"party:base:(?P<party_id>\d+)" ):

    # __init_subclass__: 자식클래스가 정의 될 때 호출
    # cls: 자식 클래스 객체 
    def __init_subclass__(cls, *,action,label,style):
        cls.action = action
        cls.label = label
        cls.style = style
        return super().__init_subclass__(template=rf"party:{action}:(?P<party_id>\d+)")

    def __init__(self, party_id : int):
        # 이때 super는 DynamicItem. 즉 Button을 생성해서 넘겨줘야함
        super().__init__(Button(label= self.label, style= self.style,
                                custom_id=f"party:{self.action}:{party_id}") )
        
        self.party_id = party_id

    @classmethod
    async def from_custom_id(cls, interaction, item, match):
        return cls(int(match["party_id"]))

    async def refresh_view(self, interaction:discord.Interaction):
        party_service :PartyService = interaction.client.container.party_service

        party_info: PartyDetail = await party_service.get_party_detail(self.party_id)

        new_view:PartyView =  PartyView(data= party_info)
        
        if not await refresh_view_interaction(interaction, new_view):
            # 메시지가 삭제 된 경우 or 봇의 권한이 없어진 경우 등
            # 봇이 해당 파티에 더이상 영향을 끼치지 못하면 닫음 처리
            await party_service.close_party(self.party_id)
            await toast("메시지가 삭제되었거나, 봇의 권한이 없습니다.", interaction)

    # 에러처리를 위해 감쌈.
    async def callback(self, interaction: discord.Interaction):
        try:
            await self.on_click(interaction)
        except Exception as e:
            await handle_interaction_error(interaction, e)

    async def on_click(self, interaction: discord.Interaction):
        raise NotImplementedError
    
class PartyJoinButton(BasePartyButton, action="join", label="파티 참가",style= discord.ButtonStyle.success ):

    async def on_click(self, interaction:discord.Interaction):
        party_service :PartyService = interaction.client.container.party_service
        await party_service.add_member(self.party_id, interaction.user.id)

        await self.refresh_view(interaction)

class PartyExitButton(BasePartyButton, action="exit", label="파티 탈퇴",style=  discord.ButtonStyle.danger ):

    async def on_click(self, interaction:discord.Interaction):
        party_service :PartyService = interaction.client.container.party_service
        await party_service.delete_member(party_id=self.party_id, user_id= interaction.user.id)
        
        await self.refresh_view(interaction)
class PartyDisbandButton(BasePartyButton, action="disband", label="파티 해체",style= discord.ButtonStyle.danger ):

    async def on_click(self, interaction:discord.Interaction):
        party_service :PartyService = interaction.client.container.party_service
        await party_service.disband_party(party_id=self.party_id, user_id= interaction.user.id)

        # 화면 새로고침
        new_view = BaseLayoutView()
        new_view.add_item(TextDisplay("해체 된 파티입니다"))
        await refresh_view_interaction(interaction, new_view)
       
class PartyInviteButton(BasePartyButton, action="invite", label="파티 초대",style= discord.ButtonStyle.primary):

    async def on_click(self, interaction:discord.Interaction):
        party_service :PartyService = interaction.client.container.party_service
        max_values = await party_service.get_remaining_slots(self.party_id)

        if max_values <= 0:
            raise BotError("파티가 가득 찼습니다")

        # 유저 선택 view 메시지 보내줌
        await interaction.response.send_message(
            view= UserSelectView(party_service, self.party_id, max_values),
            ephemeral= True)

class PartyMentionButton(BasePartyButton, action="mention", label="멤버 호출",style= discord.ButtonStyle.primary):

    async def on_click(self, interaction:discord.Interaction):
        party_service :PartyService = interaction.client.container.party_service
        
        members = await party_service.get_members(party_id= self.party_id)

        text = " ".join(f"<@{member}>" for member in members )

        await interaction.response.send_message(f"집합!! {text}")
        

class PartySettingButton(BasePartyButton, action="setting", label="파티 설정",style= discord.ButtonStyle.gray):

    async def on_click(self, interaction:discord.Interaction):
        party_service :PartyService = interaction.client.container.party_service
        party_info = await party_service.get_party_detail(self.party_id)

        if party_info.leader_id != interaction.user.id:
            raise BotError("파티장만 설정할 수 있습니다.")
        
        await interaction.response.send_modal(PartySettingModal(party_service, party_info))

class PartyResendButton(BasePartyButton, action = "resend", label="재전송", style= discord.ButtonStyle.gray):
    async def on_click(self, interaction):
        party_service :PartyService = interaction.client.container.party_service
        party_detail = await party_service.get_party_detail(self.party_id)
        
        new_party_view = PartyView(party_detail)
        new_message_id = await resend_view( client= interaction.client,
                                    guild_id= party_detail.guild_id,
                                    channel_id= party_detail.channel_id,
                                    old_message_id= party_detail.message_id,
                                    view= new_party_view)
        
        await party_service.set_message_id(party_detail.id, new_message_id)

        await toast(messege= "해당 파티를 맨 아래로 내렸어요!", interaction=interaction)

# ===================================================================================
#  파티 설정
# ===================================================================================
class PartySettingModal(BaseModal):
    def __init__(self, party_service : PartyService, data : PartyDetail) -> None:
        super().__init__(title="파티 설정")

        self.party_service = party_service
        self.party_id = data.id

        start = datetime.fromtimestamp(data.start_at, settings.time_zone )

        self.game = TextInput(default= data.game, max_length=50)
        self.max_person = TextInput(default= str(data.max_person), max_length=3)
        self.date = TextInput(default= start.strftime("%Y-%m-%d"), placeholder= "YYYY-mm-dd" , max_length= 11)
        self.time = TextInput(default= start.strftime("%H:%M"), placeholder= "HH:MM" ,max_length=5)
        self.detail = TextInput(style=discord.TextStyle.paragraph, default=data.detail, required=False)

        self.add_item(Label(text="게임", component= self.game))
        self.add_item(Label(text="모집 인원", component= self.max_person))
        self.add_item(Label(text="날짜", component= self.date))
        self.add_item(Label(text="시간", component= self.time))
        self.add_item(Label(text="상세", component= self.detail))

    async def on_submit(self, interaction: discord.Interaction):
        try:
            form = PartyEditForm(
                game=self.game.value, max_person=self.max_person.value,
                date=self.date.value, time=self.time.value, detail=self.detail.value,
            )
        except ValidationError as e:
            fields = dict.fromkeys(err["loc"][0] for err in e.errors())   # 중복 제거, 순서 유지
            raise BotError("\n".join(PARTY_EDIT_FORM_ERROR[f] for f in fields)) from None

        req = PartyEditReq(
            game= form.game,
            max_person= form.max_person,

            start_at= int(datetime.combine(form.date ,form.time, settings.time_zone).timestamp()),
            detail= form.detail
        )
        
        await self.party_service.edit_party(party_id= self.party_id, req=req)
        new_party_info = await self.party_service.get_party_detail(party_id=self.party_id)

        await refresh_view_interaction(interaction=interaction, view=PartyView(data=new_party_info))

# ===================================================================================
#  초대 용 유저 목록
# ===================================================================================
        
class UserSelectView(BaseLayoutView):
    def __init__(self, party_service: PartyService ,party_id :int ,max_values :int, timeout: float | None = 180) -> None:
        super().__init__(timeout=timeout)
        
        self.selected_member : list = []
        self.party_service = party_service
        self.party_id = party_id
        
        # 유저 목록 선택
        user_row = ActionRow()
        user_select = UserSelect(placeholder="초대 할 유저를 선택해 주세요", max_values= max_values)
        # 선택 시 
        async def user_select_callback(interaction :discord.Interaction):
            
            self.selected_member = user_select.values
            await interaction.response.defer()
        user_select.callback = user_select_callback
        
        # 선택 완료 버튼
        btn_row = ActionRow()
        seleted_btn = Button(label="선택 완료", style= discord.ButtonStyle.success )
        async def seleted_btn_callback(interaction :discord.Interaction):

            await self.add_member(interaction,self.selected_member)
                
            await toast("파티 초대 완료", interaction=interaction)
        seleted_btn.callback = seleted_btn_callback
        
        
        # 추가
        user_row.add_item(user_select)
        btn_row.add_item(seleted_btn)
        
        self.add_item(user_row)
        self.add_item(btn_row)

    async def add_member(self, interaction :discord.Interaction, members : list[discord.Member] ):

        member_ids = [member.id for member in members]
        
        await self.party_service.add_members(self.party_id, member_ids)

        party_info = await self.party_service.get_party_detail(self.party_id)

        new_view = PartyView(party_info)

        if not await refresh_view_with_id(interaction.client, party_info.guild_id, party_info.channel_id,
                                   party_info.message_id, new_view ):
            # 메시지가 삭제 된 경우 or 봇의 권한이 없어진 경우 등
            # 봇이 해당 파티에 더이상 영향을 끼치지 못하면 닫음 처리
            await self.party_service.close_party(self.party_id)
            raise BotError("메시지가 삭제되었거나, 봇의 권한이 없습니다.")

        

        