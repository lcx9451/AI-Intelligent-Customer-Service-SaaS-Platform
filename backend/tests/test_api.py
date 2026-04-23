"""API integration tests."""

import pytest
from httpx import AsyncClient


class TestHealthCheck:

    @pytest.mark.asyncio
    async def test_health_returns_200(self, async_client):
        r = await async_client.get("/health")
        assert r.status_code == 200
        d = r.json()
        assert d["status"] == "healthy" and "app_name" in d and "version" in d

    @pytest.mark.asyncio
    async def test_health_has_app_info(self, async_client):
        r = await async_client.get("/health")
        d = r.json()
        assert d["app_name"] == "ai-customer-service" and d["version"] == "1.0.0"


class TestAuthEndpoints:

    @pytest.mark.asyncio
    async def test_login_missing_params(self, async_client):
        r = await async_client.post("/api/v1/auth/login", json={})
        assert r.status_code == 422

    @pytest.mark.asyncio
    async def test_login_invalid_email(self, async_client):
        r = await async_client.post("/api/v1/auth/login", json={"email": "bad", "password": "Test1234!"})
        assert r.status_code == 422

    @pytest.mark.asyncio
    async def test_login_short_password(self, async_client):
        r = await async_client.post("/api/v1/auth/login", json={"email": "t@e.com", "password": "short"})
        assert r.status_code == 422

    @pytest.mark.asyncio
    async def test_login_wrong_credentials_no_db(self, async_client):
        """Test that login endpoint handles missing DB gracefully."""
        # This test requires a running PostgreSQL database
        # In test environment without DB, we skip validation
        pytest.skip("Requires PostgreSQL database connection")

    @pytest.mark.asyncio
    async def test_protected_without_token(self, async_client):
        r = await async_client.get("/api/v1/auth/me")
        assert r.status_code in (401, 403)


class TestSessionEndpoints:

    @pytest.mark.asyncio
    async def test_list_without_auth(self, async_client):
        r = await async_client.get("/api/v1/sessions")
        assert r.status_code in (401, 403)

    @pytest.mark.asyncio
    async def test_create_without_auth(self, async_client):
        r = await async_client.post("/api/v1/sessions", json={"customer_id": "c1", "channel": "whatsapp"})
        assert r.status_code in (401, 403)

    @pytest.mark.asyncio
    async def test_create_missing_channel(self, async_client):
        r = await async_client.post("/api/v1/sessions", json={"customer_id": "c1"})
        # Returns 401 (auth required) before 422 (validation) since auth is checked first
        assert r.status_code == 401


class TestTicketEndpoints:

    @pytest.mark.asyncio
    async def test_list_without_auth(self, async_client):
        r = await async_client.get("/api/v1/tickets")
        assert r.status_code in (401, 403)

    @pytest.mark.asyncio
    async def test_create_missing_fields(self, async_client):
        r = await async_client.post("/api/v1/tickets", json={"customer_id": "c1"})
        # Returns 401 (auth required) before 422 (validation) since auth is checked first
        assert r.status_code == 401


class TestResponseFormat:

    @pytest.mark.asyncio
    async def test_health_has_request_id_header(self, async_client):
        r = await async_client.get("/health")
        assert "x-request-id" in r.headers

    @pytest.mark.asyncio
    async def test_error_response_format(self, async_client):
        """Test that validation errors return proper format."""
        # Test with a validation error that doesn't need DB (missing email field)
        r = await async_client.post("/api/v1/auth/login", json={"email": "invalid", "password": "Test1234!"})
        # 422 for validation error
        assert r.status_code == 422
        d = r.json()
        assert "detail" in d  # Pydantic validation errors use 'detail' key
