"""Tests for auth service."""

import pytest
from unittest.mock import AsyncMock, MagicMock
from app.services.auth_service import AuthService
from app.core.errors import AppException, ErrorCode
from app.models.user import User, UserRole
from app.core.security import hash_password, create_refresh_token, create_access_token


@pytest.fixture
def auth_service():
    return AuthService()


class TestAuthenticate:

    @pytest.mark.asyncio
    async def test_success(self, auth_service, mock_db_session):
        user = MagicMock()
        user.id = "u1"; user.email = "t@e.com"; user.full_name = "Test"; user.role = UserRole.AGENT
        user.is_active = True; user.tenant_id = "t1"; user.hashed_password = hash_password("P123456!")
        result_mock = MagicMock(); result_mock.scalar_one_or_none.return_value = user
        mock_db_session.execute = AsyncMock(return_value=result_mock)

        r = await auth_service.authenticate(mock_db_session, "t@e.com", "P123456!")
        assert "access_token" in r and "refresh_token" in r and r["token_type"] == "Bearer"

    @pytest.mark.asyncio
    async def test_invalid_password(self, auth_service, mock_db_session):
        user = MagicMock(); user.hashed_password = hash_password("Correct1!")
        result_mock = MagicMock(); result_mock.scalar_one_or_none.return_value = user
        mock_db_session.execute = AsyncMock(return_value=result_mock)

        with pytest.raises(AppException) as exc:
            await auth_service.authenticate(mock_db_session, "t@e.com", "Wrong1!")
        assert exc.value.code == ErrorCode.INVALID_CREDENTIALS

    @pytest.mark.asyncio
    async def test_not_found(self, auth_service, mock_db_session):
        result_mock = MagicMock(); result_mock.scalar_one_or_none.return_value = None
        mock_db_session.execute = AsyncMock(return_value=result_mock)

        with pytest.raises(AppException) as exc:
            await auth_service.authenticate(mock_db_session, "x@e.com", "P123456!")
        assert exc.value.code == ErrorCode.INVALID_CREDENTIALS

    @pytest.mark.asyncio
    async def test_disabled(self, auth_service, mock_db_session):
        user = MagicMock(); user.hashed_password = hash_password("P123456!"); user.is_active = False
        result_mock = MagicMock(); result_mock.scalar_one_or_none.return_value = user
        mock_db_session.execute = AsyncMock(return_value=result_mock)

        with pytest.raises(AppException) as exc:
            await auth_service.authenticate(mock_db_session, "t@e.com", "P123456!")
        assert exc.value.code == ErrorCode.ACCOUNT_DISABLED


class TestRefreshTokens:

    @pytest.mark.asyncio
    async def test_success(self, auth_service, mock_db_session):
        token = create_refresh_token({"sub": "u1", "email": "t@e.com", "role": "agent"})
        user = MagicMock(); user.id = "u1"; user.email = "t@e.com"; user.role = UserRole.AGENT
        user.is_active = True; user.tenant_id = "t1"
        result_mock = MagicMock(); result_mock.scalar_one_or_none.return_value = user
        mock_db_session.execute = AsyncMock(return_value=result_mock)

        r = await auth_service.refresh_tokens(mock_db_session, token)
        assert "access_token" in r and "refresh_token" in r

    @pytest.mark.asyncio
    async def test_invalid_token(self, auth_service, mock_db_session):
        with pytest.raises(AppException) as exc:
            await auth_service.refresh_tokens(mock_db_session, "invalid.token")
        assert exc.value.code == ErrorCode.TOKEN_INVALID

    @pytest.mark.asyncio
    async def test_access_token_not_refresh(self, auth_service, mock_db_session):
        t = create_access_token({"sub": "u1"})
        with pytest.raises(AppException) as exc:
            await auth_service.refresh_tokens(mock_db_session, t)
        assert exc.value.code == ErrorCode.TOKEN_INVALID
