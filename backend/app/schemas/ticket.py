"""工单 Schema 定义。

定义：
- TicketCreate：创建工单请求
- TicketUpdate：更新工单请求
- TicketResponse：工单响应
"""

from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field


class TicketPriorityEnum(str, Enum):
    p0 = "p0"
    p1 = "p1"
    p2 = "p2"
    p3 = "p3"


class TicketStatusEnum(str, Enum):
    open = "open"
    in_progress = "in_progress"
    waiting_customer = "waiting_customer"
    resolved = "resolved"
    closed = "closed"


class TicketCategoryEnum(str, Enum):
    logistics = "logistics"
    product_quality = "product_quality"
    return_exchange = "return_exchange"
    technical_support = "technical_support"
    account = "account"
    complaint = "complaint"
    other = "other"


class CreateTicketRequest(BaseModel):
    """Create ticket request body."""
    customer_id: str = Field(..., min_length=1, max_length=255, description="Customer identifier")
    session_id: Optional[str] = Field(None, description="Related session ID")
    title: str = Field(..., min_length=1, max_length=500, description="Ticket title")
    description: str = Field(..., min_length=1, description="Ticket description")
    category: Optional[TicketCategoryEnum] = Field(None, description="Ticket category")
    priority: TicketPriorityEnum = Field(default=TicketPriorityEnum.p2, description="Ticket priority")


class AssignTicketRequest(BaseModel):
    """Assign ticket request body."""
    assigned_to: str = Field(..., min_length=1, description="Agent or team identifier")


class TicketResponse(BaseModel):
    """Ticket detail response."""
    id: str
    ticket_number: str
    session_id: Optional[str] = None
    customer_id: str
    title: str
    category: Optional[str] = None
    priority: str
    status: str
    assigned_to: Optional[str] = None
    ai_category_confidence: Optional[int] = None
    sla_deadline: Optional[str] = None
    created_at: str
    updated_at: str


class ListTicketsResponse(BaseModel):
    """Paginated ticket list response."""
    items: list[TicketResponse]
    pagination: dict
