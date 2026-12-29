import json
from datetime import timedelta

from discord import HTTPException, Message, utils

from tts_bot.common import get_logger, settings

from ..client import LLMClient

UNIT_TO_HOURS = {"hour": 1, "day": 24}
MAX_HOURS = 24 * 30     # 최대 한달
MAX_MESSAGES = 3000     # 최대 3000개의 메세지
MAX_TURNS = 20  

logger =get_logger(__name__)
class AssistantService:
    def __init__(self, llm_client :LLMClient):
        self.llm_client = llm_client

    async def handle(self, message: Message) -> str:
        # input_items = [{"role": "user", "content": message.content}]
        input_items = await self.build_reply_chain(message)
        input_items.append(self.to_input_item(message))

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
            # if m.author.bot:
            #     continue
            content = message_text(m = m)
            if not content:
                continue
            time = m.created_at.astimezone(settings.time_zone).strftime("%m/%d %H:%M")
            lines.append(f"[{time}] {m.author.display_name}: {content}")
            logger.info(f"테스트 닉네임 출력 : {m.author.display_name}")

        if not lines:
            return "(해당 기간에 대화가 없습니다)"

        lines.reverse()                 # 최신순으로 모았으니 시간순으로 뒤집기
        return "\n".join(lines)
    
    def to_input_item(self, m: Message) -> dict:
        """디스코드 메시지 → LLM 입력. 봇 메시지는 assistant, 나머지는 닉네임을 붙인 user"""
        if m.author.id == m.guild.me.id:
            return {"role": "assistant", "content": message_text(m)}
        return {"role": "user", "content": f"[{m.author.display_name}] {message_text(m)}"}

    async def build_reply_chain(self, message: Message) -> list[dict]:
        """message가 답장한 메시지부터 거슬러 올라가며 이전 대화를 시간순으로 반환 (message 자신은 제외)"""
        chain: list[dict] = []
        ref = message.reference

        while ref is not None and ref.message_id is not None and len(chain) < MAX_TURNS:
            # 디스코드가 한 단계 위 메시지는 resolved로 같이 주므로, 없을 때만 API 조회
            prev = ref.resolved if isinstance(ref.resolved, Message) else None
            if prev is None:
                try:
                    prev = await message.channel.fetch_message(ref.message_id)
                except HTTPException:
                    break

            if message_text(prev):
                chain.append(self.to_input_item(prev))
            ref = prev.reference

        chain.reverse()                     # 최신 → 과거 순으로 모았으니 시간순으로 뒤집기
        return chain
    
def message_text(self, m: Message) -> str:
    """메시지 본문. 봇 답변처럼 내용이 임베드에만 있으면 임베드 description을 사용"""
    text = m.clean_content
    if not text and m.embeds:
        text = m.embeds[0].description or ""
    if not text and m.attachments:
        text = "[첨부파일]"
    return text