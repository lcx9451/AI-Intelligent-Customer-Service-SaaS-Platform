"""通义千问客户端。

封装 DashScope API 调用：
- 聊天完成
- 视觉模型
- 语音模型
- 嵌入模型
"""

import json
from typing import Optional

from app.core.config import get_settings

from app.core.logging import get_logger
logger = get_logger()


class QwenClient:
    """Wrapper around Qwen DashScope API (OpenAI-compatible)."""

    def __init__(self, api_key: str = "", model: str = "qwen-plus", timeout: int = 30):
        settings = get_settings()
        self.api_key = api_key or settings.qwen_api_key
        self.model = model
        self.base_url = settings.qwen_base_url
        self.timeout = timeout

    async def chat_completion(
        self,
        messages: list[dict],
        temperature: float = 0.3,
        max_tokens: int = 1000,
    ) -> Optional[str]:
        """Call Qwen chat completion API via DashScope."""
        try:
            import openai
            client = openai.AsyncOpenAI(api_key=self.api_key, base_url=self.base_url)
            response = await client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
                timeout=self.timeout,
            )
            return response.choices[0].message.content or ""
        except ImportError:
            logger.warning("OpenAI SDK not installed, using mock response")
            return self._mock_response(messages[-1].get("content", ""))
        except Exception as exc:
            logger.error("Qwen API call failed: %s", exc)
            return self._mock_response(messages[-1].get("content", ""))

    async def vision_completion(
        self,
        prompt: str,
        image_url: str,
    ) -> Optional[str]:
        """Call Qwen vision API for image analysis."""
        try:
            import openai
            client = openai.AsyncOpenAI(api_key=self.api_key, base_url=self.base_url)
            response = await client.chat.completions.create(
                model="qwen-vl-max",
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
            return response.choices[0].message.content or ""
        except Exception as exc:
            logger.error("Qwen vision API call failed: %s", exc)
            return self._mock_vision_response(prompt)

    async def speech_to_text(
        self,
        audio_url: str,
        language: Optional[str] = None,
    ) -> Optional[str]:
        """Transcribe audio using Qwen speech model."""
        try:
            import openai
            client = openai.AsyncOpenAI(api_key=self.api_key, base_url=self.base_url)
            import httpx
            async with httpx.AsyncClient() as http_client:
                resp = await http_client.get(audio_url, timeout=30)
                resp.raise_for_status()
                audio_data = resp.content

            import io
            audio_file = io.BytesIO(audio_data)
            audio_file.name = "audio.mp3"

            transcript = await client.audio.transcriptions.create(
                model="paraformer-realtime-8k-v1",
                file=audio_file,
                language=language,
            )
            return transcript.text or ""
        except Exception as exc:
            logger.error("Qwen speech API call failed: %s", exc)
            return "[语音识别不可用]"

    def _mock_response(self, prompt: str) -> str:
        """Return mock response for development/testing."""
        prompt_lower = prompt.lower()
        if "intent" in prompt_lower or "category" in prompt_lower:
            return json.dumps({
                "intent": "consultation",
                "confidence": 75,
                "entities": {},
                "language": "en",
            })
        if "sentiment" in prompt_lower or "emotion" in prompt_lower:
            return json.dumps({
                "sentiment": "neutral",
                "score": 50,
                "keywords": [],
            })
        if "profile" in prompt_lower or "customer" in prompt_lower:
            return json.dumps({
                "summary": "New customer",
                "tags": ["new"],
                "preferred_language": "en",
                "value_tier": "medium",
            })
        if "ticket" in prompt_lower or "category" in prompt_lower:
            return json.dumps({
                "category": "other",
                "priority": "p2",
                "confidence": 60,
            })
        if "translate" in prompt_lower or "翻译" in prompt:
            return "[Mock translation]"
        return "Thank you for your message. How can I assist you today?"

    def _mock_vision_response(self, prompt: str) -> str:
        """Return mock vision response."""
        return json.dumps({
            "description": "Product image showing a package with visible content",
            "labels": ["package", "product"],
            "confidence": 80,
        })


qwen_client = QwenClient()
