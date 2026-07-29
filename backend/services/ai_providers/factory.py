"""
Provider factory. This is the ONLY place in the codebase that knows how to
construct a concrete AIProvider. Everything else (services, endpoints) calls
`get_ai_provider()` and depends only on the `AIProvider` interface — adding a
6th provider means adding one branch here, nothing else changes.
"""
from functools import lru_cache

from config.settings import get_settings
from core.exceptions import AIProviderException
from services.ai_providers.base import AIProvider
from services.ai_providers.claude_provider import ClaudeProvider
from services.ai_providers.gemini_provider import GeminiProvider
from services.ai_providers.openai_compatible_provider import DeepSeekProvider, GroqProvider
from services.ai_providers.openai_provider import OpenAIProvider

settings = get_settings()

_PROVIDER_REGISTRY: dict[str, type[AIProvider]] = {
    "gemini": GeminiProvider,
    "openai": OpenAIProvider,
    "claude": ClaudeProvider,
    "deepseek": DeepSeekProvider,
    "groq": GroqProvider,
}


@lru_cache
def _build_provider(provider_name: str) -> AIProvider:
    provider_cls = _PROVIDER_REGISTRY.get(provider_name)
    if provider_cls is None:
        raise AIProviderException(f"Unknown AI provider: {provider_name}")
    return provider_cls()


def get_ai_provider(provider_name: str | None = None) -> AIProvider:
    """Resolve an AI provider by name, falling back to DEFAULT_AI_PROVIDER."""
    return _build_provider(provider_name or settings.DEFAULT_AI_PROVIDER)
