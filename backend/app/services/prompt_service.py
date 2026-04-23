"""提示词服务。

处理 AI 提示词管理：
- 提示词 CRUD
- 提示词版本
- 提示词测试
"""

from typing import Optional
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import AppException, ErrorCode
from app.models.prompt import PromptTemplate, PromptType
from app.db.redis import get_redis

from app.core.logging import get_logger
logger = get_logger()


class PromptService:
    """Manage prompt templates for different AI capabilities."""

    async def get_active_prompt(
        self,
        db: AsyncSession,
        prompt_type: PromptType,
    ) -> Optional[PromptTemplate]:
        """Get the latest active prompt template for a given type."""
        cache_key = f"prompt:{prompt_type.value}"
        r = await get_redis()
        cached = await r.get(cache_key)
        if cached:
            return PromptTemplate(
                name="",
                type=prompt_type,
                content=cached.decode() if isinstance(cached, bytes) else cached,
                version=1,
            )

        stmt = (
            select(PromptTemplate)
            .where(
                PromptTemplate.type == prompt_type,
                PromptTemplate.is_active == True,
            )
            .order_by(PromptTemplate.version.desc())
            .limit(1)
        )
        result = await db.execute(stmt)
        template = result.scalar_one_or_none()

        if template:
            await r.setex(cache_key, 3600, template.content)

        return template

    async def create_prompt(
        self,
        db: AsyncSession,
        tenant_id: str,
        name: str,
        prompt_type: PromptType,
        content: str,
        model: Optional[str] = None,
    ) -> PromptTemplate:
        """Create a new version of a prompt template."""
        latest = await self.get_active_prompt(db, prompt_type)
        new_version = (latest.version + 1) if latest else 1

        if latest:
            await db.execute(
                update(PromptTemplate)
                .where(
                    PromptTemplate.type == prompt_type,
                    PromptTemplate.is_active == True,
                )
                .values(is_active=False)
            )

        template = PromptTemplate(
            tenant_id=tenant_id,
            name=name,
            type=prompt_type,
            content=content,
            version=new_version,
            model=model,
        )
        db.add(template)
        await db.commit()
        await db.refresh(template)

        r = await get_redis()
        await r.setex(f"prompt:{prompt_type.value}", 3600, content)

        return template

    async def update_prompt(
        self,
        db: AsyncSession,
        prompt_id: str,
        tenant_id: str,
        content: Optional[str] = None,
        name: Optional[str] = None,
    ) -> PromptTemplate:
        """Update a prompt template and create a new version."""
        stmt = select(PromptTemplate).where(
            PromptTemplate.id == prompt_id,
            PromptTemplate.tenant_id == tenant_id,
        )
        result = await db.execute(stmt)
        template = result.scalar_one_or_none()

        if not template:
            raise AppException(ErrorCode.RESOURCE_NOT_FOUND, "Prompt template not found")

        if content is not None:
            template.content = content
        if name is not None:
            template.name = name

        template.version += 1
        db.add(template)
        await db.commit()
        await db.refresh(template)

        r = await get_redis()
        await r.delete(f"prompt:{template.type.value}")

        return template

    async def list_prompts(
        self,
        db: AsyncSession,
        tenant_id: str,
        prompt_type: Optional[PromptType] = None,
    ) -> list[PromptTemplate]:
        """List all prompt templates for a tenant."""
        stmt = (
            select(PromptTemplate)
            .where(PromptTemplate.tenant_id == tenant_id)
            .order_by(PromptTemplate.type, PromptTemplate.version.desc())
        )
        if prompt_type:
            stmt = stmt.where(PromptTemplate.type == prompt_type)

        result = await db.execute(stmt)
        return result.scalars().all()


prompt_service = PromptService()
