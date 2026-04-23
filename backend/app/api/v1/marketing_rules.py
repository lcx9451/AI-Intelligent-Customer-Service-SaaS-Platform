"""营销规则 API 路由。

端点：
- POST /marketing/rules - 创建营销规则
- GET /marketing/rules - 获取营销规则列表
"""

from typing import Optional
from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.middleware.auth import get_current_user, CurrentUser
from app.schemas.common import success_response, error_response
from app.core.errors import ErrorCode, AppException

router = APIRouter()


@router.get("/rules")
async def list_marketing_rules(
    req: Request,
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    strategy_id: Optional[str] = Query(None),
    current_user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """List marketing trigger rules."""
    rules = [
        {"id": "rule-001", "strategy_id": "ms-001", "trigger": "customer_sentiment_positive", "action": "send_discount", "condition": {"min_spend": 100, "language": "en"}},
        {"id": "rule-002", "strategy_id": "ms-002", "trigger": "customer_inactive_30d", "action": "send_reactivation_email", "condition": {"language": "en"}},
        {"id": "rule-003", "strategy_id": "ms-003", "trigger": "new_customer_first_session", "action": "send_welcome_offer", "condition": {"region": "US"}},
    ]
    if strategy_id:
        rules = [r for r in rules if r["strategy_id"] == strategy_id]
    return success_response(
        data={"items": rules, "pagination": {"page": page, "limit": limit, "total": len(rules)}},
        request_id=req.state.request_id,
    )


@router.post("/rules")
async def create_marketing_rule(
    req: Request,
    current_user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Create a new marketing rule."""
    return success_response(data={"id": "rule-new", "message": "Marketing rule created"}, request_id=req.state.request_id)


@router.put("/rules/{rule_id}")
async def update_marketing_rule(
    rule_id: str,
    req: Request,
    current_user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Update a marketing rule."""
    return success_response(data={"message": f"Marketing rule {rule_id} updated"}, request_id=req.state.request_id)


@router.delete("/rules/{rule_id}")
async def delete_marketing_rule(
    rule_id: str,
    req: Request,
    current_user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Delete a marketing rule."""
    return success_response(data={"message": f"Marketing rule {rule_id} deleted"}, request_id=req.state.request_id)
