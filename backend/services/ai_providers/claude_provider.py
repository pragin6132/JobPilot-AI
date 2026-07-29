from anthropic import AsyncAnthropic
from tenacity import retry, stop_after_attempt, wait_exponential

from config.settings import get_settings
from core.exceptions import AIProviderException
from services.ai_providers.base import AIProvider, AIResponse

settings = get_settings()


class ClaudeProvider(AIProvider):
    name = "claude"

    def __init__(self, model: str = "claude-sonnet-4-6"):
        self.model_name = model
        self._client = AsyncAnthropic(api_key=settings.ANTHROPIC_API_KEY) if settings.ANTHROPIC_API_KEY else None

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
            raise AIProviderException("Anthropic API key is not configured.")

        try:
            response = await self._client.messages.create(
                model=self.model_name,
                max_tokens=max_tokens,
                temperature=temperature,
                system=system_prompt or "",
                messages=[{"role": "user", "content": prompt}],
            )
            text = "".join(block.text for block in response.content if block.type == "text")
            return AIResponse(text=text, provider=self.name, model=self.model_name)
        except Exception as exc:  # noqa: BLE001
            raise AIProviderException(f"Claude generation failed: {exc}") from exc
