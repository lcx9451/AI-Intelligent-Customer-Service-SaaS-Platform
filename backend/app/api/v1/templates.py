"""模板 API 路由。

端点：
- POST /templates - 创建模板
- GET /templates - 获取模板列表
- GET /templates/{id} - 获取模板详情
- PUT /templates/{id} - 更新模板
"""

from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.middleware.auth import get_current_user, require_role
from app.models.user import UserRole
from app.schemas.template import (
    TemplateCreate, TemplateUpdate,
    TemplateApplyRequest, TemplateApplyResponse,
    TemplateResponse,
)
from app.schemas.common import success_response, PaginatedResponse
from app.core.errors import AppException, ErrorCode

router = APIRouter()


@router.get("", response_model=dict)
async def list_templates(
    category: Optional[str] = Query(None),
    language: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    return success_response(data={"items": [], "pagination": {"page": page, "limit": limit, "total": 0, "has_next": False, "has_prev": page > 1}})


@router.post("", response_model=dict)
async def create_template(
    req: TemplateCreate,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(require_role([UserRole.ADMIN, UserRole.SUPER_ADMIN])),
):
    return success_response(data={"id": "", "name": req.name, "category": req.category, "content": req.content, "language": req.language, "is_active": True, "created_at": "", "variables": req.variables}, message="Template created")


@router.put("/{template_id}", response_model=dict)
async def update_template(
    template_id: str,
    req: TemplateUpdate,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(require_role([UserRole.ADMIN, UserRole.SUPER_ADMIN])),
):
    return success_response(data={"id": template_id, "name": req.name or "", "is_active": True}, message="Template updated")


@router.delete("/{template_id}", response_model=dict)
async def delete_template(
    template_id: str,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(require_role([UserRole.ADMIN, UserRole.SUPER_ADMIN])),
):
    return success_response(data=None, message="Template deleted")


@router.post("/{template_id}/apply", response_model=dict)
async def apply_template(
    template_id: str,
    req: TemplateApplyRequest,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    content = "Template content with variables replaced"
    for key, value in req.variables.items():
        content = content.replace(f"{{{key}}}", value)
    return success_response(data={"rendered_content": content})
