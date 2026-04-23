"""Audit log model for compliance tracking."""

from sqlalchemy import Column, String, Text

from app.db.session import Base
from app.db.types import JSONB


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(String(255), primary_key=True)
    user_id = Column(String(255), nullable=False, index=True)
    tenant_id = Column(String(255), nullable=False, index=True)
    action = Column(String(50), nullable=False, index=True)
    resource_type = Column(String(50), nullable=False)
    resource_id = Column(String(255), nullable=True)
    old_value = Column(JSONB(), nullable=True)
    new_value = Column(JSONB(), nullable=True)
    ip_address = Column(String(50), nullable=True)
    user_agent = Column(String(500), nullable=True)
    created_at = Column(String(50), nullable=False, index=True)
