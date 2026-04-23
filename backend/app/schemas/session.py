"""会话 Schema 定义。

定义：
- SessionCreate：创建会话请求
- SessionResponse：会话响应
- SessionListResponse：会话列表响应
"""

from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field


class ChannelEnum(str, Enum):
    website = "website"
    whatsapp = "whatsapp"
    facebook = "facebook"
    email = "email"
    app = "app"
    wechat = "wechat"


class SessionStatusEnum(str, Enum):
    active = "active"
    waiting = "waiting"
    closed = "closed"
    transferred = "transferred"


class CreateSessionRequest(BaseModel):
    """Create session request body."""
    customer_id: str = Field(..., min_length=1, max_length=255, description="Customer identifier")
    language: Optional[str] = Field(None, pattern=r"^[a-z]{2}$", description="ISO 639-1 language code")
    channel: ChannelEnum = Field(..., description="Communication channel")


class SessionResponse(BaseModel):
    """Session detail response."""
    id: str
    customer_id: str
    status: str
    language: Optional[str] = None
    channel: Optional[str] = None
    ai_confidence: Optional[int] = None
    sentiment: Optional[str] = None
    context_summary: Optional[str] = None
    created_at: str
    updated_at: str


class UpdateSessionStatusRequest(BaseModel):
    """Update session status request body."""
    status: SessionStatusEnum = Field(..., description="New session status")


class ListSessionsResponse(BaseModel):
    """Paginated session list response."""
    items: list[SessionResponse]
    pagination: dict
