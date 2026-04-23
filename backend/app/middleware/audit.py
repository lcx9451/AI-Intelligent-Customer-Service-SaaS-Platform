"""审计日志中间件。

记录关键操作到数据库：
- 创建/更新/删除操作
- 用户行为追踪
- 合规审计支持

审计字段：
- 用户 ID
- 操作类型（CRUD）
- 目标资源
- 请求路径
- 操作时间
- IP 地址
"""

import uuid
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request

from app.db.session import get_db
from app.services.compliance_service import compliance_service
from app.core.security import decode_token
from app.core.config import get_settings

from app.core.logging import get_logger
logger = get_logger()

AUDIT_METHODS = {"POST", "PUT", "PATCH", "DELETE"}
SKIP_PATHS = {"/health", "/docs", "/redoc", "/openapi.json"}


class AuditMiddleware(BaseHTTPMiddleware):
    """Middleware that records write operations to audit log."""

    async def dispatch(self, request: Request, call_next):
        if request.method not in AUDIT_METHODS:
            return await call_next(request)

        if any(request.url.path.startswith(path) for path in SKIP_PATHS):
            return await call_next(request)

        response = await call_next(request)

        if response.status_code >= 200 and response.status_code < 400:
            try:
                token = request.cookies.get("access_token")
                if token:
                    payload = decode_token(token)
                    if payload:
                        db_gen = get_db()
                        db = await db_gen.__anext__()
                        try:
                            await compliance_service.log_audit_event(
                                db=db,
                                user_id=payload.get("sub", "unknown"),
                                tenant_id=payload.get("tenant_id", "unknown"),
                                action=request.method,
                                resource_type=request.url.path.split("/")[3] if len(request.url.path.split("/")) > 3 else "unknown",
                                resource_id=None,
                                ip_address=request.client.host if request.client else None,
                                user_agent=request.headers.get("user-agent"),
                            )
                        except Exception as exc:
                            logger.error("Failed to log audit event: %s", exc)
                        finally:
                            await db.rollback()
            except Exception as exc:
                logger.error("Audit middleware error: %s", exc)

        return response
