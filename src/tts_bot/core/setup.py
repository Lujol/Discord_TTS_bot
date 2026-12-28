from dataclasses import dataclass

from aiosqlite import Connection

from tts_bot.assistant.service.assistant_service import AssistantService
from tts_bot.assistant.client import LLMClient
from tts_bot.common import AudioManager
from tts_bot.common.config import Config
from tts_bot.database.repository import *
from tts_bot.database.repository.sqlite import *
from tts_bot.general.service import PartyService
from tts_bot.tts_gen.service.tts_gen_engine import TTSManager
from tts_bot.tts_gen.service.tts_gen_service import TTSGenService
from tts_bot.tts_train.service import RecordService, TTSTrainService
from tts_bot.tts_train.service.tts_train import ElevenlabsIVCManager

from .sqlite_init import init_db


@dataclass(frozen=True)
class Container:
    db : Connection

    setting_repository : SettingRepository
    channel_repository : ChannelRepository
    voice_repository : VoiceRepository
    recording_repository : RecordingRepository
    info_repository : InfoRepository
    party_repository : PartyRepository

    tts_manager : TTSManager
    elevenlabs_ivc_manager : ElevenlabsIVCManager
    audio_manager : AudioManager

    llm_client:LLMClient

    tts_gen_service : TTSGenService
    record_service : RecordService
    tts_trint_service: TTSTrainService
    party_service: PartyService
    assistant_service : AssistantService
    
async def build_container(settings : Config) -> Container:

    db: Connection = await init_db(settings.DB_PATH, settings.SCHEMA_PATH)
        
    setting_repository : SettingRepository = SqliteSettingRepository(db)

    channel_repository : ChannelRepository = SqliteChannelRepository(db)

    voice_repository : VoiceRepository = SqliteVoiceRepository(db)

    recording_repository : RecordingRepository = SqliteRecordingRepository(db)

    party_repository : PartyRepository = SqlitePartyRepository(db)

    info_repository : InfoRepository = JsonInfoRepository(
        info_path= settings.INFO_PATH_STR
    )

    tts_manager = TTSManager(
        google_key_path= settings.GOOGLE_KEY_PATH_STR, 
        elevenlabs_key= settings.ELEVENLABS_API_KEY)

    elevenlabs_ivc_manager = ElevenlabsIVCManager()

    audio_manager = AudioManager()

    llm_client = LLMClient(api_key= settings.OPENAI_API_KEY)
    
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

    party_service = PartyService(party_repository= party_repository)

    assistant_service = AssistantService(llm_client = llm_client)

    return Container(db, setting_repository, channel_repository, voice_repository, recording_repository,
                    info_repository, party_repository, tts_manager,
                    elevenlabs_ivc_manager, audio_manager,llm_client ,
                    tts_gen_service, record_service,tts_trint_service, party_service, assistant_service)