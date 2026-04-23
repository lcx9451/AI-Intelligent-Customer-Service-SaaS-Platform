"""Webhook 工具函数。

提供 Webhook 发送功能：
- HTTP POST 请求
- 重试机制
- 超时处理
"""

import hmac
import hashlib
import time
from typing import Optional


def generate_webhook_signature(payload: bytes, secret: str, timestamp: Optional[int] = None) -> str:
    """Generate HMAC-SHA256 signature for webhook payload."""
    ts = timestamp or int(time.time())
    message = f"{ts}.{payload.decode('utf-8')}"
    signature = hmac.new(secret.encode(), message.encode(), hashlib.sha256).hexdigest()
    return f"t={ts},s={signature}"


def verify_webhook_signature(payload: bytes, signature_header: str, secret: str, tolerance_seconds: int = 300) -> bool:
    """Verify webhook signature with timestamp tolerance."""
    try:
        parts = dict(p.split("=") for p in signature_header.split(","))
        timestamp = int(parts.get("t", 0))
        signature = parts.get("s", "")

        if abs(time.time() - timestamp) > tolerance_seconds:
            return False

        expected = generate_webhook_signature(payload, secret, timestamp).split(",")[1]
        return hmac.compare_digest(signature, expected.split("=")[1])
    except Exception:
        return False
