"""OpenAI 客户端。

封装 OpenAI API 调用：
- 聊天完成（GPT-4/GPT-3.5）
- 视觉模型（GPT-4V）
- 语音转录（Whisper）
- 嵌入模型
"""

from typing import Optional

from app.core.logging import get_logger
logger = get_logger()


class OpenAIClient:
    """Wrapper around OpenAI SDK for chat completions."""

    def __init__(self, api_key: str, model: str = "gpt-4o-mini", timeout: int = 30):
        self.api_key = api_key
        self.model = model
        self.timeout = timeout

    async def chat_completion(
        self,
        messages: list[dict],
        temperature: float = 0.3,
        max_tokens: int = 1000,
    ) -> Optional[str]:
        """Call OpenAI chat completion API."""
        try:
            import openai
            client = openai.AsyncOpenAI(api_key=self.api_key)
            response = await client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
                timeout=self.timeout,
            )
            return response.choices[0].message.content
        except ImportError:
            logger.warning("OpenAI SDK not installed")
            return None
        except Exception as exc:
            logger.error("OpenAI API call failed: %s", exc)
            return None

    async def vision_completion(
        self,
        prompt: str,
        image_url: str,
    ) -> Optional[str]:
        """Call OpenAI vision API for image analysis."""
        try:
            import openai
            client = openai.AsyncOpenAI(api_key=self.api_key)
            response = await client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": prompt},
                            {"type": "image_url", "image_url": {"url": image_url}},
                        ],
                    }
                ],
                max_tokens=1000,
                timeout=self.timeout,
            )
            return response.choices[0].message.content
        except Exception as exc:
            logger.error("OpenAI vision API call failed: %s", exc)
            return None
