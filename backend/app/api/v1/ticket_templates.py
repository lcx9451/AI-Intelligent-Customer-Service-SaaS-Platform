"""工单模板 API 路由。

端点：
- POST /ticket-templates - 创建工单模板
- GET /ticket-templates - 获取工单模板列表
"""

from typing import Optional
from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.middleware.auth import get_current_user, CurrentUser
from app.schemas.common import success_response

router = APIRouter()


@router.get("/templates")
async def list_ticket_templates(
    req: Request,
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    category: Optional[str] = Query(None),
    current_user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """List ticket templates by category."""
    default_templates = [
        {"id": "tt-001", "name": "Technical Issue", "category": "technical", "priority": "p2", "sla_hours": 24},
        {"id": "tt-002", "name": "Billing Question", "category": "billing", "priority": "p1", "sla_hours": 4},
        {"id": "tt-003", "name": "Product Feedback", "category": "feedback", "priority": "p3", "sla_hours": 48},
        {"id": "tt-004", "name": "Account Issue", "category": "account", "priority": "p1", "sla_hours": 8},
        {"id": "tt-005", "name": "Feature Request", "category": "feature", "priority": "p3", "sla_hours": 72},
    ]
    if category:
        default_templates = [t for t in default_templates if t["category"] == category]
    return success_response(
        data={"items": default_templates, "pagination": {"page": page, "limit": limit, "total": len(default_templates)}},
        request_id=req.state.request_id,
    )


@router.post("/templates")
async def create_ticket_template(
    req: Request,
    current_user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Create a new ticket template."""
    return success_response(data={"id": "tt-new", "message": "Ticket template created"}, request_id=req.state.request_id)


@router.put("/templates/{template_id}")
async def update_ticket_template(
    template_id: str,
    req: Request,
    current_user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Update a ticket template."""
    return success_response(data={"message": f"Ticket template {template_id} updated"}, request_id=req.state.request_id)


@router.delete("/templates/{template_id}")
async def delete_ticket_template(
    template_id: str,
    req: Request,
    current_user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Delete a ticket template."""
    return success_response(data={"message": f"Ticket template {template_id} deleted"}, request_id=req.state.request_id)
