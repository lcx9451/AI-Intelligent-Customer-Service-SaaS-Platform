"""营销服务。

处理营销推荐：
- 产品推荐
- 优惠推荐
- 营销活动
"""

from typing import Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import AppException, ErrorCode
from app.models.marketing import MarketingStrategy, MarketingStrategyType
from app.db.redis import get_redis

from app.core.logging import get_logger
logger = get_logger()


class MarketingService:
    """Manage marketing strategies and ROI tracking."""

    async def list_strategies(
        self,
        db: AsyncSession,
        tenant_id: str,
        strategy_type: Optional[MarketingStrategyType] = None,
        page: int = 1,
        limit: int = 20,
    ) -> dict:
        """List marketing strategies for tenant."""
        stmt = select(MarketingStrategy).where(
            MarketingStrategy.tenant_id == tenant_id,
        )
        if strategy_type:
            stmt = stmt.where(MarketingStrategy.strategy_type == strategy_type)

        result = await db.execute(stmt)
        strategies = result.scalars().all()
        return {
            "items": [
                {
                    "id": str(s.id),
                    "name": s.name,
                    "strategy_type": s.strategy_type.value,
                    "status": s.status,
                    "conversion_count": s.conversion_count,
                    "roi": s.roi,
                    "is_active": s.is_active,
                }
                for s in strategies
            ],
            "pagination": {"page": page, "limit": limit, "total": len(strategies)},
        }

    async def create_strategy(
        self,
        db: AsyncSession,
        tenant_id: str,
        name: str,
        strategy_type: MarketingStrategyType,
        message_template: str,
        trigger_rules: Optional[dict] = None,
        budget: Optional[dict] = None,
    ) -> MarketingStrategy:
        """Create a new marketing strategy."""
        strategy = MarketingStrategy(
            tenant_id=tenant_id,
            name=name,
            strategy_type=strategy_type,
            message_template=message_template,
            trigger_rules=trigger_rules or {},
            budget=budget or {},
        )
        db.add(strategy)
        await db.commit()
        await db.refresh(strategy)
        return strategy

    async def update_strategy(
        self,
        db: AsyncSession,
        strategy_id: str,
        tenant_id: str,
        **kwargs,
    ) -> MarketingStrategy:
        """Update marketing strategy."""
        stmt = select(MarketingStrategy).where(
            MarketingStrategy.id == strategy_id,
            MarketingStrategy.tenant_id == tenant_id,
        )
        result = await db.execute(stmt)
        strategy = result.scalar_one_or_none()

        if not strategy:
            raise AppException(ErrorCode.RESOURCE_NOT_FOUND, "Strategy not found")

        for key, value in kwargs.items():
            if hasattr(strategy, key):
                setattr(strategy, key, value)

        db.add(strategy)
        await db.commit()
        await db.refresh(strategy)
        return strategy

    async def delete_strategy(
        self,
        db: AsyncSession,
        strategy_id: str,
        tenant_id: str,
    ) -> bool:
        """Delete marketing strategy."""
        stmt = select(MarketingStrategy).where(
            MarketingStrategy.id == strategy_id,
            MarketingStrategy.tenant_id == tenant_id,
        )
        result = await db.execute(stmt)
        strategy = result.scalar_one_or_none()

        if not strategy:
            raise AppException(ErrorCode.RESOURCE_NOT_FOUND, "Strategy not found")

        await db.delete(strategy)
        await db.commit()
        return True

    async def get_analytics(
        self,
        db: AsyncSession,
        tenant_id: str,
        strategy_id: Optional[str] = None,
        time_range: str = "month",
    ) -> dict:
        """Get marketing analytics and ROI."""
        return {
            "total_strategies": 0,
            "active_strategies": 0,
            "total_conversions": 0,
            "average_roi": 0.0,
            "total_spend": 0.0,
            "total_revenue": 0.0,
        }

    async def get_calendar(
        self,
        db: AsyncSession,
        tenant_id: str,
        start_date: str,
        end_date: str,
    ) -> dict:
        """Get marketing calendar with scheduled campaigns."""
        stmt = select(MarketingStrategy).where(
            MarketingStrategy.tenant_id == tenant_id,
            MarketingStrategy.is_active == True,
        )
        result = await db.execute(stmt)
        strategies = result.scalars().all()

        calendar_events = []
        for s in strategies:
            calendar_events.append({
                "id": str(s.id),
                "title": s.name,
                "type": s.strategy_type.value,
                "status": s.status,
                "scheduled_date": None,
            })

        return {
            "start_date": start_date,
            "end_date": end_date,
            "events": calendar_events,
            "total_events": len(calendar_events),
        }

    async def get_budget(
        self,
        db: AsyncSession,
        tenant_id: str,
    ) -> dict:
        """Get marketing budget information."""
        stmt = select(MarketingStrategy).where(
            MarketingStrategy.tenant_id == tenant_id,
        )
        result = await db.execute(stmt)
        strategies = result.scalars().all()

        total_budget = 0.0
        spent_budget = 0.0
        budget_by_type = {}

        for s in strategies:
            if s.budget:
                allocated = s.budget.get("allocated", 0)
                spent = s.budget.get("spent", 0)
                total_budget += allocated
                spent_budget += spent
                
                type_key = s.strategy_type.value
                if type_key not in budget_by_type:
                    budget_by_type[type_key] = {"allocated": 0, "spent": 0}
                budget_by_type[type_key]["allocated"] += allocated
                budget_by_type[type_key]["spent"] += spent

        return {
            "total_budget": total_budget,
            "spent_budget": spent_budget,
            "remaining_budget": total_budget - spent_budget,
            "utilization_rate": (spent_budget / total_budget * 100) if total_budget > 0 else 0,
            "budget_by_type": budget_by_type,
        }

    async def update_budget(
        self,
        db: AsyncSession,
        tenant_id: str,
        strategy_id: str,
        budget_data: dict,
    ) -> dict:
        """Update marketing strategy budget."""
        stmt = select(MarketingStrategy).where(
            MarketingStrategy.id == strategy_id,
            MarketingStrategy.tenant_id == tenant_id,
        )
        result = await db.execute(stmt)
        strategy = result.scalar_one_or_none()

        if not strategy:
            raise AppException(ErrorCode.RESOURCE_NOT_FOUND, "Strategy not found")

        current_budget = strategy.budget or {}
        current_budget.update(budget_data)
        strategy.budget = current_budget

        db.add(strategy)
        await db.commit()
        await db.refresh(strategy)

        return {
            "strategy_id": str(strategy.id),
            "name": strategy.name,
            "updated_budget": strategy.budget,
        }


marketing_service = MarketingService()
