"""客户 API 路由。

端点：
- POST /customers - 创建客户
- GET /customers - 获取客户列表
- GET /customers/{id} - 获取客户详情
- PUT /customers/{id} - 更新客户
"""

from typing import Optional
from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.middleware.auth import get_current_user, CurrentUser
from app.schemas.customer import CustomerProfileResponse, CustomerTagUpdate, CustomerBehaviorResponse
from app.services.customer_service import customer_service
from app.schemas.common import success_response

router = APIRouter()


@router.get("/{customer_id}/profile", response_model=dict)
async def get_customer_profile(
    customer_id: str,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    customer = await customer_service.get_profile(db, customer_id, user["tenant_id"])
    if not customer:
        return success_response(data=None)
    return success_response(data={
        "id": str(customer.id),
        "external_id": customer.external_id,
        "language": customer.language,
        "region": customer.region,
        "value_tier": customer.value_tier,
        "profile": customer.profile,
        "tags": customer.tags or [],
        "sentiment_trend": customer.sentiment_trend or {},
    })


@router.post("/{customer_id}/profile/generate", response_model=dict)
async def generate_customer_profile(
    customer_id: str,
    req: Request,
    session_history: Optional[list] = None,
    db: AsyncSession = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
):
    """Generate customer profile using AI based on session history."""
    history = session_history or []
    customer = await customer_service.generate_profile(
        db, customer_id, str(user.tenant_id), history
    )
    return success_response(
        data={
            "id": str(customer.id),
            "profile": customer.profile,
            "tags": customer.tags or [],
        },
        message="Profile generated",
        request_id=req.state.request_id,
    )


@router.patch("/{customer_id}/tags", response_model=dict)
async def update_customer_tags(
    customer_id: str,
    req: CustomerTagUpdate,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    customer = await customer_service.update_tags(db, customer_id, user["tenant_id"], req.tags)
    return success_response(data={"id": str(customer.id), "tags": customer.tags})


@router.get("/{customer_id}/behavior", response_model=dict)
async def get_customer_behavior(
    customer_id: str,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    behavior = await customer_service.get_behavior(db, customer_id, user["tenant_id"])
    return success_response(data=behavior)
