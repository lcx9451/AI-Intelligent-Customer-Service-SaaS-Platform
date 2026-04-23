"""Tests for response schemas."""

import pytest
from datetime import datetime
from app.schemas.common import success_response, error_response, PaginationResponse, APIResponse, ErrorResponseDetail


class TestSuccessResponse:

    def test_basic(self):
        r = success_response()
        assert r["code"] == 0 and r["message"] == "success" and r["data"] is None

    def test_with_data(self):
        r = success_response(data={"id": "123"})
        assert r["data"] == {"id": "123"}

    def test_request_id(self):
        r = success_response(request_id="req_abc")
        assert r["request_id"] == "req_abc"

    def test_timestamp_iso(self):
        r = success_response()
        datetime.fromisoformat(r["timestamp"])


class TestErrorResponse:

    def test_basic(self):
        r = error_response(code=40001, message="Missing param")
        assert r["code"] == 40001 and r["data"] is None

    def test_with_errors(self):
        r = error_response(code=40004, message="Validation failed", errors=[{"field": "email"}])
        assert r["errors"] == [{"field": "email"}]


class TestPaginationResponse:

    def test_creation(self):
        p = PaginationResponse(page=1, limit=20, total=100, has_next=True, has_prev=False)
        assert p.page == 1 and p.total == 100

    def test_invalid_page(self):
        with pytest.raises(Exception):
            PaginationResponse(page=0, limit=20, total=100, has_next=False, has_prev=False)


class TestAPIResponseModel:

    def test_default(self):
        r = APIResponse()
        assert r.code == 0

    def test_with_errors(self):
        r = APIResponse(code=40001, message="Missing", errors=[ErrorResponseDetail(field="email", message="required", code="required")])
        assert r.errors[0].field == "email"
