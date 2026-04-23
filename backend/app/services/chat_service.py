"""AI chat service - complete dialog flow with intent, RAG, reply, and confidence check."""

import json
import uuid
from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import AppException, ErrorCode
from app.core.config import get_settings
from app.models.session import Session, SessionStatus, ChannelType
from app.models.message import Message
from app.db.redis import get_redis
from app.services.ai_service import ai_service
from app.services.knowledge_service import knowledge_service
from app.services.session_service import session_service
from app.schemas.internal import KnowledgeResult, ChatResponse

from app.core.logging import get_logger
logger = get_logger()
settings = get_settings()


class ChatService:
    """Handles the complete AI chat dialog flow.
    
    Uses dependency injection via get_service() for testability.
    Manages transactions internally in the service layer.
    """

    HUMAN_TRANSFER_THRESHOLD = 50
    TRANSFER_KEYWORDS = ["转人工", "人工客服", "投诉", "退款", "赔偿", "举报"]
    HUMAN_TRANSFER_MESSAGES = {
        "zh-CN": "很抱歉，这个问题超出了我的能力范围。正在为您转接人工客服，请稍候。",
        "en": "I apologize, this is beyond my capabilities. Transferring you to a human agent now, please wait.",
        "ja": "申し訳ございません。これは私の能力を超えています。担当者におつなぎしますので、しばらくお待ちください。",
    }

    async def chat(
        self,
        db: AsyncSession,
        content: str,
        session_id: Optional[str] = None,
        language: str = "zh-CN",
        channel: str = "website",
        tenant_id: str = "00000000-0000-0000-0000-000000000000",
    ) -> ChatResponse:
        """Complete AI chat dialog flow with transaction management."""
        session = await self._get_or_create_session(
            db, session_id, language, channel, tenant_id
        )

        if session.mode == "manual":
            return self._manual_mode_response(str(session.id), "会话已由人工客服接管，请等待回复。")

        user_message = await self._save_message(
            db,
            session_id=str(session.id),
            content=content,
            sender_type="customer",
            language=language,
            tenant_id=tenant_id,
        )

        sentiment_result = await ai_service.analyze_sentiment(content, language)
        sentiment = sentiment_result.get("sentiment", "neutral")

        if sentiment in ("angry", "dissatisfied"):
            logger.info("Negative sentiment detected: %s for session %s", sentiment, session.id)

        history = await self._get_session_history(db, str(session.id))
        intent_result = await ai_service.recognize_intent(
            message=content,
            language=language,
            channel=channel,
            session_history=history,
        )
        intent = intent_result.get("intent", "consultation")
        confidence = intent_result.get("confidence", 70)

        kb_results = await self._search_knowledge(content, language, tenant_id)

        reply_result = await ai_service.generate_reply(
            message=content,
            intent=intent,
            customer_profile={"language": language, "channel": channel},
            template_content=kb_results.context,
            language=language,
        )
        reply = reply_result.get("reply", "")
        model_used = reply_result.get("model_used", settings.qwen_model)

        if kb_results.sources:
            reply = self._enrich_with_kb(reply, kb_results.sources)

        needs_human = self._should_transfer_to_human(
            confidence=confidence,
            sentiment=sentiment,
            content=content,
        )

        if needs_human:
            await self._trigger_human_transfer(db, str(session.id), confidence)
            reply = self._human_transfer_message(language)
            confidence = 30

        ai_message = await self._save_message(
            db,
            session_id=str(session.id),
            content=reply,
            sender_type="ai",
            language=language,
            tenant_id=tenant_id,
            ai_intent=intent,
            ai_confidence=confidence,
            sentiment=sentiment,
            metadata={
                "model_used": model_used,
                "sources": kb_results.sources,
                "needs_human": needs_human,
            },
        )

        return ChatResponse(
            session_id=str(session.id),
            message_id=str(user_message.id),
            reply=reply,
            reply_id=str(ai_message.id),
            intent=intent,
            confidence=confidence,
            sentiment=sentiment,
            needs_human=needs_human,
            sources=kb_results.sources,
            model_used=model_used,
        )

    async def chat_with_transaction(
        self,
        db: AsyncSession,
        content: str,
        session_id: Optional[str] = None,
        language: str = "zh-CN",
        channel: str = "website",
        tenant_id: str = "00000000-0000-0000-0000-000000000000",
    ) -> ChatResponse:
        """Chat with automatic transaction management (recommended for API layer)."""
        result = await self.chat(
            db=db,
            content=content,
            session_id=session_id,
            language=language,
            channel=channel,
            tenant_id=tenant_id,
        )
        await db.commit()
        return result

    async def get_chat_history(
        self,
        db: AsyncSession,
        session_id: str,
        limit: int = 50,
        offset: int = 0,
    ) -> dict:
        """Get chat message history for a session."""
        stmt = (
            select(Message)
            .where(Message.session_id == session_id, Message.is_deleted == False)
            .order_by(Message.created_at.desc())
            .limit(limit)
            .offset(offset)
        )
        result = await db.execute(stmt)
        messages = result.scalars().all()

        return {
            "session_id": session_id,
            "messages": [
                {
                    "id": str(m.id),
                    "sender_type": m.sender_type,
                    "content": m.content,
                    "intent": m.ai_intent,
                    "confidence": m.ai_confidence,
                    "sentiment": m.sentiment,
                    "created_at": m.created_at.isoformat() if m.created_at else None,
                    "metadata": m.message_metadata,
                }
                for m in reversed(messages)
            ],
            "total": len(messages),
        }

    async def stream_chat(
        self,
        db: AsyncSession,
        content: str,
        session_id: Optional[str] = None,
        language: str = "zh-CN",
        channel: str = "website",
        tenant_id: str = "00000000-0000-0000-0000-000000000000",
    ):
        """Streaming chat with Server-Sent Events (SSE)."""
        session = await self._get_or_create_session(
            db, session_id, language, channel, tenant_id
        )

        user_message = await self._save_message(
            db,
            session_id=str(session.id),
            content=content,
            sender_type="customer",
            language=language,
            tenant_id=tenant_id,
        )

        yield {"event": "session", "data": {"session_id": str(session.id), "message_id": str(user_message.id)}}

        sentiment_result = await ai_service.analyze_sentiment(content, language)
        sentiment = sentiment_result.get("sentiment", "neutral")

        history = await self._get_session_history(db, str(session.id))
        intent_result = await ai_service.recognize_intent(
            message=content, language=language, channel=channel, session_history=history,
        )
        intent = intent_result.get("intent", "consultation")
        confidence = intent_result.get("confidence", 70)

        yield {"event": "intent", "data": {"intent": intent, "confidence": confidence, "sentiment": sentiment}}

        kb_results = await self._search_knowledge(content, language, tenant_id)

        reply_result = await ai_service.generate_reply(
            message=content, intent=intent,
            customer_profile={"language": language, "channel": channel},
            template_content=kb_results.context, language=language,
        )
        reply = reply_result.get("reply", "")
        model_used = reply_result.get("model_used", settings.qwen_model)

        for i in range(0, len(reply), 4):
            chunk = reply[i:i+4]
            yield {"event": "token", "data": {"content": chunk}}

        ai_message = await self._save_message(
            db, session_id=str(session.id), content=reply, sender_type="ai",
            language=language, tenant_id=tenant_id,
            ai_intent=intent, ai_confidence=confidence, sentiment=sentiment,
            metadata={"model_used": model_used, "sources": kb_results.sources},
        )

        yield {"event": "complete", "data": {
            "reply_id": str(ai_message.id),
            "reply": reply,
            "intent": intent,
            "confidence": confidence,
            "sentiment": sentiment,
            "model_used": model_used,
        }}

    async def stream_chat_with_commit(
        self,
        db: AsyncSession,
        content: str,
        session_id: Optional[str] = None,
        language: str = "zh-CN",
        channel: str = "website",
        tenant_id: str = "00000000-0000-0000-0000-000000000000",
    ):
        """Streaming chat with transaction commit after stream completes."""
        async for event in self.stream_chat(
            db=db,
            content=content,
            session_id=session_id,
            language=language,
            channel=channel,
            tenant_id=tenant_id,
        ):
            yield event
        await db.commit()

    async def _get_or_create_session(
        self, db: AsyncSession, session_id: Optional[str],
        language: str, channel: str, tenant_id: str,
    ) -> Session:
        """Get existing session or create new one."""
        if session_id:
            stmt = select(Session).where(
                Session.id == session_id, Session.is_deleted == False
            )
            result = await db.execute(stmt)
            session = result.scalar_one_or_none()
            if session:
                return session

        session_obj = Session(
            customer_id=f"anon_{uuid.uuid4().hex[:8]}",
            status=SessionStatus.ACTIVE,
            channel=channel,
            language=language,
            tenant_id=tenant_id,
        )
        db.add(session_obj)
        await db.flush()
        return session_obj

    async def _save_message(
        self, db: AsyncSession, session_id: str, content: str,
        sender_type: str, language: str, tenant_id: str,
        ai_intent: Optional[str] = None,
        ai_confidence: Optional[int] = None,
        sentiment: Optional[str] = None,
        metadata: Optional[dict] = None,
    ) -> Message:
        """Save a message to the database."""
        message = Message(
            session_id=session_id,
            sender_type=sender_type,
            content=content,
            language=language,
            ai_intent=ai_intent,
            ai_confidence=ai_confidence,
            sentiment=sentiment,
            message_metadata=metadata or {},
            tenant_id=tenant_id,
        )
        db.add(message)
        await db.flush()
        await db.refresh(message)
        return message

    async def _get_session_history(self, db: AsyncSession, session_id: str, limit: int = 10) -> list:
        """Get recent conversation history for context."""
        stmt = (
            select(Message)
            .where(Message.session_id == session_id, Message.is_deleted == False)
            .order_by(Message.created_at.desc())
            .limit(limit)
        )
        result = await db.execute(stmt)
        messages = result.scalars().all()
        return [m.content for m in reversed(messages)]

    async def _search_knowledge(self, query: str, language: str, tenant_id: str) -> KnowledgeResult:
        """Search knowledge base for relevant content."""
        try:
            results = await knowledge_service.search(
                query=query, language=language, tenant_id=tenant_id, top_k=3,
            )
            docs = results.get("documents", [])
            if not docs:
                return KnowledgeResult()

            context = "\n\n".join(
                f"文档 {i+1}: {doc.get('title', '')}\n{doc.get('content', '')}"
                for i, doc in enumerate(docs)
            )
            sources = [doc.get("title", "") for doc in docs]
            return KnowledgeResult(context=context, sources=sources)
        except Exception as e:
            logger.warning("Knowledge base search failed: %s", e)
            return KnowledgeResult()

    def _enrich_with_kb(self, reply: str, sources: list) -> str:
        """Add knowledge source attribution to reply."""
        if sources:
            source_note = f"\n\n参考来源：{', '.join(sources[:3])}"
            return reply + source_note
        return reply

    def _should_transfer_to_human(
        self, confidence: int, sentiment: str, content: str,
    ) -> bool:
        """Determine if the conversation should be transferred to human agent."""
        if confidence < self.HUMAN_TRANSFER_THRESHOLD:
            return True
        if sentiment == "angry":
            return True
        if any(kw in content for kw in self.TRANSFER_KEYWORDS):
            return True
        return False

    async def _trigger_human_transfer(self, db: AsyncSession, session_id: str, confidence: int):
        """Trigger human transfer and update session status."""
        try:
            stmt = select(Session).where(Session.id == session_id, Session.is_deleted == False)
            result = await db.execute(stmt)
            session = result.scalar_one_or_none()
            if session:
                session.mode = "manual"
                session.status = "waiting"
                await db.flush()
        except Exception as e:
            logger.error("Failed to trigger human transfer: %s", e)

    def _human_transfer_message(self, language: str) -> str:
        """Return human transfer message in user's language."""
        return self.HUMAN_TRANSFER_MESSAGES.get(language, self.HUMAN_TRANSFER_MESSAGES["en"])

    def _manual_mode_response(self, session_id: str, message: str) -> ChatResponse:
        """Return a response indicating manual (human) mode."""
        return ChatResponse(
            session_id=session_id,
            message_id="",
            reply=message,
            reply_id="",
            intent="transfer_to_human",
            confidence=0,
            sentiment="neutral",
            needs_human=True,
            sources=[],
            model_used="manual",
        )


chat_service = ChatService()
