"""API 密钥 API 路由。

端点：
- POST /api-keys - 创建密钥
- GET /api-keys - 获取密钥列表
- DELETE /api-keys/{id} - 删除密钥
"""

from typing import Optional
from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.middleware.auth import get_current_user, require_role, CurrentUser
from app.models.user import UserRole
from app.schemas.common import success_response, error_response
from app.core.errors import ErrorCode, AppException
from app.services.api_key_service import api_key_service

router = APIRouter()


@router.get("", response_model=dict)
async def list_api_keys(
    req: Request,
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    current_user: CurrentUser = Depends(require_role([UserRole.ADMIN, UserRole.SUPER_ADMIN])),
    db: AsyncSession = Depends(get_db),
):
    items, total = await api_key_service.list_api_keys(
        db, str(current_user.tenant_id), page=page, limit=limit
    )
    return success_response(data={
        "items": items,
        "pagination": {"page": page, "limit": limit, "total": total, "has_next": (page * limit) < total, "has_prev": page > 1},
    }, request_id=req.state.request_id)


@router.post("", response_model=dict)
async def create_api_key(
    req: Request,
    name: str = Query(..., min_length=1, max_length=255),
    tier: str = Query("free", pattern="^(free|pro|enterprise)$"),
    current_user: CurrentUser = Depends(require_role([UserRole.ADMIN, UserRole.SUPER_ADMIN])),
    db: AsyncSession = Depends(get_db),
):
    result = await api_key_service.create_api_key(
        db, name=name, tier=tier,
        tenant_id=str(current_user.tenant_id),
        created_by=str(current_user.user_id),
    )
    return success_response(data=result, message="API key created", request_id=req.state.request_id)


@router.delete("/{key_id}", response_model=dict)
async def delete_api_key(
    key_id: str,
    req: Request,
    current_user: CurrentUser = Depends(require_role([UserRole.ADMIN, UserRole.SUPER_ADMIN])),
    db: AsyncSession = Depends(get_db),
):
    deleted = await api_key_service.delete_api_key(db, key_id, str(current_user.tenant_id))
    if not deleted:
        return error_response(code=ErrorCode.RESOURCE_NOT_FOUND, message=f"API key not found: {key_id}", request_id=req.state.request_id)
    return success_response(data=None, message="API key deleted", request_id=req.state.request_id)


@router.get("/usage", response_model=dict)
async def get_api_usage(
    req: Request,
    key_id: Optional[str] = Query(None),
    time_range: str = Query("today"),
    current_user: CurrentUser = Depends(require_role([UserRole.ADMIN, UserRole.SUPER_ADMIN])),
    db: AsyncSession = Depends(get_db),
):
    usage = await api_key_service.get_usage(
        db, str(current_user.tenant_id), key_id=key_id, time_range=time_range
    )
    return success_response(data=usage, request_id=req.state.request_id)
