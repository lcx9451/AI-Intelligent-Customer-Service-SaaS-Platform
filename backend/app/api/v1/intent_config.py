"""意图配置 API 路由。

端点：
- POST /intent-config - 创建意图配置
- GET /intent-config - 获取意图配置列表
"""

from typing import Optional
from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.middleware.auth import get_current_user, CurrentUser
from app.schemas.common import success_response

router = APIRouter()


@router.get("/config")
async def get_intent_config(
    req: Request,
    current_user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get intent recognition configuration."""
    return success_response(
        data={
            "model_routing": {
                "primary_model": "gpt-4o",
                "fallback_models": ["gpt-4o-mini", "claude-3-haiku"],
                "confidence_threshold": 85,
            },
            "intent_categories": [
                {"id": "consultation", "name": "Consultation", "description": "General questions about products/services"},
                {"id": "complaint", "name": "Complaint", "description": "Customer complaints and issues"},
                {"id": "support", "name": "Technical Support", "description": "Technical assistance requests"},
                {"id": "sales", "name": "Sales Inquiry", "description": "Sales and pricing questions"},
                {"id": "feedback", "name": "Feedback", "description": "Product feedback and suggestions"},
            ],
            "language_detection": {
                "enabled": True,
                "supported_languages": ["en", "zh", "ja", "ko", "es", "fr", "de", "ar"],
            },
        },
        request_id=req.state.request_id,
    )


@router.put("/config")
async def update_intent_config(
    req: Request,
    current_user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Update intent recognition configuration."""
    return success_response(
        data={"message": "Intent configuration updated"},
        request_id=req.state.request_id,
    )
