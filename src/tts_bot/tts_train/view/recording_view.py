import discord
from discord import Member

from tts_bot.common.ui import NextPageButton, PageInfo, PaginationView, PrevPageButton
from tts_bot.database.model.enums import Playing_State
from tts_bot.database.model.schemas import PageResponse, UserRecordingDTO

from ..service import RecordService


class RecordingView(PaginationView):
    def __init__(self, record_service: RecordService, member : Member, init_data:PageResponse ):
        super().__init__(timeout=None, )
        self.record_service = record_service
        self.member = member

        self.page_res = init_data
        self.setup_ui()

    # 상위 메서드 구현 
    async def build_page(self , interaction :discord.Interaction):
        """ 페이징을 위한 데이터 조회 및 초기화"""
        # 데이터 가져오기
        self.page_res = await self.record_service.get_recording_data(self.member.id, self.page_req)

        self.setup_ui()

    def setup_ui(self):
        """ ui 생성"""
        # select 생성
        self.add_item(RecordingSelect(self.page_res.items))
        
        # button 생성 
        self.add_item(PrevPageButton())
        self.add_item(PageInfo(self.page_res))
        self.add_item(NextPageButton())
        
    async def selected_recording(self,selected_recording :str , interaction :discord.Interaction):
        """ 녹음본 선택 시 해당 녹음본 실행 및 ui 초기화"""
        await self.record_service.play_recording(self.member, selected_recording)
        self.state = Playing_State.PLAYING
        self.clear_items()
        
        self.add_media_control_button()
        await interaction.response.edit_message(view=self)
        
    async def setup_playing_ui(self, interaction :discord.Interaction):
        """ 재생, 중지, 정지 등 실행 시 view ui 초기화"""
        self.clear_items()
        
        if self.state == Playing_State.PLAYING or self.state == Playing_State.PAUSE:
            self.add_media_control_button()
            await interaction.response.edit_message(view=self)
                
        elif self.state == Playing_State.STOP:
            await self.update_page(interaction)
            
        

    def add_media_control_button(self):
        """ 재생, 중지, 정지등 버튼 추가 """
        for state in Playing_State:
            if state == self.state:
                continue
            self.add_item(MediaControlButton(state= state))

class RecordingSelect(discord.ui.Select):
    def __init__(self, recording_list :list[UserRecordingDTO]):
        
        options = [recording.to_select_option() for recording in recording_list]
        
        if not options:
            options = [discord.SelectOption(label="녹음 된 목록이 존재하지 않습니다", value= "None")]
            disabled = True
        else:
            disabled = False
        

        
        super().__init__(
            placeholder= "녹음본을 골라주세요. ",
            options= options,
            min_values= 1,
            max_values= 1,
            disabled= disabled)
        
        
    async def callback(self, interaction: discord.Interaction):

        selected_recording = self.values[0]

        # 타입체크
        assert isinstance(self.view, RecordingView)
        view :RecordingView = self.view

        await view.selected_recording(selected_recording, interaction)

class MediaControlButton(discord.ui.Button ):
    def __init__(self, state :Playing_State):
        
        self.state = state
        
        if state == Playing_State.STOP:
            super().__init__(style=discord.ButtonStyle.red, label = "⏹️")
        elif state == Playing_State.PAUSE:
            super().__init__(style=discord.ButtonStyle.gray, label = "⏸️")
        else:
            super().__init__(style=discord.ButtonStyle.green, label = "▶️")

    async def callback(self, interaction: discord.Interaction) :
        
        self.disabled = True
        self.style = discord.ButtonStyle.secondary # 회색으로 변경
        self.label = "처리 중.."
        
        # view 명시
        assert isinstance(self.view, RecordingView)
        view :RecordingView = self.view
        
        # view 상태 변경
        view.state = self.state

        member = interaction.user
        
        if self.state == Playing_State.STOP:
            # 정지 처리
            await view.record_service.stop_callback(member)
            
        elif self.state == Playing_State.PAUSE:
            # 중지 처리
            await view.record_service.pause_callback(member)
            
        else:
            # resume 처리
            await view.record_service.resume_callback(member)
            
        await view.setup_playing_ui(interaction)


               