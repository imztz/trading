"""智能体基类."""

import json
import logging
import re
from typing import Optional, TypeVar

import httpx
from app.config import settings
from app.core.ai.prompts import SYSTEM_PROMPT
from pydantic import BaseModel

logger = logging.getLogger(__name__)

T = TypeVar("T", bound=BaseModel)


class BaseAgent:
    """智能体基类."""

    def __init__(self) -> None:
        self.model_url = settings.INTERNAL_MODEL_URL
        self.model_key = settings.INTERNAL_MODEL_KEY
        self.model_name = settings.INTERNAL_MODEL_NAME
        self.temperature = settings.AI_TEMPERATURE

    async def _call_llm(self, prompt: str) -> Optional[str]:
        """调用LLM."""
        if not self.model_url:
            logger.warning("未配置内部模型URL")
            return None

        headers = {
            "Content-Type": "application/json",
        }
        if self.model_key:
            headers["Authorization"] = f"Bearer {self.model_key}"

        payload = {
            "model": self.model_name,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": prompt},
            ],
            "temperature": self.temperature,
            "max_tokens": 800,
        }

        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(
                f"{self.model_url}/v1/chat/completions",
                headers=headers,
                json=payload,
            )
            response.raise_for_status()
            result = response.json()
            return result["choices"][0]["message"]["content"]

    def _extract_json(self, response: str) -> str:
        """从响应中提取JSON."""
        response = response.strip()
        if response.startswith("{") and response.endswith("}"):
            return response

        code_block = re.search(r"```(?:json)?\s*(.*?)\s*```", response, re.DOTALL)
        if code_block:
            return code_block.group(1)

        json_match = re.search(r"(\{.*\})", response, re.DOTALL)
        if json_match:
            return json_match.group(1)

        return ""

    async def _generate_structured(
        self,
        prompt: str,
        schema_cls: type[T],
    ) -> Optional[T]:
        """生成结构化输出."""
        try:
            response = await self._call_llm(prompt)
            if not response:
                return None

            json_str = self._extract_json(response)
            if json_str:
                data = json.loads(json_str)
                return schema_cls.model_validate(data)

            return None
        except Exception as e:
            logger.error(f"结构化输出生成失败: {e}")
            return None
