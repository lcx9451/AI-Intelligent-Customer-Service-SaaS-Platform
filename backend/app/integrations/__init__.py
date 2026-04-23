"""AI model client protocols for interface abstraction."""

from typing import Protocol, Optional


class AIChatClient(Protocol):
    """Protocol for AI chat completion clients.
    
    Any AI model client (Qwen, OpenAI, Anthropic) should implement this interface
    to ensure interchangeability and testability.
    """

    async def chat_completion(
        self,
        messages: list[dict],
        temperature: float = ...,
        max_tokens: int = ...,
    ) -> Optional[str]:
        """Call chat completion API."""
        ...
