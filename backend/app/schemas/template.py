"""模板 Schema 定义。

定义：
- TemplateCreate：创建模板请求
- TemplateResponse：模板响应
"""

from typing import Optional
from pydantic import BaseModel, Field


class TemplateCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    category: str
    content: str = Field(..., min_length=1)
    variables: dict = Field(default_factory=dict)
    culture_rules: dict = Field(default_factory=dict)
    language: str = Field(default="en")


class TemplateUpdate(BaseModel):
    name: Optional[str] = None
    category: Optional[str] = None
    content: Optional[str] = None
    variables: Optional[dict] = None
    culture_rules: Optional[dict] = None
    language: Optional[str] = None
    is_active: Optional[bool] = None


class TemplateApplyRequest(BaseModel):
    variables: dict = Field(default_factory=dict)


class TemplateApplyResponse(BaseModel):
    rendered_content: str


class TemplateResponse(BaseModel):
    id: str
    name: str
    category: str
    content: str
    variables: dict
    language: str
    is_active: bool
    created_at: str
