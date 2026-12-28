import json

from openai import AsyncOpenAI

from tts_bot.common import settings

SYSTEM_PROMPT = settings.SYSTEM_PROMPT_PATH.read_text(encoding="utf-8")
TOOLS =[json.loads(settings.TOOL_PATH.read_text(encoding="utf-8"))]

class LLMClient:
    def __init__(self, api_key : str):

        self.client = AsyncOpenAI(api_key= api_key, timeout= 60)

    async def create(self,  input_items: list):
        return await self.client.responses.create(
            model="gpt-6-luna",
            service_tier="default",
            instructions=SYSTEM_PROMPT,
            input=input_items,
            tools=[{"type": "web_search"}, *TOOLS],
            text={"format": {"type": "text"}, "verbosity": "low"},
            reasoning={"effort": "medium", "mode": "standard"},
            max_output_tokens=4000,
            store=False,
            include=["reasoning.encrypted_content"],
        )

