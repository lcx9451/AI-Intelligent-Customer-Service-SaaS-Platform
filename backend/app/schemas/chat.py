"""Chat schemas for AI customer service conversation."""

from typing import Optional, List
from pydantic import BaseModel, Field


class ChatMessageRequest(BaseModel):
    """User message to send to AI chat."""
    session_id: Optional[str] = Field(None, description="Existing session ID, null for new session")
    content: str = Field(..., min_length=1, max_length=5000, description="User message content")
    language: Optional[str] = Field("zh-CN", description="User language")
    channel: Optional[str] = Field("website", description="Channel: website/whatsapp/email etc")


class ChatMessageResponse(BaseModel):
    """AI chat response."""
    session_id: str = Field(..., description="Session ID")
    message_id: str = Field(..., description="User message ID")
    reply: str = Field(..., description="AI reply content")
    reply_id: str = Field(..., description="AI reply message ID")
    intent: Optional[str] = Field(None, description="Detected intent")
    confidence: int = Field(0, description="AI confidence score 0-100")
    sentiment: Optional[str] = Field(None, description="User sentiment")
    needs_human: bool = Field(False, description="Whether human agent is needed")
    sources: List[str] = Field(default_factory=list, description="Knowledge base sources used")
    model_used: str = Field("", description="AI model used")


class ChatSessionCreateResponse(BaseModel):
    """Response when creating a new chat session."""
    session_id: str
    status: str
    mode: str
    language: str


class ChatHistoryItem(BaseModel):
    """Chat history message item."""
    id: str
    sender_type: str
    content: str
    intent: Optional[str]
    confidence: Optional[int]
    sentiment: Optional[str]
    created_at: str
    metadata: Optional[dict]


class ChatHistoryResponse(BaseModel):
    """Chat history response."""
    session_id: str
    messages: List[ChatHistoryItem]
    total: int
