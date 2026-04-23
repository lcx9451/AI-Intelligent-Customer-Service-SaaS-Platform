"""Tests for error codes and exceptions."""

import pytest
from app.core.errors import ErrorCode, ERROR_CODE_MESSAGES, AppException


class TestErrorCode:

    def test_success_is_zero(self):
        assert ErrorCode.SUCCESS == 0

    def test_client_error_codes(self):
        assert ErrorCode.MISSING_PARAMETER == 40001

    def test_auth_error_codes(self):
        assert ErrorCode.TOKEN_EXPIRED == 40101
        assert ErrorCode.INVALID_CREDENTIALS == 40104

    def test_permission_error(self):
        assert ErrorCode.PERMISSION_DENIED == 40301

    def test_server_error_codes(self):
        assert ErrorCode.INTERNAL_SERVER_ERROR == 50001

    def test_all_codes_have_messages(self):
        for code in ErrorCode:
            assert code in ERROR_CODE_MESSAGES
            assert len(ERROR_CODE_MESSAGES[code]) > 0


class TestAppException:

    def test_basic(self):
        e = AppException(40001, "Missing param")
        assert e.code == 40001 and e.message == "Missing param" and e.details == []

    def test_with_details(self):
        e = AppException(40004, "Validation failed", [{"field": "email"}])
        assert e.details == [{"field": "email"}]

    def test_is_exception(self):
        assert isinstance(AppException(50001, "Err"), Exception)
