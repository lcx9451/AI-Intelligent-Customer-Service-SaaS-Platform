"""Pytest configuration and shared fixtures."""

import pytest
from unittest.mock import AsyncMock
from httpx import ASGITransport, AsyncClient

from app.main import create_app


@pytest.fixture(scope="session")
def app():
    return create_app()


@pytest.fixture
async def async_client(app):
    from httpx import ASGITransport
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client


@pytest.fixture
def mock_db_session():
    return AsyncMock()


@pytest.fixture
def sample_user_data():
    return {"email": "test@example.com", "password": "TestPass123!", "full_name": "Test User", "role": "agent"}


@pytest.fixture
def sample_session_data():
    return {"customer_id": "cust_test_001", "language": "de", "channel": "whatsapp"}


@pytest.fixture
def sample_ticket_data():
    return {"customer_id": "cust_test_001", "title": "Order tracking issue", "description": "Package not arrived.", "category": "logistics", "priority": "p1"}
