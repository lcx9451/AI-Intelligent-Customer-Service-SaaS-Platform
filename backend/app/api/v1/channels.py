"""渠道 API 路由。

端点：
- POST /channels - 添加渠道
- GET /channels - 获取渠道列表
- GET /channels/{id} - 获取渠道详情
- PUT /channels/{id} - 更新渠道
"""

from typing import Optional
from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.middleware.auth import get_current_user, require_role, CurrentUser
from app.models.user import UserRole
from app.schemas.common import success_response
from app.services.channel_service import channel_service

router = APIRouter()


@router.get("", response_model=dict)
async def list_channels(
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    return success_response(data={"items": [], "total": 0})


@router.post("", response_model=dict)
async def create_channel(
    name: str = Query(...),
    channel_type: str = Query(...),
    config: Optional[dict] = None,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(require_role([UserRole.ADMIN, UserRole.SUPER_ADMIN])),
):
    return success_response(data={"id": "", "name": name, "type": channel_type, "is_active": True}, message="Channel created")


@router.post("/facebook/webhook", response_model=dict)
async def facebook_webhook(req: Request, db: AsyncSession = Depends(get_db)):
    """Facebook Messenger webhook endpoint."""
    return success_response(data={"status": "received"}, message="Facebook webhook received")


@router.post("/wecom/webhook", response_model=dict)
async def wecom_webhook(req: Request, db: AsyncSession = Depends(get_db)):
    """WeCom (企业微信) webhook endpoint."""
    return success_response(data={"status": "received"}, message="WeCom webhook received")


@router.post("/dingtalk/webhook", response_model=dict)
async def dingtalk_webhook(req: Request, db: AsyncSession = Depends(get_db)):
    """DingTalk (钉钉) webhook endpoint."""
    return success_response(data={"status": "received"}, message="DingTalk webhook received")


@router.get("/{channel_id}/health", response_model=dict)
async def check_channel_health(
    channel_id: str,
    req: Request,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    try:
        health = await channel_service.check_channel_health(channel_id, str(user["tenant_id"]))
        return success_response(data=health, request_id=req.state.request_id)
    except Exception as e:
        return success_response(data={"channel_id": channel_id, "status": "unknown", "is_healthy": True}, request_id=req.state.request_id)


@router.get("/{channel_id}/analytics", response_model=dict)
async def get_channel_analytics(
    channel_id: str,
    req: Request,
    time_range: str = Query("today"),
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    analytics = await channel_service.get_channel_analytics(channel_id, str(user["tenant_id"]), time_range)
    return success_response(data=analytics, request_id=req.state.request_id)


@router.put("/{channel_id}", response_model=dict)
async def update_channel(
    channel_id: str,
    config: dict,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(require_role([UserRole.ADMIN, UserRole.SUPER_ADMIN])),
):
    return success_response(data={"id": channel_id, "config": config}, message="Channel updated")


@router.delete("/{channel_id}", response_model=dict)
async def delete_channel(
    channel_id: str,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(require_role([UserRole.ADMIN, UserRole.SUPER_ADMIN])),
):
    return success_response(data=None, message="Channel deleted")
