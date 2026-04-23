"""消息服务。

处理消息管理：
- 消息保存
- 消息检索
- 消息统计
"""

from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.message import Message
from app.workers.kafka_worker import kafka_service

from app.core.logging import get_logger
logger = get_logger()


class MessageService:

    async def send_message(
        self,
        db: AsyncSession,
        session_id: str,
        content: str,
        sender_type: str,
        language: Optional[str] = None,
        tenant_id: Optional[str] = None,
    ) -> dict:
        """Send a message to a session."""
        message = Message(
            session_id=session_id,
            sender_type=sender_type,
            content=content,
            language=language,
            tenant_id=tenant_id,
        )
        db.add(message)
        await db.flush()
        await db.refresh(message)

        try:
            await kafka_service.publish_session_event(
                "session.message_sent",
                session_id=session_id,
                sender_type=sender_type,
            )
        except Exception as exc:
            logger.error("Failed to publish session.message_sent event: %s", exc)

        return self._serialize(message)

    async def get_session_messages(
        self,
        db: AsyncSession,
        session_id: str,
        limit: int = 50,
        offset: int = 0,
    ) -> list:
        """Get messages for a session with pagination."""
        stmt = (
            select(Message)
            .where(Message.session_id == session_id, Message.is_deleted == False)
            .order_by(Message.created_at.desc())
            .offset(offset)
            .limit(limit)
        )
        result = await db.execute(stmt)
        messages = result.scalars().all()
        return [self._serialize(m) for m in messages]

    @staticmethod
    def _serialize(message: Message) -> dict:
        return {
            "id": str(message.id),
            "session_id": message.session_id,
            "sender_type": message.sender_type,
            "content": message.content,
            "language": message.language,
            "ai_intent": message.ai_intent,
            "ai_confidence": message.ai_confidence,
            "sentiment": message.sentiment,
            "created_at": message.created_at.isoformat() if message.created_at else None,
        }


message_service = MessageService()
