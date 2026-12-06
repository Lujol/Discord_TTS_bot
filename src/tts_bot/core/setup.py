from dataclasses import dataclass

from tts_bot.common import AudioManager
from tts_bot.common.config import Config
from tts_bot.database.repository import *
from tts_bot.tts_gen.service.tts_gen_engine import TTSManager
from tts_bot.tts_gen.service.tts_gen_service import TTSGenService
from tts_bot.tts_train.service import RecordService, TTSTrainService
from tts_bot.tts_train.service.tts_train import ElevenlabsIVCManager
from tts_bot.general.service import PartyService

@dataclass(frozen=True)
class Container:
    setting_repository : SettingRepository
    channel_repository : ChannelRepository
    voice_repository : VoiceRepository
    recording_repository : RecordingRepository
    info_repository : InfoRepository

    tts_manager : TTSManager
    elevenlabs_ivc_manager : ElevenlabsIVCManager
    audio_manager : AudioManager

    tts_gen_service : TTSGenService
    record_service : RecordService
    tts_trint_service: TTSTrainService
    party_service: PartyService
    
async def build_container(settings : Config) -> Container:
    
        
    setting_repository : SettingRepository = JsonSettingRepository(
        settings_path= settings.SETTINGS_PATH)

    channel_repository : ChannelRepository = JsonChannelRepository(
        target_channel_path= settings.TARGET_CHANNEL_PATH
    )

    voice_repository : VoiceRepository = JsonVoiceRepository(
        google_voices_path= settings.GOOGLE_VOICE_PATH,
        custom_voices_path= settings.CUSTOM_VOICE_PATH
    )

    recording_repository : RecordingRepository = JsonRecordingRepository(
        data_path= settings.RECORD_DIR_STR
    )

    info_repository : InfoRepository = JsonInfoRepository(
        info_path= settings.INFO_PATH
    )

    tts_manager = TTSManager(
        google_key_path= settings.GOOGLE_KEY_PATH, 
        elevenlabs_key= settings.ELEVENLABS_API_KEY)

    elevenlabs_ivc_manager = ElevenlabsIVCManager()

    audio_manager = AudioManager()
    
    tts_gen_service = TTSGenService(audio_manager=audio_manager, 
                                    tts_manager=tts_manager,
                                    setting_repository=setting_repository, 
                                    channel_repository=channel_repository, 
                                    voice_repository=voice_repository
    )
    record_service = RecordService(recording_repository= recording_repository,
                                   audio_manager= audio_manager)

    tts_trint_service = TTSTrainService(ivc_manager = elevenlabs_ivc_manager,
                                        recording_repository= recording_repository,
                                        voice_repository= voice_repository)

    party_service = PartyService()

    return Container(setting_repository, channel_repository, voice_repository, recording_repository,
                     info_repository, tts_manager, elevenlabs_ivc_manager, audio_manager, tts_gen_service, record_service,tts_trint_service, party_service)