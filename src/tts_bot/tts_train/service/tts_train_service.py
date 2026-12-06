from tts_bot.common import BotError, DataSaveError, settings
from tts_bot.database.model import PageRequest, PageResponse, SaveCustomVoiceDTO
from tts_bot.database.repository import RecordingRepository, VoiceRepository

from .tts_train import ElevenlabsIVCManager


class TTSTrainService:

    def __init__(self, ivc_manager: ElevenlabsIVCManager, 
                 recording_repository: RecordingRepository,
                 voice_repository: VoiceRepository):
        self.ivc_manager = ivc_manager
        self.recording_repository = recording_repository
        self.voice_repository = voice_repository

    async def validate_voice_name(self, server_id: int, label: str):
        voice = await self.voice_repository.find_custom_voice_info(server_id=server_id,label=label)
        if voice:
            raise BotError(f"이미 존재하는 이름입니다 : {label}")

    async def get_recording_data(self, user_id: int, page_req :PageRequest)-> PageResponse:

        res = await self.recording_repository.get_user_recording_list(user_id, page_req)

        return res

    async def tts_fast_train_start(self,selected_recording:list, guild_id: int,tts_name:str, user_name: str):

        # 재생 할 녹음 파일 리스트
        data_paths :list= []
        for selected in selected_recording:
            data_paths.append(str(settings.RECORD_DIR/selected))
        
        voice_id : str| None = None
        
        try:
            # 학습 요청
            voice_id = await self.ivc_manager.create_ivc(
                file_paths=data_paths, 
                voice_name=tts_name, 
                description=f"Discord IVC created by {user_name}"
            )
        except Exception as e:
            raise BotError("학습 중 오류 발생! 봇 관리자에게 문의해주세요") from e
            
        # db에 저장
        try:
            await self.voice_repository.save_custom_voice(
                server_id= guild_id,
                data= SaveCustomVoiceDTO(
                    label=tts_name,
                    voice_id= voice_id
                    # 나머지는 기본값으로
                )
            )
            
        except Exception as e:
            raise DataSaveError() from e
