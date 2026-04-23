"""消息 Schema 定义。

定义：
- MessageCreate：创建消息请求
- MessageResponse：消息响应
"""

from pydantic import BaseModel, Field
from typing import Optional


class SendMessageRequest(BaseModel):
    content: str = Field(..., min_length=1, max_length=10000, description="Message content")
    sender_type: str = Field(..., description="Sender type: user/agent/ai/system")
    language: Optional[str] = Field(default="en", description="Message language code")


class MessageResponse(BaseModel):
    id: str
    session_id: str
    sender_type: str
    content: str
    language: Optional[str] = None
    ai_intent: Optional[str] = None
    ai_confidence: Optional[int] = None
    sentiment: Optional[str] = None
    created_at: str
