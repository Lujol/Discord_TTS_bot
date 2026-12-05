import re

from discord import Member

from tts_bot.common import AudioManager
from tts_bot.database.model.enums import VoiceType
from tts_bot.database.model.schemas import (
    PageRequest,
    PageResponse,
    UserSettingsDTO,
    UserSettingsReq,
    UserSpeedReq,
)
from tts_bot.database.repository import (
    ChannelRepository,
    SettingRepository,
)
from tts_bot.database.repository.db_interface import VoiceRepository

from .tts_gen_engine import TTSManager


class TTSGenService:
    def __init__(self, audio_manager: AudioManager,tts_manager: TTSManager, setting_repository: SettingRepository, channel_repository: ChannelRepository,  voice_repository: VoiceRepository): 
        self.audio_manager = audio_manager
        self.tts_manager = tts_manager

        self.setting_repository = setting_repository
        self.channel_repository = channel_repository
        self.voice_repository = voice_repository

        self.url_pattern = r'https?://\S+|www\.\S+'
        # 몇 글자마다 글자의 속도를 늘릴것인지?
        self.char_step = 10
        # 속도 늘어나는 정도?
        self.speed_increment = 0.1


    async def on_message(self, channel_id : int, member: Member, content: str):

        # 1. content 존재 여부 확인
        if not content:
            return
        
        # 2. 이모티콘/명령어/url 제외
        if (content[0] in ("<", ":", "/", "~") or 
            re.search(self.url_pattern, content)):
            return 
                
        # 3. tts 타겟 채널인지 확인
        target_channels : set[int] = await self.channel_repository.get_all_tts_channels()
        if (channel_id not in target_channels):
            return
        
        
        # 4. 재생 할 음성 생성
        audio_binary, default_speed = await self.get_audio(member.guild.id, member.id, content)
    
        
        # 5. 봇 상태 확인, 이동, 재생
        await self.audio_manager.ready_and_playing(member=member, audio=audio_binary, default_speed= default_speed)

    async def get_audio(self, server_id: int, user_id: int, content: str) -> tuple[bytes, float]:
        
        # 유저 설정 조회
        user_settings :UserSettingsDTO = await self.setting_repository.get_user_settings(server_id, user_id)
        
        # 오디오 생성 
        audio_binary = await self.tts_manager.generate_audio(user_settings , server_id, content)

        default_speed : float = user_settings.speed or 1

        # 글자 수에 따른 단계
        step :int = max(0, len(content) - self.char_step) // self.char_step
        # 글자 수에 따른 속도
        length_speed :float = default_speed + (step) * self.speed_increment 
        # 최종 (최대 2.0 제한)
        final_speed: float = min(2.0,length_speed )
    
        return audio_binary, final_speed

    async def add_tts_channel(self, channel_id: int) -> bool:  
        
        # 1. 타겟 채널 ids 가져오기
        target_text_channel_ids : set = await self.channel_repository.get_all_tts_channels()
    
        # 2. 기존에 이미 등록 된 채널인가?
        if channel_id not in target_text_channel_ids:
            # 3.1 등록 안되어있으면 등록 후 메시지
            await self.channel_repository.add_tts_channel(channel_id)
            return True

        else:
            # 3.2 이미 등록 되어있으면 
            return False

    async def delete_tts_channel(self, channel_id: int) -> bool:
        # 1. 타겟 채널 ids 가져오기
        target_text_channel_ids : set = await self.channel_repository.get_all_tts_channels()
    
        # 2. 목록에 존재하는가?
        if channel_id in target_text_channel_ids:
            # 3.1 존재 하면 삭제 후 메시지
            await self.channel_repository.delete_tts_channels(channel_id)
            return True
            
        else:
            # 3.2 등록되어 있지 않으면
            return False

    async def set_user_voice_speed(self, server_id: int, user_id: int, speed: float):
        await self.setting_repository.add_user_play_speed(server_id=server_id, user_id=user_id, data=UserSpeedReq(speed= speed))


    async def get_data(self, type: VoiceType, server_id: int, page: PageRequest) -> PageResponse:

        if type == VoiceType.CUSTOM:
            return await self.voice_repository.get_custom_voice_list(server_id= server_id,
                                                                    page_req= page)
            
        else:
            return await self.voice_repository.get_google_voice(page_req= page) 

    async def save_data(self, server_id: int , user_id: int, update_setting : UserSettingsReq  ) -> None:

        await self.setting_repository.add_user_settings(server_id, user_id, update_setting)
