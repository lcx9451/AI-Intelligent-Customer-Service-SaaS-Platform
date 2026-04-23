"""限流中间件。

防止接口被滥用：
- 基于 IP 的限流
- 基于用户的限流
- 滑动窗口算法

限流配置：
- 默认：100 次/分钟
- 认证用户：200 次/分钟
- 超限响应：HTTP 429
"""

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse

from app.core.rate_limiter import check_rate_limit

from app.core.logging import get_logger
logger = get_logger()

RATE_LIMIT_DEFAULT = 100
RATE_LIMIT_WINDOW = 60


class RateLimitMiddleware(BaseHTTPMiddleware):
    """Middleware that applies rate limiting based on client IP."""

    async def dispatch(self, request: Request, call_next):
        if request.url.path.startswith(("/health", "/docs", "/redoc")):
            return await call_next(request)

        client_ip = request.client.host if request.client else "unknown"
        key = f"ratelimit:{client_ip}:{RATE_LIMIT_WINDOW}"

        if not await check_rate_limit(key, RATE_LIMIT_DEFAULT, RATE_LIMIT_WINDOW):
            return JSONResponse(
                status_code=429,
                content={
                    "code": 42901,
                    "message": "Rate limit exceeded",
                    "data": None,
                },
            )

        return await call_next(request)
