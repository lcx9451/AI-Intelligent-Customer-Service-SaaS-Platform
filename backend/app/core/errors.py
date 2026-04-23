"""错误码和异常定义。

提供统一的错误处理机制：
- ErrorCode：枚举所有业务错误码
- AppException：应用级异常类
- register_exception_handlers：注册全局异常处理器

错误码分类：
- 1xxx：认证授权错误
- 2xxx：资源操作错误
- 3xxx：AI 服务错误
- 4xxx：业务逻辑错误
- 5xxx：系统错误
"""

from enum import IntEnum


class AppException(Exception):
    """Application-level exception with error code and message."""

    def __init__(self, code: int, message: str, details: list | None = None):
        self.code = code
        self.message = message
        self.details = details or []
        super().__init__(message)


class ErrorCode(IntEnum):
    """Application error codes following the /api/v1 specification."""

    SUCCESS = 0

    MISSING_PARAMETER = 40001
    INVALID_PARAMETER_FORMAT = 40002
    PARAMETER_VALUE_OUT_OF_RANGE = 40003
    BUSINESS_RULE_VALIDATION_FAILED = 40004
    INVALID_PARAMETER = 40005
    EMAIL_ALREADY_EXISTS = 40006

    TOKEN_EXPIRED = 40101
    TOKEN_INVALID = 40102
    API_KEY_INVALID = 40103
    INVALID_CREDENTIALS = 40104
    ACCOUNT_DISABLED = 40105

    PERMISSION_DENIED = 40301
    DATA_ISOLATION_RESTRICTED = 40302

    RESOURCE_NOT_FOUND = 40401

    RESOURCE_STATE_CONFLICT = 40901

    RATE_LIMIT_EXCEEDED = 42901

    INTERNAL_SERVER_ERROR = 50001
    DATABASE_OPERATION_FAILED = 50002

    AI_MODEL_CALL_FAILED = 50201
    THIRD_PARTY_API_CALL_FAILED = 50202

    SERVICE_DEGRADED = 50301
    SERVICE_UNDER_MAINTENANCE = 50302


ERROR_CODE_MESSAGES: dict[ErrorCode, str] = {
    ErrorCode.SUCCESS: "Success",
    ErrorCode.MISSING_PARAMETER: "Missing required parameter",
    ErrorCode.INVALID_PARAMETER_FORMAT: "Invalid parameter format",
    ErrorCode.PARAMETER_VALUE_OUT_OF_RANGE: "Parameter value out of range",
    ErrorCode.BUSINESS_RULE_VALIDATION_FAILED: "Business rule validation failed",
    ErrorCode.INVALID_PARAMETER: "Invalid parameter",
    ErrorCode.EMAIL_ALREADY_EXISTS: "Email already registered",
    ErrorCode.TOKEN_EXPIRED: "Access token has expired",
    ErrorCode.TOKEN_INVALID: "Invalid access token",
    ErrorCode.API_KEY_INVALID: "Invalid API key",
    ErrorCode.INVALID_CREDENTIALS: "Invalid email or password",
    ErrorCode.ACCOUNT_DISABLED: "Account is disabled",
    ErrorCode.PERMISSION_DENIED: "Insufficient permissions",
    ErrorCode.DATA_ISOLATION_RESTRICTED: "Access restricted by data isolation policy",
    ErrorCode.RESOURCE_NOT_FOUND: "Resource not found",
    ErrorCode.RESOURCE_STATE_CONFLICT: "Resource state conflict",
    ErrorCode.RATE_LIMIT_EXCEEDED: "API call rate limit exceeded",
    ErrorCode.INTERNAL_SERVER_ERROR: "Internal server error",
    ErrorCode.DATABASE_OPERATION_FAILED: "Database operation failed",
    ErrorCode.AI_MODEL_CALL_FAILED: "AI model call failed",
    ErrorCode.THIRD_PARTY_API_CALL_FAILED: "Third-party API call failed",
    ErrorCode.SERVICE_DEGRADED: "Service is currently degraded",
    ErrorCode.SERVICE_UNDER_MAINTENANCE: "Service is under maintenance",
}
