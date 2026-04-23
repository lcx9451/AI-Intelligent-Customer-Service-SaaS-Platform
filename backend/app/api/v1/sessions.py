"""会话 API 路由。

端点：
- POST /sessions - 创建会话
- GET /sessions - 获取会话列表
- GET /sessions/{id} - 获取会话详情
- PUT /sessions/{id} - 更新会话
- POST /sessions/{id}/close - 关闭会话
"""

from typing import Optional
from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.schemas.session import CreateSessionRequest, UpdateSessionStatusRequest
from app.schemas.common import success_response, error_response
from app.core.errors import ErrorCode, AppException
from app.middleware.auth import get_current_user, CurrentUser
from app.services.session_service import SessionService

router = APIRouter()
session_service = SessionService()


@router.post("", summary="Create a new session", description="Create a new customer service session. Requires Agent role or higher.")
async def create_session(
    request: CreateSessionRequest, req: Request,
    current_user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    try:
        result = await session_service.create_session(
            db, customer_id=request.customer_id, channel=request.channel.value,
            language=request.language, created_by=current_user.user_id,
            tenant_id=current_user.tenant_id,
        )
        return success_response(data=result, request_id=req.state.request_id)
    except AppException as exc:
        return error_response(code=exc.code, message=exc.message, errors=exc.details, request_id=req.state.request_id)


@router.get("", summary="List sessions", description="Query session list with pagination and optional filters.")
async def list_sessions(
    req: Request,
    page: int = Query(1, ge=1), limit: int = Query(20, ge=1, le=100),
    status: Optional[str] = Query(None), customer_id: Optional[str] = Query(None),
    channel: Optional[str] = Query(None),
    current_user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    items, total = await session_service.list_sessions(
        db, page=page, limit=limit, status=status,
        customer_id=customer_id, channel=channel, tenant_id=current_user.tenant_id,
    )
    return success_response(
        data={"items": items, "pagination": {
            "page": page, "limit": limit, "total": total,
            "has_next": (page * limit) < total, "has_prev": page > 1,
        }},
        request_id=req.state.request_id,
    )


@router.get("/{session_id}", summary="Get session detail", description="Get detailed information for a specific session.")
async def get_session(
    session_id: str, req: Request,
    current_user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await session_service.get_session(db, session_id, current_user.tenant_id)
    if not result:
        return error_response(code=ErrorCode.RESOURCE_NOT_FOUND, message=f"Session not found: {session_id}", request_id=req.state.request_id)
    return success_response(data=result, request_id=req.state.request_id)


@router.patch("/{session_id}/status", summary="Update session status", description="Update the status of a session.")
async def update_session_status(
    session_id: str, request: UpdateSessionStatusRequest, req: Request,
    current_user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await session_service.update_status(db, session_id, new_status=request.status.value, updated_by=current_user.user_id)
    if not result:
        return error_response(code=ErrorCode.RESOURCE_NOT_FOUND, message=f"Session not found: {session_id}", request_id=req.state.request_id)
    return success_response(data=result, request_id=req.state.request_id)
