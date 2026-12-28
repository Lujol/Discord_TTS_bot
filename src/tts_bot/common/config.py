import os
from pathlib import Path
from zoneinfo import ZoneInfo

from dotenv import find_dotenv, load_dotenv

load_dotenv(find_dotenv())

class Config:

    ENV = os.getenv('ENV', 'dev')
    
    TOKEN = os.getenv('DISCORD_TOKEN')

    TEST_TOKEN = os.getenv('TEST_TOKEN')
    
    TEST_SERVER_Id = os.getenv('TEST_SERVER')

    OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
    
    
    # tts_bot 패키지 폴더 (src/tts_bot)
    PACKAGE_DIR = Path(__file__).resolve().parents[1]
    
    # 프로젝트 루트 경로 (data/, logs/ 위치). env 에는 해당 파일 명만
    BASE_DIR = PACKAGE_DIR.parents[1]
    DATA_DIR = BASE_DIR / "data"
    
    
    # 구글은 키 파일의 경로를 사용
    google_key_name = os.getenv('GOOGLE_KEY', "google_key.json")
    GOOGLE_KEY_PATH_STR = str(BASE_DIR / google_key_name)
    
    # ELEVENLABS는 api키 바로 사용
    ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY", 'NONE')
    
    # 기본으로 사용 할 모델 
    DEFAULT_ELEVENLABS_MODEL = os.getenv("DEFAULT_ELEVENLABS_MODEL", 'eleven_flash_v2_5')
    
    #----------------- json---------------------
    settings = os.getenv('SETTINGS', 'settings.json')
    SETTINGS_PATH_STR = str(DATA_DIR / settings)
    
    google_voice_list = os.getenv('GOOGLE_VOICE_LIST', 'google_voice_list.json')
    GOOGLE_VOICE_PATH_STR =  str(DATA_DIR / google_voice_list)
    
    custom_voice_list = os.getenv("CUSTOM_VOICE_LIST", 'custom_voice_list.json')
    CUSTOM_VOICE_PATH_STR = str(DATA_DIR / custom_voice_list)
    
    target_channel_list = os.getenv("TTS_CHANNEL", 'tts_chanels.json')
    TARGET_CHANNEL_PATH_STR = str(DATA_DIR / target_channel_list)
    
    info = os.getenv("INFO", 'info.json')
    INFO_PATH_STR = str(DATA_DIR / info)

    

    #-----------------sqlite--------------------
    db_name = os.getenv("DB_NAME", "bot.db")
    DB_PATH = DATA_DIR / db_name
    DB_PATH_STR = str(DB_PATH)

    SCHEMA_PATH = PACKAGE_DIR/"database"/"schema.sql"

    # ------------- prompt / tool ------------- 
    SYSTEM_PROMPT_PATH = PACKAGE_DIR / "assistant" / "prompts" / "system_prompt.md"
    TOOL_PATH = PACKAGE_DIR / "assistant" / "prompts" / "tools.json"
    # --------------------------------------------
    RECORD_DIR = DATA_DIR / "record_data"
    # 사용 시 str로 사용하기 위함
    RECORD_DIR_STR = str(RECORD_DIR)
    
    # 로그 레벨
    LOG_LEVEL = os.getenv("LOG_LEVEL", 'INFO')
    # 로그 폴더 
    LOG_DIR = BASE_DIR / "logs"
    
    # 로그 파일
    LOG_FILE = LOG_DIR / "log_event.log"
    LOG_FILE.touch(exist_ok=True)

    time_zone = ZoneInfo("Asia/Seoul")

    
settings = Config()