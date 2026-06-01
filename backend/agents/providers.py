import json
import re
from abc import ABC, abstractmethod
from typing import TypeVar

from pydantic import BaseModel

from core.config import settings

T = TypeVar("T", bound=BaseModel)


class AIProvider(ABC):
    @abstractmethod
    async def structured_json(self, prompt: str, schema: type[T]) -> T:
        raise NotImplementedError


class GeminiProvider(AIProvider):
    async def structured_json(self, prompt: str, schema: type[T]) -> T:
        if not settings.gemini_api_key:
            raise RuntimeError("GEMINI_API_KEY is not configured")
        import google.generativeai as genai

        genai.configure(api_key=settings.gemini_api_key)
        model = genai.GenerativeModel(settings.gemini_model)
        response = await model.generate_content_async(
            f"{prompt}\nReturn strict JSON only. Schema: {schema.model_json_schema()}"
        )
        text = response.text.strip()
        match = re.search(r"\{.*\}", text, flags=re.DOTALL)
        payload = match.group(0) if match else text
        return schema.model_validate(json.loads(payload))


class ProviderRegistry:
    def __init__(self) -> None:
        self.providers: dict[str, AIProvider] = {"gemini": GeminiProvider()}

    def get(self, name: str | None = None) -> AIProvider:
        key = name or settings.ai_default_provider
        if key not in self.providers:
            raise ValueError(f"AI provider '{key}' is not configured")
        return self.providers[key]


provider_registry = ProviderRegistry()
