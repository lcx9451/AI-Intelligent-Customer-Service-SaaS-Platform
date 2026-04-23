"""Message model for session conversation history."""

from sqlalchemy import Column, String, Integer, Text, Index

from app.db.session import Base
from app.models.base import AuditMixin
from app.db.types import JSONB


class Message(AuditMixin, Base):
    __tablename__ = "messages"

    session_id = Column(String(255), nullable=False, index=True)
    sender_type = Column(String(20), nullable=False, index=True)
    content = Column(Text, nullable=False)
    language = Column(String(10), nullable=True)
    ai_intent = Column(String(50), nullable=True)
    ai_confidence = Column(Integer, nullable=True)
    sentiment = Column(String(20), nullable=True)
    message_metadata = Column("metadata", JSONB(), default={})

    __table_args__ = (
        Index("ix_messages_session_created", "session_id", "created_at"),
    )
