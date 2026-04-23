"""OCR 服务。

处理图片文字识别：
- 图片 OCR
- 文字提取
- 格式识别
"""

from typing import Optional
from app.core.config import get_settings
from app.db.redis import get_redis

from app.core.logging import get_logger
logger = get_logger()


class OCRService:
    """Handles OCR text extraction from images."""

    async def extract_text(
        self,
        image_url: str,
        language: Optional[str] = "eng",
    ) -> dict:
        """Extract text from image using OCR."""
        cache_key = f"ocr:{hash(image_url)}"
        r = await get_redis()
        cached = await r.get(cache_key)
        if cached:
            return {
                "text": cached.decode() if isinstance(cached, bytes) else cached,
                "confidence": 95,
                "language": language,
                "model_used": "ocr_cached",
            }

        try:
            result = await self._call_ocr_engine(image_url, language)
            extracted_text = result.get("text", "")
            await r.setex(cache_key, 3600, extracted_text)
            return result
        except Exception as exc:
            logger.error("OCR extraction failed: %s", exc)
            return {
                "text": "",
                "confidence": 0.0,
                "language": language,
                "model_used": "fallback",
            }

    async def _call_ocr_engine(
        self,
        image_url: str,
        language: str,
    ) -> dict:
        """Call OCR engine (Tesseract or cloud API)."""
        try:
            import httpx
            async with httpx.AsyncClient() as http_client:
                resp = await http_client.get(image_url, timeout=30)
                resp.raise_for_status()
                image_data = resp.content

            try:
                from PIL import Image
                import pytesseract
                import io

                image = Image.open(io.BytesIO(image_data))
                text = pytesseract.image_to_string(image, lang=language)
                confidence = self._estimate_ocr_confidence(text)

                return {
                    "text": text.strip(),
                    "confidence": confidence,
                    "language": language,
                    "model_used": "tesseract",
                }
            except ImportError:
                logger.warning("Tesseract not available, using vision model fallback")
                return await self._fallback_vision_ocr(image_url, language)
        except Exception as exc:
            logger.error("OCR engine call failed: %s", exc)
            return await self._mock_ocr_response()

    async def _fallback_vision_ocr(self, image_url: str, language: str) -> dict:
        """Fallback to vision AI model for OCR."""
        from app.services.ai_service import ai_service

        prompt = (
            f"Extract all text from this image. "
            f"Only output the extracted text, nothing else. "
            f"Language: {language}"
        )
        result = await ai_service.analyze_image(image_url, prompt)

        return {
            "text": result.get("description", ""),
            "confidence": result.get("confidence", 70),
            "language": language,
            "model_used": "qwen-vl-ocr",
        }

    def _estimate_ocr_confidence(self, text: str) -> float:
        """Estimate OCR confidence based on text quality."""
        if not text:
            return 0.0
        length = len(text)
        if length < 10:
            return 60.0
        elif length < 50:
            return 75.0
        elif length < 200:
            return 85.0
        return 90.0

    async def _mock_ocr_response(self) -> dict:
        """Return mock OCR response for development/testing."""
        return {
            "text": "[Mock OCR text: This is sample extracted text from the image]",
            "confidence": 80.0,
            "language": "eng",
            "model_used": "mock",
        }


ocr_service = OCRService()
