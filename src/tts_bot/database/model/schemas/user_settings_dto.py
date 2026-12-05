from typing import Optional

from pydantic import BaseModel

from tts_bot.database.model import VoiceGender, VoiceLanguage, VoiceType


class UserSettingsDTO(BaseModel):
    language :Optional[VoiceLanguage] = VoiceLanguage.KO
    gender :Optional[VoiceGender] = VoiceGender.NEUTRAL
    voice :Optional[str] =None
    type :Optional[VoiceType] = VoiceType.DEFAULT
    speed : Optional[float] = 1.0

class UserSettingsReq(BaseModel):
    language :Optional[VoiceLanguage] = VoiceLanguage.KO
    gender :Optional[VoiceGender] = VoiceGender.NEUTRAL
    voice :Optional[str] =None
    type :Optional[VoiceType] = VoiceType.DEFAULT
