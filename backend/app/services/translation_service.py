"""翻译服务。

处理多语言翻译：
- 文本翻译
- 翻译缓存（Redis）
- 语言检测
"""

from typing import Optional

from app.core.errors import AppException, ErrorCode
from app.db.redis import get_redis
from app.services.ai_service import ai_service

from app.core.logging import get_logger
logger = get_logger()


class TranslationService:
    """Handle text translation with caching and fallback engines."""

    async def translate(
        self,
        text: str,
        source_lang: str,
        target_lang: str,
    ) -> str:
        """Translate text between languages with caching."""
        return await ai_service.translate(text, source_lang, target_lang)

    async def detect_language(self, text: str) -> str:
        """Detect the language of given text."""
        lang_indicators = {
            "zh": ["的", "了", "是", "我", "有", "在"],
            "ja": ["の", "です", "ます", "は", "が", "に"],
            "ko": ["은", "는", "이", "가", "을", "를"],
            "es": ["el", "la", "los", "las", "de", "que", "y"],
            "fr": ["le", "la", "les", "de", "que", "et", "un"],
            "de": ["der", "die", "das", "und", "ist", "von"],
            "ru": ["в", "и", "не", "на", "я", "быть"],
            "ar": ["في", "من", "على", "هذا", "إلى"],
            "pt": ["o", "a", "os", "as", "de", "que", "e"],
        }

        for lang, words in lang_indicators.items():
            if any(w in text for w in words):
                return lang
        return "en"

    async def batch_translate(
        self,
        texts: list[str],
        source_lang: str,
        target_lang: str,
    ) -> list[dict]:
        """Batch translate multiple texts."""
        results = []
        for i, text in enumerate(texts):
            try:
                translated = await self.translate(text, source_lang, target_lang)
                results.append({
                    "index": i,
                    "source_text": text,
                    "translated_text": translated,
                    "status": "success",
                })
            except Exception as e:
                results.append({
                    "index": i,
                    "source_text": text,
                    "translated_text": "",
                    "status": "failed",
                    "error": str(e),
                })
        return results

    async def manage_glossary(
        self,
        action: str,
        tenant_id: str,
        term: Optional[str] = None,
        translation: Optional[str] = None,
    ) -> dict:
        """Manage translation glossary terms."""
        cache_key = f"glossary:{tenant_id}"
        r = await get_redis()

        if action == "list":
            data = await r.hgetall(cache_key)
            return {k.decode() if isinstance(k, bytes) else k: v.decode() if isinstance(v, bytes) else v for k, v in data.items()}

        if action == "add" and term and translation:
            await r.hset(cache_key, term, translation)
            return {"status": "added", "term": term}

        if action == "delete" and term:
            await r.hdel(cache_key, term)
            return {"status": "deleted", "term": term}

        return {"status": "error", "message": "Invalid action or missing parameters"}


translation_service = TranslationService()
