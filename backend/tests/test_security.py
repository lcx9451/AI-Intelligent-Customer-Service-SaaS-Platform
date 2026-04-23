"""Tests for security utilities."""

import pytest
from app.core.security import hash_password, verify_password, create_access_token, create_refresh_token, decode_token


class TestPasswordHashing:
    def test_hash_and_verify(self):
        pw = "Test1234!"
        hashed = hash_password(pw)
        assert verify_password(pw, hashed)

    def test_wrong_password_fails(self):
        hashed = hash_password("Test1234!")
        assert not verify_password("WrongPass", hashed)

    def test_hash_is_not_plaintext(self):
        pw = "Test1234!"
        hashed = hash_password(pw)
        assert hashed != pw
        assert "$2b$" in hashed  # bcrypt prefix

    def test_different_hashes_for_same_password(self):
        hashed1 = hash_password("Same123!")
        hashed2 = hash_password("Same123!")
        # bcrypt uses random salt, so hashes differ
        assert hashed1 != hashed2
        # But both should verify
        assert verify_password("Same123!", hashed1)
        assert verify_password("Same123!", hashed2)


class TestJWTToken:
    def test_create_and_decode_access_token(self):
        payload = {"sub": "user123", "role": "agent"}
        token = create_access_token(payload)
        decoded = decode_token(token)
        assert decoded is not None
        assert decoded["sub"] == "user123"
        assert decoded["role"] == "agent"
        assert "exp" in decoded

    def test_create_and_decode_refresh_token(self):
        payload = {"sub": "user123", "jti": "token_id_123"}
        token = create_refresh_token(payload)
        decoded = decode_token(token)
        assert decoded is not None
        assert decoded["sub"] == "user123"
        assert decoded["jti"] == "token_id_123"

    def test_expired_token_returns_none(self):
        from datetime import timedelta
        token = create_access_token({"sub": "user123"}, expires_delta=timedelta(seconds=-1))
        decoded = decode_token(token)
        assert decoded is None

    def test_invalid_token_returns_none(self):
        assert decode_token("invalid.token.here") is None

    def test_tampered_token_returns_none(self):
        token = create_access_token({"sub": "user123"})
        tampered = token[:-5] + "XXXXX"
        assert decode_token(tampered) is None

    def test_custom_expiry(self):
        from datetime import timedelta
        t = create_access_token({"sub": "user123"}, expires_delta=timedelta(seconds=60))
        d = decode_token(t)
        assert d is not None and d["exp"] is not None
