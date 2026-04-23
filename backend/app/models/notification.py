"""Notification model for multi-channel alerts and messaging."""

from enum import Enum as PyEnum

from sqlalchemy import Column, String, Text, Boolean, Integer, DateTime, JSON
from sqlalchemy.sql import func

from app.db.session import Base
from app.models.base import AuditMixin
from app.db.types import UUID, DbEnum


class NotificationChannel(str, PyEnum):
    EMAIL = "email"
    SMS = "sms"
    PUSH = "push"
    WEBHOOK = "webhook"
    IN_APP = "in_app"


class NotificationPriority(str, PyEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class NotificationStatus(str, PyEnum):
    PENDING = "pending"
    SENT = "sent"
    DELIVERED = "delivered"
    FAILED = "failed"
    RETRYING = "retrying"


class Notification(AuditMixin, Base):
    """Notification record for tracking all outbound messages."""
    __tablename__ = "notifications"

    tenant_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    user_id = Column(UUID(as_uuid=True), nullable=True, index=True)
    
    # Content
    title = Column(String(500), nullable=False)
    content = Column(Text, nullable=False)
    template_id = Column(UUID(as_uuid=True), nullable=True)
    
    # Channel & routing
    channel = Column(DbEnum(NotificationChannel, name="notification_channel_enum"), nullable=False, default=NotificationChannel.IN_APP.value, index=True)
    recipient = Column(String(500), nullable=False)  # email/phone/user_id
    priority = Column(DbEnum(NotificationPriority, name="notification_priority_enum"), default=NotificationPriority.MEDIUM.value)
    
    # Status tracking
    status = Column(DbEnum(NotificationStatus, name="notification_status_enum"), default=NotificationStatus.PENDING.value, index=True)
    retry_count = Column(Integer, default=0)
    max_retries = Column(Integer, default=3)
    
    # Results
    sent_at = Column(DateTime(timezone=True), nullable=True)
    delivered_at = Column(DateTime(timezone=True), nullable=True)
    error_message = Column(Text, nullable=True)
    external_id = Column(String(200), nullable=True)  # External provider message ID
    
    # Context
    notification_metadata = Column(JSON, default=dict)
    related_session_id = Column(UUID(as_uuid=True), nullable=True)
    related_ticket_id = Column(UUID(as_uuid=True), nullable=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    
    def __repr__(self):
        return f"<Notification(id={self.id}, channel={self.channel}, status={self.status})>"


class NotificationRule(AuditMixin, Base):
    """Rules for automatic notification triggering."""
    __tablename__ = "notification_rules"

    tenant_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    name = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    
    # Trigger conditions
    event_type = Column(String(100), nullable=False, index=True)  # sentiment_alert, ticket_escalation, etc.
    conditions = Column(JSON, default=dict)
    
    # Notification config
    channels = Column(JSON, default=["in_app"])  # List of channels to notify
    recipients = Column(JSON, default=list)  # User IDs or roles
    template_id = Column(UUID(as_uuid=True), nullable=True)
    
    # Rate limiting
    enabled = Column(Boolean, default=True)
    cooldown_seconds = Column(Integer, default=300)  # Minimum interval between notifications
    max_per_hour = Column(Integer, default=10)
    
    # Priority override
    priority_override = Column(DbEnum(NotificationPriority, name="notification_priority_enum_rule"), nullable=True)
    
    def __repr__(self):
        return f"<NotificationRule(id={self.id}, name={self.name}, event={self.event_type})>"


class NotificationTemplate(AuditMixin, Base):
    """Templates for notification content."""
    __tablename__ = "notification_templates"

    tenant_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    name = Column(String(200), nullable=False)
    
    # Template content per channel
    email_subject = Column(String(500), nullable=True)
    email_body = Column(Text, nullable=True)
    sms_body = Column(String(500), nullable=True)
    push_title = Column(String(200), nullable=True)
    push_body = Column(Text, nullable=True)
    
    # Variables
    variables = Column(JSON, default=list)  # List of variable names {{variable}}
    
    # Metadata
    event_type = Column(String(100), nullable=True)
    language = Column(String(10), default="en")
    is_default = Column(Boolean, default=False)
    
    def __repr__(self):
        return f"<NotificationTemplate(id={self.id}, name={self.name})>"
