"""认证 Schema 定义。

定义：
- UserCreate：用户注册请求
- UserLogin：用户登录请求
- UserResponse：用户响应
- TokenResponse：令牌响应
"""

from typing import Optional

from fastapi import Cookie, Depends, HTTPException, Request, status

from app.core.errors import AppException, ErrorCode
from app.core.security import decode_token
from app.models.user import UserRole


class CurrentUser:
    """Authenticated user context extracted from JWT token."""

    def __init__(
        self,
        user_id: str,
        email: str,
        role: str,
        tenant_id: Optional[str] = None,
    ):
        self.user_id = user_id
        self.email = email
        self.role = role
        self.tenant_id = tenant_id

    def has_role(self, *roles: UserRole) -> bool:
        """Check if the current user has any of the given roles."""
        return self.role in [r.value for r in roles]


async def get_current_user(
    request: Request,
    access_token: str | None = Cookie(None, alias="access_token"),
) -> CurrentUser:
    """FastAPI dependency that extracts and validates the JWT token.

    Priority:
    1. HTTP-only cookie (production, XSS-safe)
    2. Authorization: Bearer header (development / API clients)
    """
    token = access_token

    if not token:
        auth_header = request.headers.get("Authorization", "")
        if auth_header.startswith("Bearer "):
            token = auth_header[7:]

    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
            headers={"WWW-Authenticate": "Bearer"},
        )

    payload = decode_token(token)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if payload.get("type") != "access":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token type",
        )

    return CurrentUser(
        user_id=payload.get("sub"),
        email=payload.get("email", ""),
        role=payload.get("role", ""),
        tenant_id=payload.get("tenant_id"),
    )


def require_role(*roles: UserRole):
    """Dependency factory that requires specific roles."""
    async def _check_role(current_user: CurrentUser = Depends(get_current_user)) -> dict:
        # Handle both require_role(UserRole.ADMIN, ...) and require_role([UserRole.ADMIN, ...])
        role_list = roles[0] if len(roles) == 1 and isinstance(roles[0], list) else roles
        if not current_user.has_role(*role_list):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions",
            )
        # Return dict for backwards compatibility
        return {
            "user_id": current_user.user_id,
            "email": current_user.email,
            "role": current_user.role,
            "tenant_id": current_user.tenant_id,
        }
    return _check_role
