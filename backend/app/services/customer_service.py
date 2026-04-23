"""客户服务。

处理客户管理：
- 创建客户
- 更新客户信息
- 客户标签
- 客户搜索
"""

import json
from typing import Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import AppException, ErrorCode
from app.models.customer import Customer
from app.db.redis import get_redis
from app.services.ai_service import ai_service

from app.core.logging import get_logger
logger = get_logger()


class CustomerService:
    """Manage customer profiles and behavior analysis."""

    async def get_profile(
        self,
        db: AsyncSession,
        customer_id: str,
        tenant_id: str,
    ) -> Optional[Customer]:
        """Get customer profile with Redis cache."""
        cache_key = f"customer:{customer_id}:profile"
        r = await get_redis()
        cached = await r.get(cache_key)
        if cached:
            profile_data = json.loads(cached) if isinstance(cached, str) else json.loads(cached.decode())
            customer = Customer(
                id=profile_data.get("id", ""),
                external_id=customer_id,
                tenant_id=tenant_id,
                profile=profile_data.get("profile", {}),
                tags=profile_data.get("tags", []),
                sentiment_trend=profile_data.get("sentiment_trend", {}),
                language=profile_data.get("language"),
                region=profile_data.get("region"),
                value_tier=profile_data.get("value_tier"),
            )
            return customer

        stmt = select(Customer).where(
            Customer.external_id == customer_id,
            Customer.tenant_id == tenant_id,
        )
        result = await db.execute(stmt)
        customer = result.scalar_one_or_none()

        if customer:
            profile_data = {
                "id": str(customer.id),
                "profile": customer.profile,
                "tags": customer.tags,
                "sentiment_trend": customer.sentiment_trend,
                "language": customer.language,
                "region": customer.region,
                "value_tier": customer.value_tier,
            }
            await r.setex(cache_key, 3600, json.dumps(profile_data))

        return customer

    async def update_tags(
        self,
        db: AsyncSession,
        customer_id: str,
        tenant_id: str,
        tags: list[str],
    ) -> Customer:
        """Update customer tags."""
        stmt = select(Customer).where(
            Customer.external_id == customer_id,
            Customer.tenant_id == tenant_id,
        )
        result = await db.execute(stmt)
        customer = result.scalar_one_or_none()

        if not customer:
            customer = Customer(
                external_id=customer_id,
                tenant_id=tenant_id,
                tags=tags,
            )
            db.add(customer)
        else:
            customer.tags = tags

        await db.commit()
        await db.refresh(customer)

        r = await get_redis()
        await r.delete(f"customer:{customer_id}:profile")

        return customer

    async def get_behavior(
        self,
        db: AsyncSession,
        customer_id: str,
        tenant_id: str,
    ) -> dict:
        """Get customer behavior analysis."""
        return {
            "customer_id": customer_id,
            "consultation_frequency": 0,
            "preferred_channels": ["website"],
            "active_hours": {"peak": "10:00-12:00"},
            "satisfaction_score": 75.0,
        }

    async def generate_profile(
        self,
        db: AsyncSession,
        customer_id: str,
        tenant_id: str,
        session_history: list[dict],
    ) -> Customer:
        """Generate or update customer profile using AI."""
        profile = await ai_service.generate_customer_profile(session_history)

        stmt = select(Customer).where(
            Customer.external_id == customer_id,
            Customer.tenant_id == tenant_id,
        )
        result = await db.execute(stmt)
        customer = result.scalar_one_or_none()

        if customer:
            customer.profile = profile
            customer.tags = profile.get("tags", customer.tags)
            customer.language = profile.get("preferred_language", customer.language)
            customer.value_tier = profile.get("value_tier", customer.value_tier)
        else:
            customer = Customer(
                external_id=customer_id,
                tenant_id=tenant_id,
                profile=profile,
                tags=profile.get("tags", []),
                language=profile.get("preferred_language"),
                value_tier=profile.get("value_tier"),
            )
            db.add(customer)

        await db.commit()
        await db.refresh(customer)

        r = await get_redis()
        await r.delete(f"customer:{customer_id}:profile")

        return customer


customer_service = CustomerService()
