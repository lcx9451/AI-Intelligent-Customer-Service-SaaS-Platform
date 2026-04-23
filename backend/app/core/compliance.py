"""合规 API 路由。

端点：
- GET /compliance/settings - 获取合规设置
- PUT /compliance/settings - 更新合规设置
"""

import re
from datetime import datetime, timezone
from typing import Any

PII_PATTERNS = {
    "email": re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}"),
    "phone_us": re.compile(r"\b\d{3}[-.]?\d{3}[-.]?\d{4}\b"),
    "phone_cn": re.compile(r"\b1[3-9]\d{9}\b"),
    "ssn": re.compile(r"\b\d{3}-\d{2}-\d{4}\b"),
}


def mask_email(email: str) -> str:
    """Mask email for logging: user@example.com -> u***@example.com."""
    if "@" not in email:
        return "***"
    local, domain = email.split("@", 1)
    if len(local) <= 1:
        masked = local
    else:
        masked = local[0] + "***"
    return f"{masked}@{domain}"


def mask_phone(phone: str) -> str:
    """Mask phone for logging: 13812345678 -> 138****5678."""
    if len(phone) < 7:
        return "***"
    return phone[:3] + "****" + phone[-4:]


def mask_pii(data: dict[str, Any], fields: list[str] | None = None) -> dict[str, Any]:
    """Mask PII fields in a dictionary."""
    if fields is None:
        fields = ["email", "phone", "address", "ssn"]

    masked = dict(data)
    for field in fields:
        if field in masked and masked[field]:
            value = str(masked[field])
            if "email" in field.lower() and "@" in value:
                masked[field] = mask_email(value)
            elif "phone" in field.lower():
                masked[field] = mask_phone(value)
            else:
                masked[field] = "***"
    return masked


def is_data_retention_expired(
    created_at: datetime,
    retention_days: int = 2555,
) -> bool:
    """Check if data retention period has expired (default 7 years for compliance)."""
    cutoff = datetime.now(timezone.utc).replace(microsecond=0)
    age_days = (cutoff - created_at).days
    return age_days > retention_days


def validate_data_export_request(
    user_id: str,
    requestor_id: str,
) -> bool:
    """Validate that user can export their own data (GDPR right)."""
    return user_id == requestor_id


def validate_data_delete_request(
    user_id: str,
    requestor_id: str,
) -> bool:
    """Validate that user can delete their own data (GDPR right to be forgotten)."""
    return user_id == requestor_id
