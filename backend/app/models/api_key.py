"""API Key model for open API access control."""

import uuid
from sqlalchemy import Column, String, Boolean, Integer, DateTime

from app.db.session import Base
from app.models.base import AuditMixin
from app.db.types import UUID, JSONB


class APIKey(AuditMixin, Base):
    __tablename__ = "api_keys"

    name = Column(String(255), nullable=False)
    key_hash = Column(String(255), unique=True, nullable=False, index=True)
    key_prefix = Column(String(20), nullable=False, index=True)
    tier = Column(String(20), nullable=False, default="free")  # free/pro/enterprise
    rate_limit = Column(Integer, default=100)  # requests per minute
    daily_quota = Column(Integer, default=1000)
    is_active = Column(Boolean, default=True, nullable=False)
    last_used_at = Column(DateTime(timezone=True), nullable=True)
    usage_stats = Column(JSONB(), default={})
