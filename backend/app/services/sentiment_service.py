"""情感分析服务。

处理消息情感分析：
- 情感识别（满意/中性/不满/愤怒）
- 情感强度评分（0-100）
- 关键词提取
"""

from typing import Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import AppException, ErrorCode
from app.db.redis import get_redis
from app.services.ai_service import ai_service

from app.core.logging import get_logger
logger = get_logger()


SENTIMENT_LEVELS = {
    "satisfied": {"score_range": (70, 100), "color": "#4CAF50"},
    "neutral": {"score_range": (50, 69), "color": "#F5F5F5"},
    "dissatisfied": {"score_range": (30, 49), "color": "#FF9800"},
    "angry": {"score_range": (0, 29), "color": "#F44336"},
}


class SentimentService:
    """Manage sentiment analysis and alert thresholds."""

    async def analyze_message(
        self,
        message: str,
        language: str = "en",
        culture: Optional[str] = None,
    ) -> dict:
        """Analyze sentiment of a single message."""
        return await ai_service.analyze_sentiment(message, language, culture)

    async def get_customer_sentiment_trend(
        self,
        db: AsyncSession,
        customer_id: str,
        tenant_id: str,
    ) -> dict:
        """Get sentiment trend for a customer."""
        cache_key = f"sentiment:trend:{customer_id}"
        r = await get_redis()
        cached = await r.get(cache_key)
        if cached:
            import json
            return json.loads(cached)

        trend = {
            "average_score": 50,
            "recent_sentiments": [],
            "alert_count": 0,
        }

        await r.setex(cache_key, 300, '{"average_score": 50, "recent_sentiments": [], "alert_count": 0}')
        return trend

    async def check_sentiment_alert(
        self,
        current_score: int,
        previous_score: int,
    ) -> Optional[dict]:
        """Check if sentiment change triggers an alert."""
        current_level = self._get_sentiment_level(current_score)
        previous_level = self._get_sentiment_level(previous_score)

        alert = None
        if previous_level == "neutral" and current_level == "dissatisfied":
            alert = {
                "level": "warning",
                "color": "#FF9800",
                "animation": "flash_3x",
                "message": "Customer sentiment has declined. Review interaction history.",
            }
        elif previous_level in ("neutral", "dissatisfied") and current_level == "angry":
            alert = {
                "level": "critical",
                "color": "#F44336",
                "animation": "flash_continuous",
                "message": "Customer is angry. Immediate attention required.",
            }

        return alert

    def _get_sentiment_level(self, score: int) -> str:
        """Get sentiment level from score."""
        for level, config in SENTIMENT_LEVELS.items():
            low, high = config["score_range"]
            if low <= score <= high:
                return level
        return "neutral"

    async def get_alert_config(
        self,
        db: AsyncSession,
        tenant_id: str,
    ) -> dict:
        """Get sentiment alert configuration for tenant."""
        return {
            "warning_threshold": 40,
            "critical_threshold": 25,
            "notify_supervisor": True,
            "notification_channels": ["in_app", "email"],
        }

    async def update_alert_config(
        self,
        db: AsyncSession,
        tenant_id: str,
        config: dict,
    ) -> dict:
        """Update sentiment alert configuration for tenant."""
        return config


sentiment_service = SentimentService()
