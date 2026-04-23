"""营销 Schema 定义。

定义：
- MarketingRuleCreate：创建营销规则请求
- MarketingRuleResponse：营销规则响应
"""

from typing import Optional
from pydantic import BaseModel, Field


class MarketingStrategyCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    strategy_type: str
    message_template: str = Field(..., min_length=1)
    trigger_rules: dict = Field(default_factory=dict)
    budget: dict = Field(default_factory=dict)


class MarketingStrategyUpdate(BaseModel):
    name: Optional[str] = None
    strategy_type: Optional[str] = None
    message_template: Optional[str] = None
    trigger_rules: Optional[dict] = None
    budget: Optional[dict] = None
    status: Optional[str] = None
    is_active: Optional[bool] = None


class MarketingStrategyResponse(BaseModel):
    id: str
    name: str
    strategy_type: str
    message_template: str
    trigger_rules: dict
    status: str
    conversion_count: int
    roi: dict
    is_active: bool


class MarketingAnalyticsResponse(BaseModel):
    total_strategies: int
    active_strategies: int
    total_conversions: int
    average_roi: float
    total_spend: float
    total_revenue: float
