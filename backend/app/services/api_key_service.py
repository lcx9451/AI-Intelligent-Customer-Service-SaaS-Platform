"""API 密钥服务。

处理开放 API 密钥管理：
- 密钥生成
- 密钥验证
- 密钥限流
- 密钥统计
"""

import uuid
import hashlib
import secrets
from typing import Optional
from datetime import datetime, timezone

from sqlalchemy import select, func as sa_func, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.api_key import APIKey
from app.core.errors import ErrorCode, AppException


class APIKeyService:
    """Service for managing API keys."""

    async def create_api_key(
        self,
        db: AsyncSession,
        name: str,
        tier: str,
        tenant_id: str,
        created_by: Optional[str] = None,
        rate_limit: Optional[int] = None,
        daily_quota: Optional[int] = None,
    ) -> dict:
        """Create a new API key."""
        raw_key = f"sk-{secrets.token_urlsafe(32)}"
        key_hash = hashlib.sha256(raw_key.encode()).hexdigest()
        key_prefix = raw_key[:8]

        api_key = APIKey(
            name=name,
            key_hash=key_hash,
            key_prefix=key_prefix,
            tier=tier,
            rate_limit=rate_limit or (100 if tier == "free" else 1000),
            daily_quota=daily_quota or (1000 if tier == "free" else 100000),
            tenant_id=uuid.UUID(tenant_id),
            created_by=uuid.UUID(created_by) if created_by else None,
        )
        db.add(api_key)
        await db.flush()

        return {
            "id": str(api_key.id),
            "name": name,
            "key": raw_key,
            "key_prefix": key_prefix,
            "tier": tier,
            "rate_limit": api_key.rate_limit,
            "daily_quota": api_key.daily_quota,
            "is_active": True,
        }

    async def list_api_keys(
        self,
        db: AsyncSession,
        tenant_id: str,
        page: int = 1,
        limit: int = 20,
    ) -> tuple[list, int]:
        """List API keys with pagination."""
        conditions = [APIKey.tenant_id == uuid.UUID(tenant_id)]

        total_stmt = select(sa_func.count()).select_from(APIKey).where(*conditions)
        total = (await db.execute(total_stmt)).scalar()

        query = select(APIKey).where(*conditions)
        offset = (page - 1) * limit
        rows = (await db.execute(
            query.order_by(APIKey.created_at.desc()).offset(offset).limit(limit)
        )).scalars().all()

        items = [
            {
                "id": str(k.id),
                "name": k.name,
                "key_prefix": k.key_prefix,
                "tier": k.tier,
                "rate_limit": k.rate_limit,
                "daily_quota": k.daily_quota,
                "is_active": k.is_active,
                "last_used_at": k.last_used_at.isoformat() if k.last_used_at else None,
                "created_at": k.created_at.isoformat() if k.created_at else None,
            }
            for k in rows
        ]
        return items, total

    async def delete_api_key(
        self,
        db: AsyncSession,
        key_id: str,
        tenant_id: str,
    ) -> bool:
        """Delete an API key."""
        stmt = select(APIKey).where(
            APIKey.id == uuid.UUID(key_id),
            APIKey.tenant_id == uuid.UUID(tenant_id),
        )
        result = await db.execute(stmt)
        api_key = result.scalar_one_or_none()

        if not api_key:
            return False

        await db.delete(api_key)
        await db.flush()
        return True

    async def get_usage(
        self,
        db: AsyncSession,
        tenant_id: str,
        key_id: Optional[str] = None,
        time_range: str = "today",
    ) -> dict:
        """Get API key usage statistics."""
        conditions = [APIKey.tenant_id == uuid.UUID(tenant_id)]
        if key_id:
            conditions.append(APIKey.id == uuid.UUID(key_id))

        stmt = select(APIKey).where(*conditions)
        result = await db.execute(stmt)
        keys = result.scalars().all()

        total_requests = sum(k.usage_stats.get("total_requests", 0) for k in keys)
        successful = sum(k.usage_stats.get("successful_requests", 0) for k in keys)
        failed = sum(k.usage_stats.get("failed_requests", 0) for k in keys)

        return {
            "total_requests": total_requests,
            "successful_requests": successful,
            "failed_requests": failed,
            "avg_latency_ms": k.usage_stats.get("avg_latency_ms", 0) if keys else 0,
            "keys_count": len(keys),
        }

    async def validate_api_key(
        self,
        db: AsyncSession,
        api_key: str,
    ) -> Optional[APIKey]:
        """Validate an API key and return the key record."""
        key_hash = hashlib.sha256(api_key.encode()).hexdigest()
        stmt = select(APIKey).where(
            APIKey.key_hash == key_hash,
            APIKey.is_active == True,
        )
        result = await db.execute(stmt)
        return result.scalar_one_or_none()


api_key_service = APIKeyService()
