import discord

from tts_bot.common.log import get_logger

from .bot_error import BotError

logger = get_logger(__name__)

async def handle_interaction_error(interaction : discord.Interaction, error: Exception):

    # 1.슬래시커멘드(cog)에서 발생 한 에러는 CommandInvokeError로 넘어오기에 풀어주는 작업 필요
    if isinstance(error, discord.app_commands.CommandInvokeError):
        error = error.original

    # 2. 정의 한 에러일 경우
    if isinstance(error , BotError):
        # 2.1 내가 에러원인을 명시했을경우
        if error.__cause__ is not None:
            logger.error(f"{interaction.user.id}: {error}", exc_info=error)

        # 2.2 그 외 일반적인 경우
        else:
            logger.info(f"{interaction.user.id}: {error}")
            
        message = str(error)

    # 3. 정의 되지 않은 에러의 경우
    #   > 외부에 노출 될 message를 수정
    else:
        logger.error(f"{interaction.user.id}", exc_info=error)
        message = "처리 중 에러가 발생했습니다. 봇 관리자에게 문의해주세요"

    # 4. 에러 문구 전송
    if interaction.response.is_done():
        await interaction.followup.send(message, ephemeral=True)
    else:
        await interaction.response.send_message(message, ephemeral=True)
