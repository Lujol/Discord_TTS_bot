from typing import Optional

from pydantic import BaseModel

from tts_bot.common import settings
from tts_bot.database.model import VoiceProvider


class SaveCustomVoiceDTO(BaseModel):
    label: str
    voice_id :str

    model: str = settings.DEFAULT_ELEVENLABS_MODEL
    provider: Optional[VoiceProvider] = VoiceProvider.ELEVENLABS