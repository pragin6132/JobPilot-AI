import google.generativeai as genai
from tenacity import retry, stop_after_attempt, wait_exponential

from config.settings import get_settings
from core.exceptions import AIProviderException
from core.logging import get_logger
from services.ai_providers.base import AIProvider, AIResponse

settings = get_settings()


class GeminiProvider(AIProvider):
    name = "gemini"

    def __init__(self, model: str = "gemini-2.5-flash"):
        self.model_name = model
        self.logger = get_logger(__name__)

        if settings.GEMINI_API_KEY:
            genai.configure(api_key=settings.GEMINI_API_KEY)

    async def is_configured(self) -> bool:
        return bool(settings.GEMINI_API_KEY)

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=1, max=8),
    )
    async def generate(
        self,
        prompt: str,
        *,
        system_prompt: str | None = None,
        temperature: float = 0.7,
        max_tokens: int = 4096,
        json_mode: bool = False,
    ) -> AIResponse:

        if not await self.is_configured():
            raise AIProviderException("Gemini API key is not configured.")

        try:
            model = genai.GenerativeModel(
                model_name=self.model_name,
                system_instruction=system_prompt,
            )

            generation_config = genai.GenerationConfig(
                temperature=temperature,
                max_output_tokens=max_tokens,
                response_mime_type=(
                    "application/json"
                    if json_mode
                    else "text/plain"
                ),
            )

            result = await model.generate_content_async(
                prompt,
                generation_config=generation_config,
            )

            text = result.text.strip()

            self.logger.debug(f"Gemini response: {text[:200]}...")

            return AIResponse(
                text=text,
                provider=self.name,
                model=self.model_name,
            )

        except Exception as exc:
            raise AIProviderException(
                f"Gemini generation failed: {exc}"
            ) from exc