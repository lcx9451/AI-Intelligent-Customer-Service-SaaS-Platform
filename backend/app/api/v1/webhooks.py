"""Webhook API 路由。

端点：
- POST /webhooks - 创建 Webhook
- GET /webhooks - 获取 Webhook 列表
- DELETE /webhooks/{id} - 删除 Webhook
"""

from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.middleware.auth import get_current_user, require_role
from app.models.user import UserRole
from app.schemas.common import success_response

router = APIRouter()


@router.get("", response_model=dict)
async def list_webhooks(
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(require_role([UserRole.ADMIN, UserRole.SUPER_ADMIN])),
):
    return success_response(data={"items": [], "total": 0})


@router.post("", response_model=dict)
async def create_webhook(
    url: str = Query(...),
    events: Optional[list[str]] = Query(None),
    secret: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(require_role([UserRole.ADMIN, UserRole.SUPER_ADMIN])),
):
    return success_response(
        data={"id": "", "url": url, "events": events or [], "is_active": True},
        message="Webhook created",
    )


@router.put("/{webhook_id}", response_model=dict)
async def update_webhook(
    webhook_id: str,
    url: Optional[str] = Query(None),
    events: Optional[list[str]] = Query(None),
    is_active: Optional[bool] = Query(None),
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(require_role([UserRole.ADMIN, UserRole.SUPER_ADMIN])),
):
    return success_response(data={"id": webhook_id, "url": url, "events": events, "is_active": is_active}, message="Webhook updated")


@router.delete("/{webhook_id}", response_model=dict)
async def delete_webhook(
    webhook_id: str,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(require_role([UserRole.ADMIN, UserRole.SUPER_ADMIN])),
):
    return success_response(data=None, message="Webhook deleted")
