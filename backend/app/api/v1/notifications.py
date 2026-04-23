"""Notification API routes for multi-channel alerts and messaging."""

from typing import Optional
from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.middleware.auth import get_current_user, CurrentUser
from app.services.notification_service import notification_service
from app.models.notification import NotificationChannel, NotificationPriority
from app.schemas.common import success_response

router = APIRouter()


@router.post("/send", response_model=dict)
async def send_notification(
    req: Request,
    title: str = Query(...),
    content: str = Query(...),
    channel: str = Query("in_app"),
    recipient: str = Query(...),
    priority: str = Query("medium"),
    db: AsyncSession = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
):
    """Send a notification through specified channel."""
    try:
        ch = NotificationChannel(channel)
    except ValueError:
        ch = NotificationChannel.IN_APP
    
    try:
        pri = NotificationPriority(priority)
    except ValueError:
        pri = NotificationPriority.MEDIUM
    
    result = await notification_service.send_notification(
        tenant_id=str(user.tenant_id) if user.tenant_id else "00000000-0000-0000-0000-000000000000",
        title=title,
        content=content,
        channel=ch,
        recipient=recipient,
        priority=pri,
        db=db,
    )
    return success_response(data=result, request_id=req.state.request_id)


@router.post("/send-batch", response_model=dict)
async def send_batch_notification(
    req: Request,
    title: str = Query(...),
    content: str = Query(...),
    channel: str = Query("in_app"),
    recipients: str = Query(...),
    priority: str = Query("medium"),
    db: AsyncSession = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
):
    """Send notification to multiple recipients."""
    try:
        ch = NotificationChannel(channel)
    except ValueError:
        ch = NotificationChannel.IN_APP
    
    try:
        pri = NotificationPriority(priority)
    except ValueError:
        pri = NotificationPriority.MEDIUM
    
    recipient_list = [r.strip() for r in recipients.split(",")]
    
    result = await notification_service.send_batch(
        tenant_id=str(user.tenant_id) if user.tenant_id else "00000000-0000-0000-0000-000000000000",
        title=title,
        content=content,
        channel=ch,
        recipients=recipient_list,
        priority=pri,
        db=db,
    )
    return success_response(data=result, request_id=req.state.request_id)


@router.post("/trigger-rule", response_model=dict)
async def trigger_rule(
    req: Request,
    event_type: str = Query(...),
    db: AsyncSession = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
):
    """Trigger notification rules based on event."""
    result = await notification_service.trigger_rule(
        tenant_id=str(user.tenant_id) if user.tenant_id else "00000000-0000-0000-0000-000000000000",
        event_type=event_type,
        event_data={},
        db=db,
    )
    return success_response(data=result, request_id=req.state.request_id)


@router.post("/rules", response_model=dict)
async def create_rule(
    req: Request,
    name: str = Query(...),
    event_type: str = Query(...),
    channels: str = Query("in_app"),
    recipients: str = Query(...),
    cooldown_seconds: int = Query(300),
    max_per_hour: int = Query(10),
    db: AsyncSession = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
):
    """Create a notification rule."""
    result = await notification_service.create_rule(
        tenant_id=str(user.tenant_id) if user.tenant_id else "00000000-0000-0000-0000-000000000000",
        name=name,
        event_type=event_type,
        channels=[c.strip() for c in channels.split(",")],
        recipients=[r.strip() for r in recipients.split(",")],
        cooldown_seconds=cooldown_seconds,
        max_per_hour=max_per_hour,
        db=db,
    )
    return success_response(data=result, request_id=req.state.request_id)


@router.get("/rules", response_model=dict)
async def list_rules(
    req: Request,
    db: AsyncSession = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
):
    """List all notification rules."""
    result = await notification_service.list_rules(
        tenant_id=str(user.tenant_id) if user.tenant_id else "00000000-0000-0000-0000-000000000000",
        db=db,
    )
    return success_response(data={"items": result, "total": len(result)}, request_id=req.state.request_id)


@router.post("/templates", response_model=dict)
async def create_template(
    req: Request,
    name: str = Query(...),
    event_type: Optional[str] = Query(None),
    email_subject: Optional[str] = Query(None),
    email_body: Optional[str] = Query(None),
    sms_body: Optional[str] = Query(None),
    push_title: Optional[str] = Query(None),
    push_body: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
):
    """Create a notification template."""
    result = await notification_service.create_template(
        tenant_id=str(user.tenant_id) if user.tenant_id else "00000000-0000-0000-0000-000000000000",
        name=name,
        event_type=event_type,
        email_subject=email_subject,
        email_body=email_body,
        sms_body=sms_body,
        push_title=push_title,
        push_body=push_body,
        db=db,
    )
    return success_response(data=result, request_id=req.state.request_id)


@router.get("/templates", response_model=dict)
async def list_templates(
    req: Request,
    db: AsyncSession = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
):
    """List all notification templates."""
    result = await notification_service.list_templates(
        tenant_id=str(user.tenant_id) if user.tenant_id else "00000000-0000-0000-0000-000000000000",
        db=db,
    )
    return success_response(data={"items": result, "total": len(result)}, request_id=req.state.request_id)


@router.get("/list", response_model=dict)
async def list_notifications(
    req: Request,
    status: Optional[str] = Query(None),
    channel: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
):
    """Get notification list."""
    result = await notification_service.get_notifications(
        tenant_id=str(user.tenant_id) if user.tenant_id else "00000000-0000-0000-0000-000000000000",
        user_id=str(user.user_id) if user.user_id else None,
        status=status,
        channel=channel,
        page=page,
        limit=limit,
        db=db,
    )
    return success_response(data=result, request_id=req.state.request_id)


@router.get("/stats", response_model=dict)
async def get_stats(
    req: Request,
    days: int = Query(30, ge=1, le=365),
    db: AsyncSession = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
):
    """Get notification statistics."""
    result = await notification_service.get_stats(
        tenant_id=str(user.tenant_id) if user.tenant_id else "00000000-0000-0000-0000-000000000000",
        days=days,
        db=db,
    )
    return success_response(data=result, request_id=req.state.request_id)
