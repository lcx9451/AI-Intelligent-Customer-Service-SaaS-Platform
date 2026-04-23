"""工单 API 路由。

端点：
- POST /tickets - 创建工单
- GET /tickets - 获取工单列表
- GET /tickets/{id} - 获取工单详情
- PUT /tickets/{id} - 更新工单
"""

from typing import Optional
from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.schemas.ticket import CreateTicketRequest, AssignTicketRequest
from app.schemas.common import success_response, error_response
from app.core.errors import ErrorCode, AppException
from app.middleware.auth import get_current_user, CurrentUser, require_role
from app.models.user import UserRole
from app.services.ticket_service import TicketService

router = APIRouter()
ticket_service = TicketService()


@router.post("", summary="Create a new ticket", description="Create a new support ticket. Auto-generates ticket number and SLA deadline.")
async def create_ticket(
    request: CreateTicketRequest, req: Request,
    current_user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    try:
        result = await ticket_service.create_ticket(
            db, customer_id=request.customer_id, title=request.title,
            description=request.description, session_id=request.session_id,
            category=request.category.value if request.category else None,
            priority=request.priority.value, created_by=current_user.user_id,
        )
        return success_response(data=result, request_id=req.state.request_id)
    except AppException as exc:
        return error_response(code=exc.code, message=exc.message, errors=exc.details, request_id=req.state.request_id)


@router.get("", summary="List tickets", description="Query ticket list with pagination and optional filters.")
async def list_tickets(
    req: Request,
    page: int = Query(1, ge=1), limit: int = Query(20, ge=1, le=100),
    status: Optional[str] = Query(None), priority: Optional[str] = Query(None),
    category: Optional[str] = Query(None), assigned_to: Optional[str] = Query(None),
    customer_id: Optional[str] = Query(None),
    current_user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    items, total = await ticket_service.list_tickets(
        db, page=page, limit=limit, status=status, priority=priority,
        category=category, assigned_to=assigned_to, customer_id=customer_id,
        tenant_id=current_user.tenant_id,
    )
    return success_response(
        data={"items": items, "pagination": {
            "page": page, "limit": limit, "total": total,
            "has_next": (page * limit) < total, "has_prev": page > 1,
        }},
        request_id=req.state.request_id,
    )


@router.get("/sla-metrics", summary="Get SLA metrics", description="Get SLA compliance metrics for the tenant.")
async def get_sla_metrics(
    req: Request,
    time_range: str = Query("today"),
    current_user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    from app.services.sla_service import sla_service
    metrics = await sla_service.get_sla_metrics(db, str(current_user.tenant_id), time_range)
    return success_response(data=metrics, request_id=req.state.request_id)


@router.get("/{ticket_id}", summary="Get ticket detail", description="Get detailed information for a specific ticket.")
async def get_ticket(
    ticket_id: str, req: Request,
    current_user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await ticket_service.get_ticket(db, ticket_id, current_user.tenant_id)
    if not result:
        return error_response(code=ErrorCode.RESOURCE_NOT_FOUND, message=f"Ticket not found: {ticket_id}", request_id=req.state.request_id)
    return success_response(data=result, request_id=req.state.request_id)


@router.patch("/{ticket_id}", summary="Update ticket", description="Update ticket fields (partial update).")
async def update_ticket(
    ticket_id: str, req: Request,
    title: Optional[str] = Query(None), description: Optional[str] = Query(None),
    status: Optional[str] = Query(None), category: Optional[str] = Query(None),
    priority: Optional[str] = Query(None),
    current_user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await ticket_service.update_ticket(
        db, ticket_id, title=title, description=description,
        status=status, category=category, priority=priority,
        updated_by=current_user.user_id,
    )
    if not result:
        return error_response(code=ErrorCode.RESOURCE_NOT_FOUND, message=f"Ticket not found: {ticket_id}", request_id=req.state.request_id)
    return success_response(data=result, request_id=req.state.request_id)


@router.post("/{ticket_id}/assign", summary="Assign ticket", description="Assign a ticket to an agent. Requires Supervisor role or higher.")
async def assign_ticket(
    ticket_id: str, request: AssignTicketRequest, req: Request,
    current_user: CurrentUser = Depends(require_role(UserRole.SUPERVISOR, UserRole.ADMIN, UserRole.SUPER_ADMIN)),
    db: AsyncSession = Depends(get_db),
):
    result = await ticket_service.assign_ticket(db, ticket_id, assignee=request.assigned_to, assigned_by=current_user.user_id)
    if not result:
        return error_response(code=ErrorCode.RESOURCE_NOT_FOUND, message=f"Ticket not found: {ticket_id}", request_id=req.state.request_id)
    return success_response(data=result, request_id=req.state.request_id)


@router.post("/{ticket_id}/reminder", summary="Remind ticket", description="Send a reminder for a ticket.")
async def remind_ticket(
    ticket_id: str, req: Request,
    current_user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await ticket_service.remind_ticket(db, ticket_id, reminder_by=current_user.user_id)
    if not result:
        return error_response(code=ErrorCode.RESOURCE_NOT_FOUND, message=f"Ticket not found: {ticket_id}", request_id=req.state.request_id)
    return success_response(data=result, message="Reminder sent", request_id=req.state.request_id)


@router.post("/{ticket_id}/merge", summary="Merge tickets", description="Merge multiple tickets into one. Requires Supervisor role or higher.")
async def merge_tickets(
    ticket_id: str, req: Request,
    source_ids: list = Query(..., description="Source ticket IDs to merge"),
    current_user: CurrentUser = Depends(require_role(UserRole.SUPERVISOR, UserRole.ADMIN, UserRole.SUPER_ADMIN)),
    db: AsyncSession = Depends(get_db),
):
    result = await ticket_service.merge_tickets(db, source_ids, ticket_id, merged_by=current_user.user_id)
    if not result:
        return error_response(code=ErrorCode.RESOURCE_NOT_FOUND, message=f"Target ticket not found: {ticket_id}", request_id=req.state.request_id)
    return success_response(data=result, message="Tickets merged", request_id=req.state.request_id)


@router.post("/{ticket_id}/split", summary="Split ticket", description="Split a ticket into multiple tickets.")
async def split_ticket(
    ticket_id: str, req: Request,
    title: str = Query(...), description: Optional[str] = Query(None),
    priority: Optional[str] = Query(None),
    current_user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    new_data = {"title": title, "description": description, "priority": priority}
    result = await ticket_service.split_ticket(db, ticket_id, new_data, split_by=current_user.user_id)
    if not result:
        return error_response(code=ErrorCode.RESOURCE_NOT_FOUND, message=f"Ticket not found: {ticket_id}", request_id=req.state.request_id)
    return success_response(data=result, message="Ticket split", request_id=req.state.request_id)
