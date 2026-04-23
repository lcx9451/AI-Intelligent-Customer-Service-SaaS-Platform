"""Base model with audit fields for all tables."""

import uuid
from datetime import datetime, timezone

from sqlalchemy import Column, Boolean, DateTime, String
from sqlalchemy.sql import func

from app.db.session import Base
from app.db.types import UUID


class AuditMixin:
    """Mixin providing common audit fields for all models."""

    id = Column(UUID(as_uuid=True), primary_key=True, default=lambda: str(uuid.uuid4()))
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    created_by = Column(UUID(as_uuid=True), nullable=True)
    updated_by = Column(UUID(as_uuid=True), nullable=True)
    is_deleted = Column(Boolean, default=False, nullable=False, index=True)
    deleted_at = Column(DateTime(timezone=True), nullable=True)
    tenant_id = Column(UUID(as_uuid=True), nullable=False, index=True)
