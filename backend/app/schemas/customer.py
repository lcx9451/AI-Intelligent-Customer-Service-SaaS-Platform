"""客户 Schema 定义。

定义：
- CustomerCreate：创建客户请求
- CustomerResponse：客户响应
"""

from typing import Optional
from pydantic import BaseModel, Field


class CustomerProfileResponse(BaseModel):
    id: str
    external_id: str
    language: Optional[str] = None
    region: Optional[str] = None
    value_tier: Optional[str] = None
    profile: dict = Field(default_factory=dict)
    tags: list[str] = Field(default_factory=list)
    sentiment_trend: dict = Field(default_factory=dict)


class CustomerTagUpdate(BaseModel):
    tags: list[str]


class CustomerBehaviorResponse(BaseModel):
    customer_id: str
    consultation_frequency: int
    preferred_channels: list[str]
    active_hours: dict
    satisfaction_score: float
