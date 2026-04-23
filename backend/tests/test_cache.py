"""Tests for cache service."""

import pytest
from app.services.cache_service import CacheService


class TestCacheJitter:

    def test_within_range(self):
        for _ in range(100):
            j = CacheService._apply_jitter(100, 0.2)
            assert 80 <= j <= 120

    def test_varies(self):
        results = {CacheService._apply_jitter(100, 0.2) for _ in range(50)}
        assert len(results) > 1


class TestCacheKeyHelpers:

    def test_session_key(self):
        assert CacheService.session_context_key("s1") == "session:s1:context"

    def test_customer_key(self):
        assert CacheService.customer_profile_key("c1") == "customer:c1:profile"

    def test_translation_deterministic(self):
        assert CacheService.translation_key("en", "de", "Hello") == CacheService.translation_key("en", "de", "Hello")

    def test_translation_different(self):
        assert CacheService.translation_key("en", "de", "Hello") != CacheService.translation_key("en", "de", "Bye")


class TestCacheConstants:

    def test_all_positive(self):
        assert CacheService.TTL_SESSION_CONTEXT > 0
        assert CacheService.TTL_CUSTOMER_PROFILE > 0
        assert CacheService.TTL_TRANSLATION > 0
        assert CacheService.TTL_NULL_CACHE > 0

    def test_null_cache_short(self):
        assert CacheService.TTL_NULL_CACHE < CacheService.TTL_CUSTOMER_PROFILE

    def test_null_sentinel(self):
        assert CacheService.NULL_SENTINEL == "__NULL__"
