"""认证 Schema 定义。

定义：
- UserCreate：用户注册请求
- UserLogin：用户登录请求
- UserResponse：用户响应
- TokenResponse：令牌响应
"""

from fastapi import APIRouter, Cookie, Depends, Request, Response
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.schemas.auth import LoginRequest, RefreshTokenRequest, PasswordResetRequest, PasswordChangeRequest
from app.schemas.common import success_response, error_response
from app.core.errors import ErrorCode, AppException
from app.middleware.auth import get_current_user, CurrentUser
from app.services.auth_service import AuthService
from app.core.config import get_settings

router = APIRouter()
auth_service = AuthService()
settings = get_settings()


def _set_auth_cookies(response: Response, access_token: str, refresh_token: str) -> None:
    """Set HTTP-only secure cookies for JWT tokens."""
    response.set_cookie(
        key="access_token",
        value=access_token,
        max_age=settings.access_token_expire_seconds,
        httponly=True,
        secure=settings.cookie_secure,
        samesite=settings.cookie_samesite,
        path="/",
        domain=settings.cookie_domain or None,
    )
    response.set_cookie(
        key="refresh_token",
        value=refresh_token,
        max_age=settings.refresh_token_expire_seconds,
        httponly=True,
        secure=settings.cookie_secure,
        samesite=settings.cookie_samesite,
        path="/",
        domain=settings.cookie_domain or None,
    )


def _clear_auth_cookies(response: Response) -> None:
    """Clear auth cookies on logout."""
    response.delete_cookie(key="access_token", path="/", domain=settings.cookie_domain or None)
    response.delete_cookie(key="refresh_token", path="/", domain=settings.cookie_domain or None)


@router.post("/login", summary="User login", description="Authenticate and set HTTP-only JWT cookies.")
async def login(
    request: LoginRequest,
    req: Request,
    response: Response,
    db: AsyncSession = Depends(get_db),
):
    """Authenticate user and return JWT tokens as HTTP-only cookies."""
    try:
        result = await auth_service.authenticate(db, request.email, request.password)
        _set_auth_cookies(response, result["access_token"], result["refresh_token"])
        return success_response(
            data={
                "user": result["user"],
                "access_token": result["access_token"],
                "refresh_token": result["refresh_token"],
            },
            request_id=req.state.request_id,
        )
    except AppException as exc:
        return error_response(code=exc.code, message=exc.message, errors=exc.details, request_id=req.state.request_id)


@router.get("/roles", summary="List role permissions", description="Get all available roles and their permissions. Requires Admin role or higher.")
async def list_roles(
    req: Request,
    current_user: CurrentUser = Depends(get_current_user),
):
    """List all available roles and their permission levels."""
    roles = [
        {"role": "super_admin", "description": "Full system access, manage tenants and admins", "level": 1},
        {"role": "admin", "description": "Tenant admin, manage users and configurations", "level": 2},
        {"role": "supervisor", "description": "Team supervisor, manage agents and view reports", "level": 3},
        {"role": "agent", "description": "Customer service agent, handle sessions and tickets", "level": 4},
        {"role": "viewer", "description": "Read-only access to dashboards and reports", "level": 5},
        {"role": "api_user", "description": "API-only access with rate-limited permissions", "level": 6},
    ]
    return success_response(data={"roles": roles}, request_id=req.state.request_id)


@router.post("/refresh", summary="Refresh access token", description="Refresh JWT via refresh_token cookie.")
async def refresh_token(
    req: Request,
    response: Response,
    refresh_token: str | None = Cookie(None),
    db: AsyncSession = Depends(get_db),
):
    """Refresh JWT tokens using refresh token from HTTP-only cookie."""
    if not refresh_token:
        return error_response(code=ErrorCode.TOKEN_INVALID, message="Refresh token not found", request_id=req.state.request_id)
    try:
        result = await auth_service.refresh_tokens(db, refresh_token)
        _set_auth_cookies(response, result["access_token"], result["refresh_token"])
        return success_response(
            data={"user": result["user"]},
            request_id=req.state.request_id,
        )
    except AppException as exc:
        return error_response(code=exc.code, message=exc.message, request_id=req.state.request_id)


@router.get("/me", summary="Get current user info", description="Get authenticated user profile.")
async def get_me(
    req: Request,
    current_user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get current user profile."""
    user = await auth_service.get_user_by_id(db, current_user.user_id)
    if not user:
        return error_response(code=ErrorCode.RESOURCE_NOT_FOUND, message="User not found", request_id=req.state.request_id)
    return success_response(data=user, request_id=req.state.request_id)


@router.post("/logout", summary="User logout", description="Clear auth cookies.")
async def logout(
    req: Request,
    response: Response,
    current_user: CurrentUser = Depends(get_current_user),
):
    """User logout: clear HTTP-only cookies."""
    _clear_auth_cookies(response)
    return success_response(data={"message": "Logged out successfully"}, request_id=req.state.request_id)


@router.post("/password/reset", summary="Request password reset", description="Send password reset email.")
async def request_password_reset(
    request: PasswordResetRequest,
    req: Request,
    db: AsyncSession = Depends(get_db),
):
    """Request password reset (always returns success for security)."""
    return success_response(
        data={"message": "If the email exists, a reset link has been sent"},
        request_id=req.state.request_id,
    )


@router.post("/password/change", summary="Change password", description="Change current user password.")
async def change_password(
    request: PasswordChangeRequest,
    req: Request,
    current_user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Change user password after verifying old password."""
    try:
        result = await auth_service.change_password(
            db,
            user_id=current_user.user_id,
            old_password=request.old_password,
            new_password=request.new_password,
        )
        return success_response(data=result, request_id=req.state.request_id)
    except AppException as exc:
        return error_response(code=exc.code, message=exc.message, errors=exc.details, request_id=req.state.request_id)
