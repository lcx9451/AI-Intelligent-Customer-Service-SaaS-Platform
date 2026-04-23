"""Customer profile model for behavioral analysis and preference tracking."""

from sqlalchemy import Column, String, Text

from app.db.session import Base
from app.models.base import AuditMixin
from app.db.types import JSONB, ARRAY


class Customer(AuditMixin, Base):
    __tablename__ = "customers"

    external_id = Column(String(255), nullable=False, index=True)
    profile = Column(JSONB(), default={})
    tags = Column(ARRAY(String), default=[])
    sentiment_trend = Column(JSONB(), default={})
    language = Column(String(10), nullable=True)
    region = Column(String(100), nullable=True)
    value_tier = Column(String(20), nullable=True)
    last_interaction_at = Column(Text, nullable=True)
