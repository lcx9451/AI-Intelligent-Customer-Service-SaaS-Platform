"""渠道 Webhook API 路由。

端点：
- POST /channels/{id}/webhook - 渠道 Webhook 回调
"""

from typing import Optional
from fastapi import APIRouter, Depends, Request, Query
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel, Field

from app.db.session import get_db
from app.schemas.common import success_response, error_response
from app.core.errors import ErrorCode

router = APIRouter()


class WebhookPayload(BaseModel):
    message: str = Field(..., min_length=1)
    sender_id: Optional[str] = None
    channel_data: Optional[dict] = Field(default_factory=dict)


@router.post("/{channel_type}/webhook")
async def channel_webhook(
    channel_type: str,
    webhook_request: WebhookPayload,
    req: Request,
    db: AsyncSession = Depends(get_db),
):
    """Receive messages from third-party channel webhooks (WhatsApp, Facebook, etc.)."""
    channel_map = {
        "whatsapp": "WhatsApp",
        "facebook": "Facebook Messenger",
        "telegram": "Telegram",
        "email": "Email",
        "wechat": "WeChat",
        "line": "LINE",
        "instagram": "Instagram",
    }
    channel_name = channel_map.get(channel_type.lower(), channel_type)

    return success_response(
        data={
            "message": "Webhook received",
            "channel": channel_name,
            "sender_id": webhook_request.sender_id,
            "status": "processed",
        },
        request_id=req.state.request_id,
    )
