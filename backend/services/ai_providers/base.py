"""
AI provider abstraction (Strategy pattern).

Every concrete provider (Gemini, OpenAI, Claude, DeepSeek, Groq) implements
this interface. Services depend on `AIProvider`, never on a concrete SDK —
swapping providers is a config change (`DEFAULT_AI_PROVIDER`), not a code
change. This is what lets JobPilot support multiple LLM backends without
duplicating cover-letter/match-score/parsing logic per vendor.
"""
from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class AIResponse:
    text: str
    provider: str
    model: str
    raw: dict | None = None


class AIProvider(ABC):
    """Contract every AI provider adapter must satisfy."""

    name: str

    @abstractmethod
    async def generate(
        self,
        prompt: str,
        *,
        system_prompt: str | None = None,
        temperature: float = 0.7,
        max_tokens: int = 1024,
        json_mode: bool = False,
    ) -> AIResponse:
        """Generate a completion for a single prompt."""
        raise NotImplementedError

    @abstractmethod
    async def is_configured(self) -> bool:
        """Whether this provider has the credentials it needs to run."""
        raise NotImplementedError
