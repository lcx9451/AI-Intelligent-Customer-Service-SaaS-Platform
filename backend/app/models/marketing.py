"""Marketing strategy model."""

from enum import Enum as PyEnum
from sqlalchemy import Column, String, Text, Boolean, Integer

from app.db.session import Base
from app.models.base import AuditMixin
from app.db.types import JSONB, DbEnum


class MarketingStrategyType(str, PyEnum):
    DISCOUNT = "discount"
    NEW_PRODUCT = "new_product"
    CROSS_SELL = "cross_sell"
    REPURCHASE = "repurchase"


class MarketingStrategy(AuditMixin, Base):
    __tablename__ = "marketing_strategies"

    name = Column(String(255), nullable=False)
    strategy_type = Column(DbEnum(MarketingStrategyType, name="marketing_strategy_type_enum"), nullable=False, default=MarketingStrategyType.DISCOUNT.value)
    trigger_rules = Column(JSONB(), default={})
    message_template = Column(Text, nullable=False)
    budget = Column(JSONB(), default={})
    status = Column(String(20), nullable=False, default="draft")
    conversion_count = Column(Integer, nullable=False, default=0)
    roi = Column(JSONB(), default={})
    is_active = Column(Boolean, default=True, nullable=False, index=True)
