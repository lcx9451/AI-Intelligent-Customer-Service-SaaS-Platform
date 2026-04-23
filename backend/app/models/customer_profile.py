"""Customer profile model for tag system, RFM segmentation and behavior tracking."""

from sqlalchemy import Column, String, Text, Boolean, Integer, Float, DateTime, JSON
from sqlalchemy.sql import func

from app.db.session import Base
from app.models.base import AuditMixin
from app.db.types import UUID


class CustomerProfile(AuditMixin, Base):
    """Extended customer profile with computed attributes."""
    __tablename__ = "customer_profiles"

    customer_id = Column(UUID(as_uuid=True), nullable=False, unique=True, index=True)
    tenant_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    
    # RFM scores
    recency_score = Column(Integer, default=0)  # 1-5, how recent last interaction
    frequency_score = Column(Integer, default=0)  # 1-5, how often they interact
    monetary_score = Column(Integer, default=0)  # 1-5, revenue potential
    
    rfm_segment = Column(String(50), nullable=True, index=True)  # champions, loyal, at_risk, lost, etc.
    rfm_score = Column(Float, default=0)  # Combined RFM score
    
    # Computed attributes
    total_sessions = Column(Integer, default=0)
    total_tickets = Column(Integer, default=0)
    resolved_tickets = Column(Integer, default=0)
    avg_satisfaction = Column(Float, nullable=True)
    lifetime_value = Column(Float, default=0)
    
    # Behavioral stats
    preferred_language = Column(String(10), default="en")
    preferred_channel = Column(String(50), nullable=True)
    last_interaction_at = Column(DateTime(timezone=True), nullable=True)
    first_interaction_at = Column(DateTime(timezone=True), nullable=True)
    
    # Sentiment tracking
    avg_sentiment = Column(Float, nullable=True)  # -1 to 1
    sentiment_trend = Column(String(20), nullable=True)  # improving/stable/declining
    
    # Profile metadata
    profile_completeness = Column(Float, default=0)  # 0-100%
    last_updated_at = Column(DateTime(timezone=True), server_default=func.now())
    
    def __repr__(self):
        return f"<CustomerProfile(customer_id={self.customer_id}, segment={self.rfm_segment})>"


class CustomerTag(AuditMixin, Base):
    """Tags for customer segmentation and labeling."""
    __tablename__ = "customer_tags"

    tenant_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    name = Column(String(100), nullable=False, index=True)
    category = Column(String(50), nullable=True, index=True)  # demographic/behavioral/value/risk
    color = Column(String(20), default="#3b82f6")
    description = Column(Text, nullable=True)
    
    # Auto-tagging rules
    auto_tag = Column(Boolean, default=False)
    rule_conditions = Column(JSON, default=dict)  # Conditions for auto-tagging
    
    # Usage stats
    usage_count = Column(Integer, default=0)
    
    def __repr__(self):
        return f"<CustomerTag(id={self.id}, name={self.name})>"


class CustomerTagAssignment(AuditMixin, Base):
    """Assignment of tags to customers."""
    __tablename__ = "customer_tag_assignments"

    tenant_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    customer_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    tag_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    
    # Assignment metadata
    assigned_by = Column(String(50), default="system")  # system/manual/rule
    assigned_by_user_id = Column(UUID(as_uuid=True), nullable=True)
    confidence = Column(Float, nullable=True)  # For auto-assigned tags
    
    # Expiry
    expires_at = Column(DateTime(timezone=True), nullable=True)
    
    def __repr__(self):
        return f"<CustomerTagAssignment(customer={self.customer_id}, tag={self.tag_id})>"


class BehaviorEvent(AuditMixin, Base):
    """Customer behavior events for tracking and analytics."""
    __tablename__ = "behavior_events"

    tenant_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    customer_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    
    # Event info
    event_type = Column(String(100), nullable=False, index=True)  # page_view/click/session_start/purchase/etc.
    event_name = Column(String(200), nullable=False)
    event_data = Column(JSON, default=dict)
    
    # Context
    session_id = Column(UUID(as_uuid=True), nullable=True, index=True)
    channel = Column(String(50), nullable=True)
    page_url = Column(String(1000), nullable=True)
    user_agent = Column(String(500), nullable=True)
    ip_address = Column(String(50), nullable=True)
    
    # Location
    country = Column(String(50), nullable=True)
    city = Column(String(100), nullable=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    
    def __repr__(self):
        return f"<BehaviorEvent(customer={self.customer_id}, type={self.event_type})>"


class CustomerNote(AuditMixin, Base):
    """Notes about customers (manual or AI-generated)."""
    __tablename__ = "customer_notes"

    tenant_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    customer_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    
    # Note content
    content = Column(Text, nullable=False)
    note_type = Column(String(50), default="manual")  # manual/ai/system
    
    # Visibility
    is_private = Column(Boolean, default=False)
    
    # Relations
    session_id = Column(UUID(as_uuid=True), nullable=True)
    ticket_id = Column(UUID(as_uuid=True), nullable=True)
    
    created_by = Column(UUID(as_uuid=True), nullable=True)
    
    def __repr__(self):
        return f"<CustomerNote(customer={self.customer_id}, type={self.note_type})>"
