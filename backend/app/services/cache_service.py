"""缓存服务。

提供 Redis 缓存封装：
- 缓存读写
- 缓存过期
- 缓存键管理
"""

import hashlib
import json
import random
from typing import Any, Optional

import redis.asyncio as aioredis

from app.core.config import get_settings

settings = get_settings()

redis_client = aioredis.from_url(
    settings.redis_url,
    decode_responses=True,
    max_connections=settings.redis_pool_size,
    socket_timeout=5,
    socket_connect_timeout=5,
    retry_on_timeout=True,
)

NULL_SENTINEL = "__NULL__"


class CacheService:
    """Redis cache service with anti-avalanche and anti-penetration."""

    NULL_SENTINEL = "__NULL__"
    TTL_SESSION_CONTEXT = 1800
    TTL_CUSTOMER_PROFILE = 3600
    TTL_TRANSLATION = 86400
    TTL_NULL_CACHE = 60

    @staticmethod
    def _apply_jitter(ttl: int, jitter_pct: float = 0.2) -> int:
        jitter = int(ttl * jitter_pct * (random.random() * 2 - 1))
        return max(1, ttl + jitter)

    @staticmethod
    def session_context_key(session_id: str) -> str:
        return f"session:{session_id}:context"

    @staticmethod
    def customer_profile_key(customer_id: str) -> str:
        return f"customer:{customer_id}:profile"

    @staticmethod
    def translation_key(src_lang: str, tgt_lang: str, text: str) -> str:
        text_hash = hashlib.md5(text.encode()).hexdigest()[:12]
        return f"translation:{src_lang}:{tgt_lang}:{text_hash}"

    @staticmethod
    async def get(key: str) -> Optional[Any]:
        """Get value from cache. Returns None if not found."""
        value = await redis_client.get(key)
        if value == NULL_SENTINEL:
            return None
        if value:
            return json.loads(value)
        return None

    @staticmethod
    async def set(
        key: str,
        value: Any,
        ttl: int = 300,
        jitter_pct: float = 0.2,
    ) -> bool:
        """Set value in cache with jitter TTL to prevent cache avalanche."""
        if value is None:
            value = NULL_SENTINEL
        else:
            value = json.dumps(value)

        actual_ttl = CacheService._apply_jitter(ttl, jitter_pct)
        return await redis_client.setex(key, actual_ttl, value)

    @staticmethod
    async def delete(key: str) -> bool:
        """Delete a key from cache."""
        return bool(await redis_client.delete(key))

    @staticmethod
    async def set_session_context(session_id: str, context: dict, ttl: int = 1800) -> bool:
        """Cache session context with 30min TTL."""
        return await CacheService.set(CacheService.session_context_key(session_id), context, ttl=ttl)

    @staticmethod
    async def get_session_context(session_id: str) -> Optional[dict]:
        """Get cached session context."""
        return await CacheService.get(CacheService.session_context_key(session_id))

    @staticmethod
    async def delete_session_context(session_id: str) -> bool:
        """Delete cached session context."""
        return await CacheService.delete(CacheService.session_context_key(session_id))

    @staticmethod
    async def set_customer_profile(customer_id: str, profile: dict, ttl: int = 3600) -> bool:
        """Cache customer profile with 1h TTL."""
        return await CacheService.set(CacheService.customer_profile_key(customer_id), profile, ttl=ttl)

    @staticmethod
    async def get_customer_profile(customer_id: str) -> Optional[dict]:
        """Get cached customer profile."""
        return await CacheService.get(CacheService.customer_profile_key(customer_id))

    @staticmethod
    async def acquire_lock(
        resource: str,
        timeout: int = 10,
        retry_times: int = 3,
        retry_delay: float = 0.1,
    ) -> Optional[str]:
        """Acquire a distributed lock using nx+ex atomic operation."""
        import uuid
        import asyncio
        lock_value = str(uuid.uuid4())
        lock_key = f"lock:{resource}"

        for _ in range(retry_times):
            acquired = await redis_client.set(lock_key, lock_value, nx=True, ex=timeout)
            if acquired:
                return lock_value
            await asyncio.sleep(retry_delay)

        return None

    @staticmethod
    async def release_lock(resource: str, lock_value: str) -> bool:
        """Release a distributed lock (only if the value matches)."""
        lock_key = f"lock:{resource}"
        script = """
        if redis.call("get", KEYS[1]) == ARGV[1] then
            return redis.call("del", KEYS[1])
        else
            return 0
        end
        """
        result = await redis_client.eval(script, 1, lock_key, lock_value)
        return bool(result)

    @staticmethod
    async def invalidate_prefix(prefix: str) -> int:
        """Delete all keys matching a prefix pattern."""
        cursor = 0
        deleted = 0
        while True:
            cursor, keys = await redis_client.scan(cursor, match=f"{prefix}*", count=100)
            if keys:
                deleted += await redis_client.delete(*keys)
            if cursor == 0:
                break
        return deleted


cache_service = CacheService()
