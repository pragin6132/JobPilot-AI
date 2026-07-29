from openai import AsyncOpenAI
from tenacity import retry, stop_after_attempt, wait_exponential

from config.settings import get_settings
from core.exceptions import AIProviderException
from services.ai_providers.base import AIProvider, AIResponse

settings = get_settings()


class OpenAIProvider(AIProvider):
    name = "openai"

    def __init__(self, model: str = "gpt-4o"):
        self.model_name = model
        self._client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY) if settings.OPENAI_API_KEY else None

    async def is_configured(self) -> bool:
        return self._client is not None

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=8))
    async def generate(
        self,
        prompt: str,
        *,
        system_prompt: str | None = None,
        temperature: float = 0.7,
        max_tokens: int = 1024,
        json_mode: bool = False,
    ) -> AIResponse:
        if not await self.is_configured():
            raise AIProviderException("OpenAI API key is not configured.")

        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        try:
            response = await self._client.chat.completions.create(
                model=self.model_name,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
                response_format={"type": "json_object"} if json_mode else {"type": "text"},
            )
            return AIResponse(
                text=response.choices[0].message.content or "",
                provider=self.name,
                model=self.model_name,
            )
        except Exception as exc:  # noqa: BLE001
            raise AIProviderException(f"OpenAI generation failed: {exc}") from exc
