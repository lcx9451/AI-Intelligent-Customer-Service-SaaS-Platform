"""Anthropic 客户端。

封装 Anthropic API 调用：
- 聊天完成（Claude）
- 视觉模型
"""

from typing import Optional

from app.core.logging import get_logger
logger = get_logger()


class AnthropicClient:
    """Wrapper around Anthropic SDK for message completions."""

    def __init__(self, api_key: str, model: str = "claude-3-5-haiku-latest", timeout: int = 30):
        self.api_key = api_key
        self.model = model
        self.timeout = timeout

    async def message_completion(
        self,
        messages: list[dict],
        max_tokens: int = 1000,
        temperature: float = 0.3,
    ) -> Optional[str]:
        """Call Anthropic message API."""
        try:
            import anthropic
            client = anthropic.AsyncAnthropic(api_key=self.api_key)
            response = await client.messages.create(
                model=self.model,
                max_tokens=max_tokens,
                temperature=temperature,
                messages=messages,
            )
            return response.content[0].text if response.content else None
        except ImportError:
            logger.warning("Anthropic SDK not installed")
            return None
        except Exception as exc:
            logger.error("Anthropic API call failed: %s", exc)
            return None
