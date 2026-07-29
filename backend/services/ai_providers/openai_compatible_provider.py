"""
DeepSeek and Groq both expose OpenAI-compatible chat-completions APIs, so
rather than duplicating the OpenAI adapter twice we parametrize a single
base class by base_url/api_key/model and subclass it per vendor. This is
the DRY principle applied directly to the provider pattern.
"""
from openai import AsyncOpenAI
from tenacity import retry, stop_after_attempt, wait_exponential

from config.settings import get_settings
from core.exceptions import AIProviderException
from services.ai_providers.base import AIProvider, AIResponse

settings = get_settings()


class _OpenAICompatibleProvider(AIProvider):
    base_url: str = ""

    def __init__(self, api_key: str, model: str):
        self.model_name = model
        self._client = AsyncOpenAI(api_key=api_key, base_url=self.base_url) if api_key else None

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
            raise AIProviderException(f"{self.name} API key is not configured.")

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
            )
            return AIResponse(
                text=response.choices[0].message.content or "",
                provider=self.name,
                model=self.model_name,
            )
        except Exception as exc:  # noqa: BLE001
            raise AIProviderException(f"{self.name} generation failed: {exc}") from exc


class DeepSeekProvider(_OpenAICompatibleProvider):
    name = "deepseek"
    base_url = "https://api.deepseek.com/v1"

    def __init__(self, model: str = "deepseek-chat"):
        super().__init__(api_key=settings.DEEPSEEK_API_KEY, model=model)


class GroqProvider(_OpenAICompatibleProvider):
    name = "groq"
    base_url = "https://api.groq.com/openai/v1"

    def __init__(self, model: str = "llama-3.3-70b-versatile"):
        super().__init__(api_key=settings.GROQ_API_KEY, model=model)
