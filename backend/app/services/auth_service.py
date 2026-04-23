"""Authentication service layer."""

from typing import Optional
import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import AppException, ErrorCode
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)
from app.models.user import User, UserRole
from app.db.redis import get_redis


def _role_value(role) -> str:
    """Handle both Enum roles (PostgreSQL) and string roles (SQLite)."""
    if hasattr(role, 'value'):
        return role.value
    return str(role)


class AuthService:

    async def authenticate(self, db: AsyncSession, email: str, password: str) -> dict:
        """Authenticate user by email and password.

        Returns JWT token pair and user info.
        Raises AppException on invalid credentials or disabled account.
        """
        stmt = select(User).where(User.email == email, User.is_deleted == False)
        result = await db.execute(stmt)
        user = result.scalar_one_or_none()

        if not user or not verify_password(password, user.hashed_password):
            raise AppException(ErrorCode.INVALID_CREDENTIALS, "Invalid email or password")

        if not user.is_active:
            raise AppException(ErrorCode.ACCOUNT_DISABLED, "Account is disabled")

        role_str = _role_value(user.role)
        token_data = {
            "sub": str(user.id),
            "email": user.email,
            "role": role_str,
            "tenant_id": str(user.tenant_id) if user.tenant_id else None,
        }

        return {
            "access_token": create_access_token(token_data),
            "refresh_token": create_refresh_token(token_data),
            "expires_in": 7200,
            "token_type": "Bearer",
            "user": {
                "id": str(user.id),
                "email": user.email,
                "full_name": user.full_name,
                "role": role_str,
            },
        }

    async def refresh_tokens(self, db: AsyncSession, refresh_token: str) -> dict:
        """Validate refresh token and issue new token pair."""
        payload = decode_token(refresh_token)
        if not payload or payload.get("type") != "refresh":
            raise AppException(ErrorCode.TOKEN_INVALID, "Invalid refresh token")

        user_id = payload.get("sub")
        if not user_id:
            raise AppException(ErrorCode.TOKEN_INVALID, "Token missing user ID")

        stmt = select(User).where(User.id == user_id, User.is_deleted == False)
        result = await db.execute(stmt)
        user = result.scalar_one_or_none()

        if not user or not user.is_active:
            raise AppException(ErrorCode.ACCOUNT_DISABLED, "Account is disabled")

        role_str = _role_value(user.role)
        token_data = {
            "sub": str(user.id),
            "email": user.email,
            "role": role_str,
            "tenant_id": str(user.tenant_id) if user.tenant_id else None,
        }

        return {
            "access_token": create_access_token(token_data),
            "refresh_token": create_refresh_token(token_data),
            "expires_in": 7200,
            "token_type": "Bearer",
        }

    async def get_user_by_id(self, db: AsyncSession, user_id: str) -> Optional[dict]:
        """Fetch user info by ID."""
        stmt = select(User).where(User.id == user_id, User.is_deleted == False)
        result = await db.execute(stmt)
        user = result.scalar_one_or_none()

        if not user:
            return None

        return {
            "id": str(user.id),
            "email": user.email,
            "full_name": user.full_name,
            "role": _role_value(user.role),
            "is_active": user.is_active,
            "created_at": user.created_at.isoformat() if user.created_at else None,
        }

    async def change_password(
        self,
        db: AsyncSession,
        user_id: str,
        old_password: str,
        new_password: str,
    ) -> dict:
        """Change user password after verifying old password."""
        stmt = select(User).where(User.id == user_id, User.is_deleted == False)
        result = await db.execute(stmt)
        user = result.scalar_one_or_none()

        if not user:
            raise AppException(ErrorCode.RESOURCE_NOT_FOUND, "User not found")

        if not verify_password(old_password, user.hashed_password):
            raise AppException(ErrorCode.INVALID_CREDENTIALS, "Old password is incorrect")

        user.hashed_password = hash_password(new_password)
        await db.flush()
        await db.refresh(user)

        return {"message": "Password changed successfully"}

    async def logout(self, db: AsyncSession, access_token: str, refresh_token: str) -> dict:
        """Add tokens to Redis blacklist to prevent reuse."""
        import json
        from datetime import datetime, timezone
        
        r = await get_redis()
        
        # Blacklist access token
        access_payload = decode_token(access_token)
        if access_payload:
            exp = access_payload.get("exp", 0)
            ttl = max(0, int(exp - datetime.now(timezone.utc).timestamp()))
            if ttl > 0:
                await r.setex(f"token:blacklist:{access_token}", ttl, "1")
        
        # Blacklist refresh token
        refresh_payload = decode_token(refresh_token)
        if refresh_payload:
            exp = refresh_payload.get("exp", 0)
            ttl = max(0, int(exp - datetime.now(timezone.utc).timestamp()))
            if ttl > 0:
                await r.setex(f"token:blacklist:{refresh_token}", ttl, "1")
        
        return {"message": "Logged out successfully"}

    async def is_token_blacklisted(self, token: str) -> bool:
        """Check if a token is in the blacklist."""
        r = await get_redis()
        return await r.exists(f"token:blacklist:{token}")

    async def create_user(
        self,
        db: AsyncSession,
        email: str,
        password: str,
        full_name: str,
        role: UserRole = UserRole.AGENT,
        tenant_id: Optional[str] = None,
    ) -> dict:
        """Create a new user with hashed password."""
        stmt = select(User).where(User.email == email, User.is_deleted == False)
        result = await db.execute(stmt)
        if result.scalar_one_or_none():
            raise AppException(ErrorCode.EMAIL_ALREADY_EXISTS, "Email already registered")

        user = User(
            email=email,
            hashed_password=hash_password(password),
            full_name=full_name,
            role=role,
            is_active=True,
            tenant_id=tenant_id,
        )

        db.add(user)
        await db.flush()
        await db.refresh(user)

        return {
            "id": str(user.id),
            "email": user.email,
            "full_name": user.full_name,
            "role": _role_value(user.role),
        }


auth_service = AuthService()
