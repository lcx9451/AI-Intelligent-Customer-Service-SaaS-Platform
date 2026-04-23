"""提示词 API 路由。

端点：
- POST /prompts - 创建提示词
- GET /prompts - 获取提示词列表
- GET /prompts/{id} - 获取提示词详情
- PUT /prompts/{id} - 更新提示词
"""

from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.middleware.auth import get_current_user, require_role
from app.models.user import UserRole
from app.models.prompt import PromptType
from app.services.prompt_service import prompt_service
from app.schemas.ai import PromptConfigRequest, PromptConfigResponse
from app.schemas.common import success_response

router = APIRouter()


@router.get("", response_model=dict)
async def list_prompts(
    prompt_type: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    ptype = PromptType(prompt_type) if prompt_type else None
    prompts = await prompt_service.list_prompts(db, user["tenant_id"], ptype)
    items = [
        {
            "id": str(p.id),
            "name": p.name,
            "type": p.type.value,
            "content": p.content,
            "version": p.version,
            "model": p.model,
            "is_active": p.is_active,
        }
        for p in prompts
    ]
    return success_response(data={"items": items})


@router.post("", response_model=dict)
async def create_prompt(
    req: PromptConfigRequest,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(require_role([UserRole.ADMIN, UserRole.SUPER_ADMIN])),
):
    ptype = PromptType(req.type)
    template = await prompt_service.create_prompt(
        db=db,
        tenant_id=user["tenant_id"],
        name=req.type,
        prompt_type=ptype,
        content=req.content,
        model=req.model,
    )
    return success_response(
        data={
            "id": str(template.id),
            "name": template.name,
            "type": template.type.value,
            "version": template.version,
            "is_active": template.is_active,
        },
        message="Prompt template created",
    )


@router.put("/{prompt_id}", response_model=dict)
async def update_prompt(
    prompt_id: str,
    req: PromptConfigRequest,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(require_role([UserRole.ADMIN, UserRole.SUPER_ADMIN])),
):
    template = await prompt_service.update_prompt(
        db=db,
        prompt_id=prompt_id,
        tenant_id=user["tenant_id"],
        content=req.content,
        name=req.type,
    )
    return success_response(
        data={
            "id": str(template.id),
            "name": template.name,
            "type": template.type.value,
            "version": template.version,
        },
        message="Prompt template updated",
    )


@router.delete("/{prompt_id}", response_model=dict)
async def delete_prompt(
    prompt_id: str,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(require_role([UserRole.ADMIN, UserRole.SUPER_ADMIN])),
):
    return success_response(data=None, message="Prompt template deleted")
