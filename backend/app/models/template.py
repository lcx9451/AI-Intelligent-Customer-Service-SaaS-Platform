"""Script template model for scenario-based AI replies."""

from enum import Enum as PyEnum

from sqlalchemy import Column, String, Text, Boolean

from app.db.session import Base
from app.models.base import AuditMixin
from app.db.types import JSONB, DbEnum


class TemplateCategory(str, PyEnum):
    PRE_SALES = "pre_sales"
    AFTER_SALES = "after_sales"
    TECHNICAL_SUPPORT = "technical_support"
    COMPLAINT = "complaint"
    MARKETING = "marketing"


class Template(AuditMixin, Base):
    __tablename__ = "templates"

    name = Column(String(255), nullable=False)
    category = Column(DbEnum(TemplateCategory, name="template_category_enum"), nullable=False, default=TemplateCategory.PRE_SALES.value)
    content = Column(Text, nullable=False)
    variables = Column(JSONB(), default={})
    culture_rules = Column(JSONB(), default={})
    language = Column(String(10), nullable=False, default="en")
    is_active = Column(Boolean, default=True, nullable=False, index=True)
