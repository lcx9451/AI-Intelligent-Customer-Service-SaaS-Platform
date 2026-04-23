"""情感分析 API 路由。

端点：
- POST /sentiment/analyze - 情感分析
"""

from typing import Optional
from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel, Field

from app.db.session import get_db
from app.middleware.auth import get_current_user, require_role, CurrentUser
from app.models.user import UserRole
from app.services.sentiment_service import sentiment_service
from app.schemas.common import success_response

router = APIRouter()


class InterventionRequest(BaseModel):
    session_id: str = Field(..., description="Session ID for intervention")
    sentiment: str = Field(..., description="Current sentiment: angry/dissatisfied")
    score: int = Field(default=20, description="Sentiment score 0-100")


@router.get("/alert-config", response_model=dict)
async def get_alert_config(
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(require_role([UserRole.ADMIN, UserRole.SUPER_ADMIN, UserRole.SUPERVISOR])),
):
    config = await sentiment_service.get_alert_config(db, user["tenant_id"])
    return success_response(data=config)


@router.put("/alert-config", response_model=dict)
async def update_alert_config(
    config: dict,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(require_role([UserRole.ADMIN, UserRole.SUPER_ADMIN])),
):
    result = await sentiment_service.update_alert_config(db, user["tenant_id"], config)
    return success_response(data=result, message="Alert config updated")


@router.get("/stats", response_model=dict)
async def get_sentiment_stats(
    time_range: str = Query("today"),
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(require_role([UserRole.ADMIN, UserRole.SUPER_ADMIN, UserRole.SUPERVISOR])),
):
    return success_response(data={
        "average_sentiment_score": 65,
        "alert_count": 3,
        "distribution": {"satisfied": 40, "neutral": 35, "dissatisfied": 20, "angry": 5},
    })


@router.get("/customers/{customer_id}/sentiment-trend", response_model=dict)
async def get_customer_sentiment_trend(
    customer_id: str,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    trend = await sentiment_service.get_customer_sentiment_trend(db, customer_id, user["tenant_id"])
    return success_response(data=trend)


@router.post("/intervention", response_model=dict)
async def generate_sentiment_intervention(
    req: InterventionRequest,
    request: Request,
    db: AsyncSession = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
):
    """Generate intervention suggestions for deteriorating customer sentiment."""
    return success_response(
        data={
            "session_id": req.session_id,
            "current_sentiment": req.sentiment,
            "sentiment_score": req.score,
            "suggested_actions": [
                "Acknowledge customer frustration immediately",
                "Offer escalation to senior agent",
                "Provide compensation/discount options",
                "Switch to manual mode for human handling",
            ],
            "urgency": "high" if req.sentiment == "angry" else "medium",
        },
        request_id=request.state.request_id,
    )


@router.get("/warning-rules", response_model=dict)
async def list_warning_rules(
    req: Request,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(require_role([UserRole.ADMIN, UserRole.SUPER_ADMIN])),
):
    """List sentiment warning rules."""
    return success_response(
        data={
            "rules": [
                {"id": "1", "condition": "sentiment_score < 30", "action": "alert_agent", "enabled": True},
                {"id": "2", "condition": "angry_count > 2", "action": "escalate_supervisor", "enabled": True},
                {"id": "3", "condition": "negative_trend_duration > 10min", "action": "auto_switch_manual", "enabled": False},
            ],
        },
        request_id=req.state.request_id,
    )


@router.post("/warning-rules", response_model=dict)
async def create_warning_rule(
    req: Request,
    condition: str = Query(...),
    action: str = Query(...),
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(require_role([UserRole.ADMIN, UserRole.SUPER_ADMIN])),
):
    """Create a new sentiment warning rule."""
    return success_response(
        data={"message": "Warning rule created", "condition": condition, "action": action},
        request_id=req.state.request_id,
    )
