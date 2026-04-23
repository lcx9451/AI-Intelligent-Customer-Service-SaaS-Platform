"""Ticket model for issue tracking and SLA management."""

from enum import Enum as PyEnum

from sqlalchemy import Column, String, Integer, DateTime, Index

from app.db.session import Base
from app.models.base import AuditMixin
from app.db.types import JSONB, DbEnum


class TicketPriority(str, PyEnum):
    P0 = "p0"
    P1 = "p1"
    P2 = "p2"
    P3 = "p3"


class TicketStatus(str, PyEnum):
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    WAITING_CUSTOMER = "waiting_customer"
    RESOLVED = "resolved"
    CLOSED = "closed"


class TicketCategory(str, PyEnum):
    LOGISTICS = "logistics"
    PRODUCT_QUALITY = "product_quality"
    RETURN_EXCHANGE = "return_exchange"
    TECHNICAL_SUPPORT = "technical_support"
    ACCOUNT = "account"
    COMPLAINT = "complaint"
    OTHER = "other"


class Ticket(AuditMixin, Base):
    __tablename__ = "tickets"

    ticket_number = Column(String(50), unique=True, nullable=False, index=True)
    session_id = Column(String(255), nullable=True, index=True)
    customer_id = Column(String(255), nullable=False, index=True)
    title = Column(String(500), nullable=False)
    description = Column(String, nullable=False)
    category = Column(DbEnum(TicketCategory, name="ticket_category_enum"), nullable=True)
    priority = Column(DbEnum(TicketPriority, name="ticket_priority_enum"), nullable=False, default=TicketPriority.P2.value, index=True)
    status = Column(DbEnum(TicketStatus, name="ticket_status_enum"), nullable=False, default=TicketStatus.OPEN.value, index=True)
    assigned_to = Column(String(255), nullable=True, index=True)
    ai_category_confidence = Column(Integer, nullable=True)
    sla_deadline = Column(DateTime(timezone=True), nullable=True, index=True)
    extra_data = Column("metadata", JSONB(), default={})

    __table_args__ = (
        Index("ix_tickets_status_priority", "status", "priority"),
    )
