"""AI service with multi-model routing and intent recognition."""

import json
import io
from typing import Optional

import httpx
import openai

from app.core.config import get_settings
from app.core.errors import AppException, ErrorCode
from app.db.redis import get_redis
from app.core.logging import get_logger

logger = get_logger()


class ModelProvider:
    PRIMARY = "openai"
    FALLBACK = "anthropic"
    LOCAL = "local"


class AIService:
    """Handles AI model calls with fallback and confidence scoring."""

    INTENT_CATEGORIES = {
        "consultation": "咨询",
        "after_sales": "售后",
        "technical_support": "技术支持",
        "complaint": "投诉",
        "marketing": "营销",
    }

    async def recognize_intent(
        self,
        message: str,
        language: str = "en",
        channel: Optional[str] = None,
        session_history: Optional[list[str]] = None,
    ) -> dict:
        """Recognize user intent from message using AI model."""
        prompt = self._build_intent_prompt(message, language, channel, session_history)

        try:
            result = await self._call_model(prompt, model_type="intent")
            parsed = self._parse_json_result(result)
            parsed["confidence"] = self._normalize_confidence(parsed.get("confidence", 0))
            return parsed
        except AppException:
            raise
        except Exception as exc:
            logger.error("Intent recognition failed: %s", exc)
            fallback = await self._fallback_call(prompt, model_type="intent")
            if fallback:
                parsed = self._parse_json_result(fallback)
                parsed["confidence"] = self._normalize_confidence(parsed.get("confidence", 0))
                return parsed
            return self._rule_based_intent(message)

    async def generate_reply(
        self,
        message: str,
        intent: str,
        customer_profile: Optional[dict] = None,
        template_content: Optional[str] = None,
        language: str = "en",
    ) -> dict:
        """Generate AI reply based on intent and context."""
        prompt = self._build_reply_prompt(message, intent, customer_profile, template_content, language)

        try:
            result = await self._call_model(prompt, model_type="reply")
            return {
                "reply": result.strip(),
                "confidence": 85,
                "model_used": get_settings().qwen_model,
            }
        except AppException:
            raise
        except Exception as exc:
            logger.error("Reply generation failed: %s", exc)
            fallback = await self._fallback_call(prompt, model_type="reply")
            if fallback:
                return {
                    "reply": fallback.strip(),
                    "confidence": 70,
                    "model_used": get_settings().ai_fallback_model,
                }
            return {
                "reply": self._rule_based_reply(message, intent),
                "confidence": 40,
                "model_used": "rule_engine",
            }

    async def analyze_sentiment(
        self,
        message: str,
        language: str = "en",
        culture: Optional[str] = None,
    ) -> dict:
        """Analyze message sentiment and intensity."""
        prompt = self._build_sentiment_prompt(message, language, culture)

        try:
            result = await self._call_model(prompt, model_type="sentiment")
            parsed = self._parse_json_result(result)
            return {
                "sentiment": parsed.get("sentiment", "neutral"),
                "score": parsed.get("score", 50),
                "keywords": parsed.get("keywords", []),
            }
        except Exception as exc:
            logger.error("Sentiment analysis failed: %s", exc)
            return self._rule_based_sentiment(message)

    async def generate_customer_profile(
        self,
        session_history: list[dict],
        behavior_data: Optional[dict] = None,
    ) -> dict:
        """Generate customer profile from interaction history."""
        prompt = self._build_profile_prompt(session_history, behavior_data)

        try:
            result = await self._call_model(prompt, model_type="profile")
            return self._parse_json_result(result)
        except Exception as exc:
            logger.error("Profile generation failed: %s", exc)
            return {"summary": "Insufficient data for profile", "tags": []}

    async def classify_ticket(
        self,
        title: str,
        description: str,
        channel: Optional[str] = None,
    ) -> dict:
        """Classify ticket category and priority."""
        prompt = self._build_ticket_prompt(title, description, channel)

        try:
            result = await self._call_model(prompt, model_type="ticket")
            parsed = self._parse_json_result(result)
            return {
                "category": parsed.get("category", "other"),
                "priority": parsed.get("priority", "p2"),
                "confidence": parsed.get("confidence", 60),
            }
        except Exception as exc:
            logger.error("Ticket classification failed: %s", exc)
            return {"category": "other", "priority": "p2", "confidence": 50}

    async def translate(
        self,
        text: str,
        source_lang: str,
        target_lang: str,
    ) -> str:
        """Translate text between languages."""
        cache_key = f"translation:{source_lang}:{target_lang}:{hash(text)}"
        r = await get_redis()
        cached = await r.get(cache_key)
        if cached:
            return cached.decode() if isinstance(cached, bytes) else cached

        prompt = (
            f"Translate the following text from {source_lang} to {target_lang}. "
            f"Only output the translation, nothing else.\n\n{text}"
        )

        try:
            result = await self._call_model(prompt, model_type="translation")
            translated = result.strip()
            await r.setex(cache_key, 86400, translated)
            return translated
        except Exception as exc:
            logger.error("Translation failed: %s", exc)
            return text

    async def _call_model(self, prompt: str, model_type: str = "general") -> str:
        """Call Qwen model via DashScope (OpenAI-compatible)."""
        settings = get_settings()

        try:
            client = openai.AsyncOpenAI(
                api_key=settings.qwen_api_key,
                base_url=settings.qwen_base_url,
            )
            response = await client.chat.completions.create(
                model=settings.qwen_model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3,
                max_tokens=1000,
                timeout=settings.ai_timeout_seconds,
            )
            return response.choices[0].message.content or ""
        except ImportError:
            logger.warning("OpenAI SDK not installed, using mock response")
            return self._mock_response(model_type, prompt)
        except Exception as exc:
            logger.error("Qwen model call failed: %s", exc)
            fallback = await self._fallback_call(prompt, model_type)
            if fallback:
                return fallback
            return self._mock_response(model_type, prompt)

    async def _fallback_call(self, prompt: str, model_type: str = "general") -> Optional[str]:
        """Call fallback Qwen model (qwen-turbo)."""
        settings = get_settings()
        if not settings.qwen_api_key:
            return None

        try:
            client = openai.AsyncOpenAI(
                api_key=settings.qwen_api_key,
                base_url=settings.qwen_base_url,
            )
            response = await client.chat.completions.create(
                model=settings.ai_fallback_model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3,
                max_tokens=1000,
                timeout=settings.ai_timeout_seconds,
            )
            return response.choices[0].message.content or ""
        except Exception:
            return None

    def _build_intent_prompt(
        self,
        message: str,
        language: str,
        channel: Optional[str],
        session_history: Optional[list[str]],
    ) -> str:
        history_context = "\n".join(session_history[-5:]) if session_history else "No history"
        channel_context = f"Channel: {channel}" if channel else ""
        return (
            f"You are an AI intent recognition system. Analyze the following customer message "
            f"and identify the intent, confidence score (0-100), and any entities.\n\n"
            f"Language: {language}\n"
            f"{channel_context}\n"
            f"Recent history:\n{history_context}\n\n"
            f"Message: {message}\n\n"
            f"Respond in JSON format:\n"
            f'{{"intent": "<category>", "confidence": <0-100>, "entities": {{}}, "language": "{language}"}}\n\n'
            f"Categories: {', '.join(self.INTENT_CATEGORIES.keys())}"
        )

    def _build_reply_prompt(
        self,
        message: str,
        intent: str,
        customer_profile: Optional[dict],
        template_content: Optional[str],
        language: str,
    ) -> str:
        profile_context = f"Customer profile: {json.dumps(customer_profile)}" if customer_profile else ""
        template_context = f"Use this template as a starting point: {template_content}" if template_content else ""
        return (
            f"You are a professional customer service representative. "
            f"Generate a helpful reply to the customer message.\n\n"
            f"Intent: {intent}\n"
            f"Language: {language}\n"
            f"{profile_context}\n"
            f"{template_context}\n\n"
            f"Customer message: {message}\n\n"
            f"Requirements:\n"
            f"- Be polite and professional\n"
            f"- Do not make up information\n"
            f"- Do not promise refunds\n"
            f"- Do not provide legal advice\n"
            f"- Respond in {language}"
        )

    def _build_sentiment_prompt(
        self,
        message: str,
        language: str,
        culture: Optional[str],
    ) -> str:
        culture_context = f"Culture: {culture}" if culture else ""
        return (
            f"Analyze the sentiment of the following message. Consider cultural context.\n\n"
            f"Language: {language}\n"
            f"{culture_context}\n\n"
            f"Message: {message}\n\n"
            f"Respond in JSON format:\n"
            f'{{"sentiment": "<satisfied/neutral/dissatisfied/angry>", "score": <0-100>, "keywords": []}}'
        )

    def _build_profile_prompt(
        self,
        session_history: list[dict],
        behavior_data: Optional[dict],
    ) -> str:
        return (
            f"Generate a customer profile based on interaction history.\n\n"
            f"Sessions: {json.dumps(session_history[-10:])}\n"
            f"Behavior: {json.dumps(behavior_data or {})}\n\n"
            f"Respond in JSON format:\n"
            f'{{"summary": "<brief summary>", "tags": ["tag1", "tag2"], '
            f'"preferred_language": "<lang>", "value_tier": "<high/medium/low>"}}'
        )

    def _build_ticket_prompt(
        self,
        title: str,
        description: str,
        channel: Optional[str],
    ) -> str:
        channel_context = f"Channel: {channel}" if channel else ""
        return (
            f"Classify this support ticket into category and priority.\n\n"
            f"{channel_context}\n\n"
            f"Title: {title}\n"
            f"Description: {description}\n\n"
            f"Respond in JSON format:\n"
            f'{{"category": "<category>", "priority": "<p0/p1/p2/p3>", "confidence": <0-100>}}\n\n'
            f"Categories: logistics, product_quality, return_exchange, technical_support, account, complaint, other\n"
            f"Priority: p0 (urgent), p1 (high), p2 (medium), p3 (low)"
        )

    def _parse_json_result(self, result: str) -> dict:
        """Parse JSON from AI response."""
        cleaned = result.strip()
        if cleaned.startswith("```"):
            cleaned = cleaned.split("\n", 1)[-1].rsplit("```", 1)[0].strip()
        try:
            return json.loads(cleaned)
        except json.JSONDecodeError:
            logger.warning("Failed to parse AI JSON response: %s", result[:200])
            return {}

    def _normalize_confidence(self, confidence: int) -> int:
        """Ensure confidence is within 0-100."""
        return max(0, min(100, int(confidence)))

    def _rule_based_intent(self, message: str) -> dict:
        """Fallback rule-based intent recognition using keywords."""
        msg_lower = message.lower()
        is_zh = any("\u4e00" <= c <= "\u9fff" for c in message)
        keywords = {
            "complaint": ["angry", "terrible", "worst", "complaint", "unacceptable", "disappointed", "投诉", "差评", "太垃圾", "太差", "不满意"],
            "after_sales": ["return", "refund", "exchange", "broken", "damaged", "warranty", "退货", "退款", "换货", "维修", "售后"],
            "technical_support": ["not working", "error", "bug", "crash", "how to", "setup", "怎么用", "故障", "不会用", "技术支持", "如何"],
            "consultation": ["price", "cost", "shipping", "delivery", "available", "stock", "价格", "多少钱", "运费", "发货", "推荐", "产品", "有什么"],
            "marketing": ["discount", "coupon", "deal", "offer", "promotion", "优惠", "折扣", "活动", "促销"],
        }
        for intent, words in keywords.items():
            if any(w in msg_lower for w in words):
                return {"intent": intent, "confidence": 60, "entities": {}, "language": "zh-CN" if is_zh else "en"}
        return {"intent": "consultation", "confidence": 50, "entities": {}, "language": "zh-CN" if is_zh else "en"}

    def _rule_based_sentiment(self, message: str) -> dict:
        """Fallback rule-based sentiment analysis."""
        msg_lower = message.lower()
        positive = ["good", "great", "excellent", "thanks", "happy", "love", "satisfied"]
        negative = ["bad", "terrible", "worst", "angry", "hate", "unhappy", "disappointed"]
        score_positive = sum(1 for w in positive if w in msg_lower)
        score_negative = sum(1 for w in negative if w in msg_lower)
        if score_negative > score_positive:
            return {"sentiment": "dissatisfied", "score": 30, "keywords": []}
        if score_positive > score_negative:
            return {"sentiment": "satisfied", "score": 80, "keywords": []}
        return {"sentiment": "neutral", "score": 50, "keywords": []}

    def _rule_based_reply(self, message: str, intent: str) -> str:
        """Fallback rule-based reply generation."""
        is_zh = any("\u4e00" <= c <= "\u9fff" for c in message)
        if is_zh:
            replies = {
                "complaint": "非常抱歉给您带来不便，我已记录您的问题，正在为您核实处理。",
                "after_sales": "您好！关于退换货问题，请提供订单号，我将帮您处理。",
                "technical_support": "您好！请描述一下具体的技术问题，我会尽力帮您解决。",
                "consultation": "您好！很高兴为您解答，请问有什么可以帮您的？",
                "marketing": "您好！我们目前有优惠活动，让我为您介绍一下。",
            }
            return replies.get(intent, "您好！请问有什么可以帮您的？")
        replies = {
            "complaint": "I understand your concern and I'm sorry to hear about this issue. Let me look into this for you right away.",
            "after_sales": "Thank you for reaching out about your order. I'll help you with the return/exchange process.",
            "technical_support": "I'd be happy to help you resolve this technical issue. Could you provide more details?",
            "consultation": "Thank you for your inquiry. Let me provide you with the information you need.",
            "marketing": "Thank you for your interest! Let me share our current offers with you.",
        }
        return replies.get(intent, "Thank you for contacting us. How can I help you today?")

    async def analyze_image(
        self,
        image_url: str,
        prompt: Optional[str] = None,
    ) -> dict:
        """Analyze image content using vision model."""
        query = prompt or "Describe this image in detail, identify key objects and text."

        result = await self._call_vision_model(image_url, query)
        parsed = self._parse_json_result(result)
        return {
            "description": parsed.get("description", ""),
            "labels": parsed.get("labels", []),
            "confidence": parsed.get("confidence", 80),
            "model_used": "qwen-vl",
        }

    async def transcribe_audio(
        self,
        audio_url: str,
        language: Optional[str] = None,
    ) -> dict:
        """Transcribe audio file to text."""
        try:
            result = await self._call_speech_model(audio_url, language)
            return {
                "text": result.get("text", ""),
                "confidence": result.get("confidence", 0.9),
                "language": result.get("language", language or "en"),
                "model_used": "whisper",
            }
        except Exception as exc:
            logger.error("Speech transcription failed: %s", exc)
            return {
                "text": "",
                "confidence": 0.0,
                "language": language or "en",
                "model_used": "fallback",
            }

    async def parse_document(
        self,
        file_url: str,
        file_type: Optional[str] = None,
    ) -> dict:
        """Extract text and generate summary from document."""
        try:
            extracted_text = await self._extract_text_from_file(file_url, file_type)
            summary_prompt = f"Summarize the following document in 3-5 sentences:\n\n{extracted_text[:5000]}"
            summary = await self._call_model(summary_prompt, model_type="summary")
            return {
                "extracted_text": extracted_text,
                "summary": summary.strip(),
                "file_type": file_type or "unknown",
                "model_used": get_settings().openai_model,
            }
        except Exception as exc:
            logger.error("Document parsing failed: %s", exc)
            return {
                "extracted_text": "",
                "summary": "Document parsing unavailable",
                "file_type": file_type or "unknown",
                "model_used": "fallback",
            }

    async def _call_vision_model(self, image_url: str, prompt: str) -> str:
        """Call vision model (Qwen VL)."""
        settings = get_settings()

        try:
            client = openai.AsyncOpenAI(
                api_key=settings.qwen_api_key,
                base_url=settings.qwen_base_url,
            )
            response = await client.chat.completions.create(
                model="qwen-vl-max" if "qwen" in settings.qwen_model else settings.qwen_model,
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
                timeout=settings.ai_timeout_seconds,
            )
            return response.choices[0].message.content or ""
        except ImportError:
            logger.warning("OpenAI SDK not installed, using mock vision response")
            return self._mock_response("vision", prompt)
        except Exception as exc:
            logger.error("Vision model call failed: %s", exc)
            return self._mock_response("vision", prompt)

    async def _fallback_vision_call(self, image_url: str, prompt: str) -> Optional[str]:
        """Fallback to Anthropic vision model."""
        settings = get_settings()
        if not settings.anthropic_api_key:
            return None

        try:
            import anthropic
            client = anthropic.AsyncAnthropic(api_key=settings.anthropic_api_key)
            response = await client.messages.create(
                model=settings.anthropic_vision_model if hasattr(settings, 'anthropic_vision_model') else settings.anthropic_model,
                max_tokens=1000,
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {"type": "image", "source": {"type": "url", "url": image_url}},
                            {"type": "text", "text": prompt},
                        ],
                    }
                ],
            )
            return response.content[0].text if response.content else ""
        except Exception as exc:
            logger.error("Fallback vision model call failed: %s", exc)
            return None

    async def _call_speech_model(self, audio_url: str, language: Optional[str] = None) -> dict:
        """Call speech transcription model (Whisper)."""
        try:
            client = openai.AsyncOpenAI(api_key=get_settings().openai_api_key)

            async with httpx.AsyncClient() as http_client:
                resp = await http_client.get(audio_url, timeout=30)
                resp.raise_for_status()
                audio_data = resp.content

            audio_file = io.BytesIO(audio_data)
            audio_file.name = "audio.mp3"

            transcript = await client.audio.transcriptions.create(
                model="whisper-1",
                file=audio_file,
                language=language,
            )
            return {"text": transcript.text, "confidence": 0.95, "language": language or "en"}
        except ImportError:
            logger.warning("OpenAI SDK not installed, using mock speech response")
            return {"text": "[Mock transcription]", "confidence": 0.8, "language": language or "en"}
        except Exception as exc:
            logger.error("Whisper API call failed: %s", exc)
            raise AppException(ErrorCode.AI_MODEL_CALL_FAILED, f"Speech transcription failed: {exc}")

    async def _extract_text_from_file(self, file_url: str, file_type: Optional[str] = None) -> str:
        """Extract text from document (PDF, Word, Excel)."""
        try:
            async with httpx.AsyncClient() as http_client:
                resp = await http_client.get(file_url, timeout=30)
                resp.raise_for_status()
                file_data = resp.content

            ext = (file_type or file_url.split(".")[-1]).lower()

            if ext in ("pdf",):
                from pypdf import PdfReader
                pdf_file = io.BytesIO(file_data)
                reader = PdfReader(pdf_file)
                return "\n".join(page.extract_text() or "" for page in reader.pages)
            elif ext in ("docx",):
                from docx import Document
                doc = Document(io.BytesIO(file_data))
                return "\n".join(p.text for p in doc.paragraphs)
            elif ext in ("txt", "md", "log"):
                return file_data.decode("utf-8", errors="ignore")
            else:
                return f"[Unsupported file type: {ext}]"
        except ImportError as exc:
            logger.warning("Document parsing library not installed: %s", exc)
            return f"[Document parsing libraries unavailable]"
        except Exception as exc:
            logger.error("Document text extraction failed: %s", exc)
            return f"[Extraction failed: {exc}]"

    def _mock_response(self, model_type: str, prompt: str) -> str:
        """Return mock response for development/testing."""
        is_zh = any("\u4e00" <= c <= "\u9fff" for c in prompt)
        if model_type == "intent":
            msg_part = prompt.split("Message: ")[-1].split("\n\n")[0] if "Message: " in prompt else prompt
            intent_result = self._rule_based_intent(msg_part)
            intent_result["language"] = "zh-CN" if is_zh else "en"
            return json.dumps(intent_result)
        if model_type == "sentiment":
            return json.dumps({"sentiment": "neutral", "score": 50, "keywords": []})
        if model_type == "profile":
            return json.dumps({"summary": "New customer", "tags": ["new"], "preferred_language": "en", "value_tier": "medium"})
        if model_type == "ticket":
            return json.dumps({"category": "other", "priority": "p2", "confidence": 60})
        if model_type == "translation":
            return "[Mock translation]"
        if model_type == "vision":
            return json.dumps({
                "description": "Product image showing a damaged package with visible wear and tear",
                "labels": ["package", "damaged", "product", "shipping"],
                "confidence": 85,
            })
        if model_type == "reply":
            intent_in_prompt = None
            for intent_key in self.INTENT_CATEGORIES:
                if f"Intent: {intent_key}" in prompt:
                    intent_in_prompt = intent_key
                    break
            if not intent_in_prompt:
                msg_part = prompt.split("Customer message: ")[-1].split("\n\n")[0] if "Customer message: " in prompt else prompt
                rule_intent = self._rule_based_intent(msg_part)
                intent_in_prompt = rule_intent.get("intent", "consultation")
            if is_zh:
                replies = {
                    "complaint": "非常抱歉给您带来不便，我已记录您的问题，正在为您核实处理。",
                    "after_sales": "您好！关于退换货问题，请提供订单号，我将帮您处理。",
                    "technical_support": "您好！请描述一下具体的技术问题，我会尽力帮您解决。",
                    "consultation": "您好！很高兴为您解答，请问有什么可以帮您的？",
                    "marketing": "您好！我们目前有优惠活动，让我为您介绍一下。",
                }
                return replies.get(intent_in_prompt, "您好！请问有什么可以帮您的？")
            return "Thank you for your message. How can I assist you today?"
        return "Thank you for your message. How can I assist you today?"


ai_service = AIService()
