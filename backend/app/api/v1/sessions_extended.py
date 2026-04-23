"""会话扩展 API 路由。

端点：
- POST /sessions/{id}/transfer - 转接会话
- POST /sessions/{id}/assign - 分配会话
"""

from typing import Optional
from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.db.session import get_db
from app.schemas.message import SendMessageRequest
from app.schemas.common import success_response, error_response
from app.core.errors import ErrorCode, AppException
from app.middleware.auth import get_current_user, CurrentUser
from app.services.message_service import message_service
from app.services.session_service import session_service
from app.models.session import Session, SessionMode

router = APIRouter()


@router.post("/{session_id}/messages")
async def send_message(
    session_id: str,
    request: SendMessageRequest,
    req: Request,
    current_user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Send a message to a session (supports user/agent/ai/system)."""
    try:
        result = await message_service.send_message(
            db,
            session_id=session_id,
            content=request.content,
            sender_type=request.sender_type,
            language=request.language,
            tenant_id=str(current_user.tenant_id),
        )
        return success_response(data=result, request_id=req.state.request_id)
    except AppException as exc:
        return error_response(code=exc.code, message=exc.message, request_id=req.state.request_id)


@router.get("/{session_id}/messages")
async def get_session_messages(
    session_id: str,
    req: Request,
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    current_user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get message history for a session with pagination."""
    messages = await message_service.get_session_messages(
        db,
        session_id=session_id,
        limit=limit,
        offset=offset,
    )
    return success_response(data={"messages": messages}, request_id=req.state.request_id)


@router.patch("/{session_id}/mode")
async def update_session_mode(
    session_id: str,
    req: Request,
    mode: str = Query(..., description="ai_auto/ai_assist/manual"),
    current_user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Switch session mode: ai_auto / ai_assist / manual."""
    try:
        if mode not in ["ai_auto", "ai_assist", "manual"]:
            raise AppException(ErrorCode.INVALID_PARAMETER, f"Invalid mode: {mode}")
        
        stmt = await db.execute(
            select(Session).where(Session.id == session_id, Session.is_deleted == False)
        )
        session = stmt.scalar_one_or_none()
        if not session:
            return error_response(code=ErrorCode.RESOURCE_NOT_FOUND, message="Session not found", request_id=req.state.request_id)
        
        session.mode = mode
        await db.flush()
        
        return success_response(
            data={"session_id": session_id, "mode": mode},
            request_id=req.state.request_id,
        )
    except AppException as exc:
        return error_response(code=exc.code, message=exc.message, request_id=req.state.request_id)


@router.post("/{session_id}/takeover")
async def take_over_session(
    session_id: str,
    req: Request,
    current_user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Human agent takes over an AI-managed session."""
    try:
        stmt = await db.execute(
            select(Session).where(Session.id == session_id, Session.is_deleted == False)
        )
        session = stmt.scalar_one_or_none()
        if not session:
            return error_response(code=ErrorCode.RESOURCE_NOT_FOUND, message="Session not found", request_id=req.state.request_id)
        
        session.mode = "manual"
        session.status = "active"
        await db.flush()
        
        return success_response(
            data={
                "session_id": session_id,
                "mode": "manual",
                "taken_over_by": str(current_user.user_id),
            },
            request_id=req.state.request_id,
        )
    except AppException as exc:
        return error_response(code=exc.code, message=exc.message, request_id=req.state.request_id)
