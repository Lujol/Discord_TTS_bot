import json
from datetime import timedelta

from discord import Message, utils

from tts_bot.common import get_logger, settings

from ..client import LLMClient

UNIT_TO_HOURS = {"hour": 1, "day": 24}
MAX_HOURS = 24 * 30     # 최대 한달
MAX_MESSAGES = 3000     # 최대 3000개의 메세지


logger =get_logger(__name__)
class AssistantService:
    def __init__(self, llm_client :LLMClient):
        self.llm_client = llm_client

    async def handle(self, message: Message) -> str:
        input_items = [{"role": "user", "content": message.content}]
        logger.info(f"content:  {message.content}")
        resp = await self.llm_client.create(input_items)

        # !! function_call 호출 될 시 !!
        calls = [item for item in resp.output if item.type == "function_call"]
        if calls:
            input_items += resp.output
            for call in calls:
                args = json.loads(call.arguments)
                history = await self.fetch_history(message, args["amount"], args["unit"])
                input_items.append({
                    "type": "function_call_output",
                    "call_id": call.call_id,
                    "output": f"<chat>\n{history}\n</chat>",
                })
            resp = await self.llm_client.create(input_items)

        # 응답 반환
        return resp.output_text

    async def fetch_history(self, message: Message, amount:int, unit:str):
        hours = max(1, min(amount * UNIT_TO_HOURS.get(unit, 24), MAX_HOURS))
        after = utils.utcnow() - timedelta(hours=hours)

        lines: list[str] = []
        async for m in message.channel.history(
            after=after,                # 이 시각 이후 메시지만
            before=message,             # 요청 메시지 자체는 제외
            limit=MAX_MESSAGES,         # 최대 개수
            oldest_first=False,         # 최신 것부터
        ):
            if m.author.bot:
                continue
            content = m.clean_content or ("[첨부파일]" if m.attachments else "")
            if not content:
                continue
            time = m.created_at.astimezone(settings.time_zone).strftime("%m/%d %H:%M")
            lines.append(f"[{time}] {m.author.display_name}: {content}")
            logger.info(f"테스트 닉네임 출력 : {m.author.display_name}")

        if not lines:
            return "(해당 기간에 대화가 없습니다)"

        lines.reverse()                 # 최신순으로 모았으니 시간순으로 뒤집기
        return "\n".join(lines)