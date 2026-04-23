"""营销 Schema 定义。

定义：
- MarketingRuleCreate：创建营销规则请求
- MarketingRuleResponse：营销规则响应
"""

from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.middleware.auth import get_current_user, require_role, CurrentUser
from app.models.user import UserRole
from app.models.marketing import MarketingStrategyType
from app.services.marketing_service import marketing_service
from app.schemas.marketing import MarketingStrategyCreate, MarketingStrategyUpdate
from app.schemas.common import success_response

router = APIRouter()


@router.get("", response_model=dict)
async def list_strategies(
    strategy_type: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(require_role([UserRole.ADMIN, UserRole.SUPER_ADMIN, UserRole.SUPERVISOR])),
):
    stype = MarketingStrategyType(strategy_type) if strategy_type else None
    result = await marketing_service.list_strategies(
        db=db,
        tenant_id=user["tenant_id"],
        strategy_type=stype,
        page=page,
        limit=limit,
    )
    return success_response(data=result)


@router.post("", response_model=dict)
async def create_strategy(
    req: MarketingStrategyCreate,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(require_role([UserRole.ADMIN, UserRole.SUPER_ADMIN])),
):
    stype = MarketingStrategyType(req.strategy_type)
    strategy = await marketing_service.create_strategy(
        db=db,
        tenant_id=user["tenant_id"],
        name=req.name,
        strategy_type=stype,
        message_template=req.message_template,
        trigger_rules=req.trigger_rules,
        budget=req.budget,
    )
    return success_response(
        data={
            "id": str(strategy.id),
            "name": strategy.name,
            "strategy_type": strategy.strategy_type.value,
            "status": strategy.status,
        },
        message="Strategy created",
    )


@router.get("/analytics", response_model=dict)
async def get_analytics(
    strategy_id: Optional[str] = Query(None),
    time_range: str = Query("month"),
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(require_role([UserRole.ADMIN, UserRole.SUPER_ADMIN, UserRole.SUPERVISOR])),
):
    analytics = await marketing_service.get_analytics(
        db=db,
        tenant_id=user["tenant_id"],
        strategy_id=strategy_id,
        time_range=time_range,
    )
    return success_response(data=analytics)


@router.get("/calendar", response_model=dict)
async def get_calendar(
    start_date: str = Query(..., description="Start date in YYYY-MM-DD format"),
    end_date: str = Query(..., description="End date in YYYY-MM-DD format"),
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(require_role([UserRole.ADMIN, UserRole.SUPER_ADMIN, UserRole.SUPERVISOR])),
):
    calendar = await marketing_service.get_calendar(
        db=db,
        tenant_id=user["tenant_id"],
        start_date=start_date,
        end_date=end_date,
    )
    return success_response(data=calendar)


@router.get("/budgets", response_model=dict)
async def get_budget(
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(require_role([UserRole.ADMIN, UserRole.SUPER_ADMIN, UserRole.SUPERVISOR])),
):
    budget = await marketing_service.get_budget(
        db=db,
        tenant_id=user["tenant_id"],
    )
    return success_response(data=budget)


@router.put("/budgets/{strategy_id}", response_model=dict)
async def update_budget(
    strategy_id: str,
    budget_data: dict,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(require_role([UserRole.ADMIN, UserRole.SUPER_ADMIN])),
):
    result = await marketing_service.update_budget(
        db=db,
        tenant_id=user["tenant_id"],
        strategy_id=strategy_id,
        budget_data=budget_data,
    )
    return success_response(data=result, message="Budget updated")


@router.put("/{strategy_id}", response_model=dict)
async def update_strategy(
    strategy_id: str,
    req: MarketingStrategyUpdate,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(require_role([UserRole.ADMIN, UserRole.SUPER_ADMIN])),
):
    update_data = req.model_dump(exclude_unset=True)
    if "strategy_type" in update_data and update_data["strategy_type"]:
        update_data["strategy_type"] = MarketingStrategyType(update_data["strategy_type"])

    strategy = await marketing_service.update_strategy(
        db=db,
        strategy_id=strategy_id,
        tenant_id=user["tenant_id"],
        **update_data,
    )
    return success_response(
        data={"id": str(strategy.id), "name": strategy.name, "status": strategy.status},
        message="Strategy updated",
    )


@router.delete("/{strategy_id}", response_model=dict)
async def delete_strategy(
    strategy_id: str,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(require_role([UserRole.ADMIN, UserRole.SUPER_ADMIN])),
):
    await marketing_service.delete_strategy(db, strategy_id, user["tenant_id"])
    return success_response(data=None, message="Strategy deleted")
