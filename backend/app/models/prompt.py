"""AI prompt template model for managing prompt strategies."""

from enum import Enum as PyEnum

from sqlalchemy import Column, String, Integer, Text, Boolean

from app.db.session import Base
from app.models.base import AuditMixin
from app.db.types import DbEnum


class PromptType(str, PyEnum):
    INTENT_RECOGNITION = "intent_recognition"
    REPLY_GENERATION = "reply_generation"
    SENTIMENT_ANALYSIS = "sentiment_analysis"
    CUSTOMER_PROFILING = "customer_profiling"
    TICKET_CLASSIFICATION = "ticket_classification"


class PromptTemplate(AuditMixin, Base):
    __tablename__ = "ai_prompts"

    name = Column(String(255), nullable=False)
    type = Column(DbEnum(PromptType, name="prompt_type_enum"), nullable=False, default=PromptType.INTENT_RECOGNITION.value, index=True)
    content = Column(Text, nullable=False)
    version = Column(Integer, nullable=False, default=1)
    is_active = Column(Boolean, default=True, nullable=False, index=True)
    model = Column(String(50), nullable=True)
