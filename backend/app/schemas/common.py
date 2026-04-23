"""通用 Schema 定义。

提供：
- BaseResponse：统一响应格式
- success_response：成功响应工厂函数
- error_response：错误响应工厂函数
"""

from datetime import datetime, timezone
from typing import Generic, TypeVar, Optional, Any
from pydantic import BaseModel, Field

T = TypeVar("T")


class ErrorResponseDetail(BaseModel):
    """Detail of a single validation or business error."""
    field: str
    message: str
    code: str


class APIResponse(BaseModel, Generic[T]):
    """Unified API response wrapper."""
    code: int = 0
    message: str = "success"
    data: Optional[T] = None
    errors: Optional[list[ErrorResponseDetail]] = None
    timestamp: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    request_id: Optional[str] = None


class PaginationResponse(BaseModel):
    """Pagination metadata."""
    page: int = Field(..., ge=1)
    limit: int = Field(..., ge=1, le=100)
    total: int = Field(..., ge=0)
    has_next: bool
    has_prev: bool


class PaginatedResponse(BaseModel, Generic[T]):
    """Paginated list response wrapper."""
    items: list[T]
    pagination: PaginationResponse


def success_response(
    data: Any = None,
    message: str = "success",
    request_id: str | None = None,
) -> dict:
    """Build a standardized success response dict."""
    return {
        "code": 0,
        "message": message,
        "data": data,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "request_id": request_id or "",
    }


def error_response(
    code: int,
    message: str,
    errors: list[dict] | None = None,
    request_id: str | None = None,
) -> dict:
    """Build a standardized error response dict."""
    return {
        "code": code,
        "message": message,
        "data": None,
        "errors": errors,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "request_id": request_id or "",
    }
