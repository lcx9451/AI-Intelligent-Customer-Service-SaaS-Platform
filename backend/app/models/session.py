"""Session model for customer service conversations."""

from enum import Enum as PyEnum

from sqlalchemy import Column, String, Integer, Text

from app.db.session import Base
from app.models.base import AuditMixin
from app.db.types import JSONB, DbEnum


class SessionStatus(str, PyEnum):
    ACTIVE = "active"
    WAITING = "waiting"
    CLOSED = "closed"
    TRANSFERRED = "transferred"


class ChannelType(str, PyEnum):
    WEBSITE = "website"
    WHATSAPP = "whatsapp"
    FACEBOOK = "facebook"
    EMAIL = "email"
    APP = "app"
    WECHAT = "wechat"


class SessionMode(str, PyEnum):
    AI_AUTO = "ai_auto"
    AI_ASSIST = "ai_assist"
    MANUAL = "manual"


class Session(AuditMixin, Base):
    __tablename__ = "sessions"

    customer_id = Column(String(255), nullable=False, index=True)
    status = Column(DbEnum(SessionStatus, name="session_status_enum"), nullable=False, default=SessionStatus.ACTIVE.value, index=True)
    language = Column(String(10), nullable=True)
    channel = Column(DbEnum(ChannelType, name="channel_type_enum"), nullable=False, default=ChannelType.WEBSITE.value)
    mode = Column("mode", String(20), default="ai_auto", quote=True)
    ai_confidence = Column(Integer, nullable=True)
    sentiment = Column(String(20), default="neutral")
    context_summary = Column(Text, nullable=True)
    extra_data = Column("metadata", JSONB(), default={})
