"""限流器模块。

提供基于令牌桶算法的限流：
- TokenBucket：令牌桶实现
- 支持 IP 级别限流
- 支持用户级别限流

限流配置：
- 令牌生成速率（默认 10 个/秒）
- 最大令牌数（默认 100 个）
- 限流响应（HTTP 429）
"""

import time
from app.db.redis import get_redis

from app.core.logging import get_logger
logger = get_logger()


async def check_rate_limit(key: str, max_requests: int, window_seconds: int) -> bool:
    """Check if request is within rate limit.

    Uses Redis sorted set for sliding window rate limiting.
    Falls back to allowing all requests if Redis is unavailable.
    """
    try:
        r = await get_redis()
        now = time.time()
        window_start = now - window_seconds

        pipe = r.pipeline()
        pipe.zremrangebyscore(key, 0, window_start)
        pipe.zcard(key)
        pipe.zadd(key, {str(now): now})
        pipe.expire(key, window_seconds)
        results = await pipe.execute()

        current_count = results[1]
        return current_count < max_requests
    except Exception as e:
        logger.warning("Rate limiter failed, allowing request: %s", e)
        return True


async def get_rate_limit_remaining(key: str, max_requests: int, window_seconds: int) -> int:
    """Get remaining requests in current window."""
    try:
        r = await get_redis()
        now = time.time()
        window_start = now - window_seconds

        await r.zremrangebyscore(key, 0, window_start)
        current_count = await r.zcard(key)
        return max(0, max_requests - current_count)
    except Exception:
        return max_requests
