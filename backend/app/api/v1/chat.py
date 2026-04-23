"""AI Chat API routes for customer service conversation."""

import json
from typing import Optional

from fastapi import APIRouter, Depends, Query, Request
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.schemas.chat import ChatMessageRequest, ChatMessageResponse
from app.schemas.common import success_response, error_response
from app.core.errors import ErrorCode, AppException
from app.middleware.auth import get_current_user, CurrentUser
from app.services.chat_service import chat_service

router = APIRouter()
from app.core.logging import get_logger
logger = get_logger()


@router.post("", response_model=dict)
async def chat(
    request: ChatMessageRequest,
    req: Request,
    db: AsyncSession = Depends(get_db),
    current_user: Optional[CurrentUser] = Depends(get_current_user),
):
    """Send a message to AI customer service and get a reply.

    Complete dialog flow:
    1. Create or get session
    2. Save user message
    3. Analyze sentiment
    4. Recognize intent
    5. Search knowledge base (RAG)
    6. Generate AI reply
    7. Check confidence for human transfer
    8. Save AI reply
    9. Return response
    """
    try:
        tenant_id = str(current_user.tenant_id) if current_user and current_user.tenant_id else "00000000-0000-0000-0000-000000000000"

        result = await chat_service.chat_with_transaction(
            db,
            content=request.content,
            session_id=request.session_id,
            language=request.language or "zh-CN",
            channel=request.channel or "website",
            tenant_id=tenant_id,
        )

        return success_response(
            data=ChatMessageResponse(
                session_id=result.session_id,
                message_id=result.message_id,
                reply=result.reply,
                reply_id=result.reply_id,
                intent=result.intent,
                confidence=result.confidence,
                sentiment=result.sentiment,
                needs_human=result.needs_human,
                sources=result.sources,
                model_used=result.model_used,
            ).model_dump(),
            request_id=req.state.request_id,
        )
    except AppException as exc:
        return error_response(code=exc.code, message=exc.message, request_id=req.state.request_id)
    except Exception as exc:
        logger.exception("Chat error")
        return error_response(code=ErrorCode.INTERNAL_SERVER_ERROR, message="Internal server error", request_id=req.state.request_id)


@router.post("/stream")
async def chat_stream(
    request: ChatMessageRequest,
    req: Request,
    db: AsyncSession = Depends(get_db),
    current_user: Optional[CurrentUser] = Depends(get_current_user),
):
    """Send a message to AI with Server-Sent Events streaming."""
    async def event_generator():
        try:
            tenant_id = str(current_user.tenant_id) if current_user and current_user.tenant_id else "00000000-0000-0000-0000-000000000000"

            async for event in chat_service.stream_chat_with_commit(
                db,
                content=request.content,
                session_id=request.session_id,
                language=request.language or "zh-CN",
                channel=request.channel or "website",
                tenant_id=tenant_id,
            ):
                yield f"event: {event['event']}\ndata: {json.dumps(event['data'], ensure_ascii=False)}\n\n"

        except Exception as exc:
            logger.exception("Stream chat error")
            error_data = json.dumps({"error": "Stream error", "message": str(exc)}, ensure_ascii=False)
            yield f"event: error\ndata: {error_data}\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


@router.get("/{session_id}/history")
async def get_chat_history(
    session_id: str,
    req: Request,
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
    current_user: Optional[CurrentUser] = Depends(get_current_user),
):
    """Get chat message history for a session."""
    try:
        result = await chat_service.get_chat_history(
            db, session_id=session_id, limit=limit, offset=offset,
        )
        return success_response(data=result, request_id=req.state.request_id)
    except Exception as exc:
        logger.exception("Chat history error")
        return error_response(code=ErrorCode.INTERNAL_SERVER_ERROR, message="Internal server error", request_id=req.state.request_id)
