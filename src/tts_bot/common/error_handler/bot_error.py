
__all__ = ["BotError", "NotInServerError", "NotInVoiceChannelError", "DataSaveError"]

class BotError(Exception):
    """정의 된 에러"""
    message = "요청 처리 중 에러가 발생했습니다."

    def __init__(self, message : str | None = None):
        super().__init__(message or self.message)

class NotInVoiceChannelError(BotError):
    message = "음성 채널에 입장 후 다시 실행 해주세요."

class NotInServerError(BotError):
    message = "서버에서만 사용 가능합니다."

class DataSaveError(BotError):
    message = "저장 중 에러 발생"