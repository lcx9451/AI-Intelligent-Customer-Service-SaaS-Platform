"""Async Redis client with auto environment detection and graceful fallback."""

from typing import Any

import redis.asyncio as aioredis
from app.core.config import get_settings

from app.core.logging import get_logger
logger = get_logger()

settings = get_settings()

# Redis client - will be lazily initialized
_redis_client: Any = None
_redis_available: bool = False


class RedisMock:
    """Mock Redis client for local development fallback."""
    
    _store: dict = {}
    
    async def ping(self) -> bool:
        return True
    
    async def get(self, key: str) -> Any:
        return self._store.get(key)
    
    async def set(self, key: str, value: Any, ex: int = None) -> bool:
        self._store[key] = value
        return True
    
    async def delete(self, *keys: str) -> int:
        count = 0
        for key in keys:
            if key in self._store:
                del self._store[key]
                count += 1
        return count
    
    async def exists(self, *keys: str) -> int:
        return sum(1 for k in keys if k in self._store)
    
    async def expire(self, key: str, seconds: int) -> bool:
        return key in self._store
    
    async def ttl(self, key: str) -> int:
        return -1 if key in self._store else -2
    
    async def keys(self, pattern: str = "*") -> list:
        import fnmatch
        return [k for k in self._store.keys() if fnmatch.fnmatch(k, pattern)]
    
    async def hget(self, name: str, key: str) -> Any:
        data = self._store.get(name, {})
        if isinstance(data, dict):
            return data.get(key)
        return None
    
    async def hset(self, name: str, mapping: dict = None, **kwargs) -> int:
        if name not in self._store:
            self._store[name] = {}
        if mapping:
            self._store[name].update(mapping)
        if kwargs:
            self._store[name].update(kwargs)
        return len(mapping or {}) + len(kwargs)
    
    async def hgetall(self, name: str) -> dict:
        data = self._store.get(name, {})
        return data if isinstance(data, dict) else {}
    
    async def hdel(self, name: str, *keys: str) -> int:
        data = self._store.get(name, {})
        if not isinstance(data, dict):
            return 0
        count = 0
        for key in keys:
            if key in data:
                del data[key]
                count += 1
        return count
    
    async def sadd(self, name: str, *values: Any) -> int:
        if name not in self._store:
            self._store[name] = set()
        if not isinstance(self._store[name], set):
            self._store[name] = set()
        before = len(self._store[name])
        self._store[name].update(values)
        return len(self._store[name]) - before
    
    async def smembers(self, name: str) -> set:
        data = self._store.get(name, set())
        return data if isinstance(data, set) else set()
    
    async def srem(self, name: str, *values: Any) -> int:
        data = self._store.get(name, set())
        if not isinstance(data, set):
            return 0
        before = len(data)
        data.difference_update(values)
        return before - len(data)
    
    async def lpush(self, name: str, *values: Any) -> int:
        if name not in self._store:
            self._store[name] = []
        for v in reversed(values):
            self._store[name].insert(0, v)
        return len(self._store[name])
    
    async def rpush(self, name: str, *values: Any) -> int:
        if name not in self._store:
            self._store[name] = []
        self._store[name].extend(values)
        return len(self._store[name])
    
    async def lpop(self, name: str) -> Any:
        data = self._store.get(name, [])
        if isinstance(data, list) and data:
            return data.pop(0)
        return None
    
    async def llen(self, name: str) -> int:
        data = self._store.get(name, [])
        return len(data) if isinstance(data, list) else 0
    
    async def incr(self, name: str, amount: int = 1) -> int:
        current = int(self._store.get(name, 0))
        self._store[name] = current + amount
        return self._store[name]
    
    async def decr(self, name: str, amount: int = 1) -> int:
        return await self.incr(name, -amount)
    
    async def aclose(self):
        pass


async def _init_redis():
    """Initialize Redis client based on environment."""
    global _redis_client, _redis_available
    
    if _redis_client is not None:
        return _redis_client
    
    if not settings.redis_enabled:
        logger.info("📦 Redis disabled (local mode)")
        _redis_client = RedisMock()
        _redis_available = False
        return _redis_client
    
    try:
        _redis_client = aioredis.from_url(
            settings.redis_url,
            decode_responses=True,
            max_connections=settings.redis_pool_size,
            socket_timeout=5,
            socket_connect_timeout=5,
            retry_on_timeout=True,
        )
        await _redis_client.ping()
        _redis_available = True
        logger.info(f"✅ Redis connected: {settings.redis_url}")
    except Exception as e:
        logger.warning(f"⚠️  Redis unavailable ({e}), using in-memory fallback")
        _redis_client = RedisMock()
        _redis_available = False
    
    return _redis_client


async def get_redis() -> Any:
    """Get Redis client instance (auto-initializes on first call)."""
    return await _init_redis()


def is_redis_available() -> bool:
    """Check if real Redis is available (not mock)."""
    return _redis_available


async def close_redis():
    """Close Redis connection."""
    global _redis_client, _redis_available
    if _redis_client:
        await _redis_client.aclose()
        _redis_client = None
        _redis_available = False
