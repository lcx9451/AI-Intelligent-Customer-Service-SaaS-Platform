"""认证 Schema 定义。

定义：
- UserCreate：用户注册请求
- UserLogin：用户登录请求
- UserResponse：用户响应
- TokenResponse：令牌响应
"""

from pydantic import BaseModel, Field, EmailStr


class LoginRequest(BaseModel):
    """Login request body."""
    email: EmailStr = Field(..., description="User email address")
    password: str = Field(..., min_length=6, description="User password")


class RefreshTokenRequest(BaseModel):
    """Token refresh request body."""
    refresh_token: str = Field(..., description="JWT refresh token")


class TokenResponse(BaseModel):
    """Token response data."""
    access_token: str
    refresh_token: str
    expires_in: int
    token_type: str = "Bearer"


class UserResponse(BaseModel):
    """User profile data."""
    id: str
    email: str
    full_name: str
    role: str
    is_active: bool


class PasswordResetRequest(BaseModel):
    """Password reset request body."""
    email: EmailStr = Field(..., description="User email address")


class PasswordChangeRequest(BaseModel):
    """Password change request body."""
    old_password: str = Field(..., min_length=6, description="Current password")
    new_password: str = Field(..., min_length=6, description="New password (min 6 characters)")
