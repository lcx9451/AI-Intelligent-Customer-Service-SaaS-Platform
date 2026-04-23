"""Security utilities: JWT RS256 tokens and password hashing."""

import time
import os
import stat
from datetime import datetime, timedelta, timezone
from pathlib import Path

import jwt
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from passlib.context import CryptContext

from app.core.config import get_settings

settings = get_settings()

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


# Lazy-loaded RSA keys
_private_key = None
_public_key = None


def _validate_key_permissions(filepath: Path) -> bool:
    """Validate that key file has restrictive permissions (owner-only)."""
    if not filepath.exists():
        return True
    
    file_stat = os.stat(filepath)
    mode = file_stat.st_mode
    
    # Check if group or others have read/write access
    if mode & (stat.S_IRGRP | stat.S_IWGRP | stat.S_IROTH | stat.S_IWOTH):
        from app.core.logging import get_logger
        logger = get_logger()
        logger.warning(
            "⚠️  Key file %s has insecure permissions. "
            "Setting to owner-only read/write.",
            filepath
        )
        os.chmod(filepath, stat.S_IRUSR | stat.S_IWUSR)
        return False
    return True


def _get_private_key():
    """Load or generate RSA private key for RS256 signing."""
    global _private_key
    if _private_key is not None:
        return _private_key

    if settings.rsa_private_key_path:
        key_path = Path(settings.rsa_private_key_path)
        _validate_key_permissions(key_path)
        with open(key_path, "rb") as f:
            _private_key = serialization.load_pem_private_key(
                f.read(), password=None, backend=default_backend()
            )
    else:
        # Generate a new RSA key pair for development
        _private_key = rsa.generate_private_key(
            public_exponent=65537, key_size=2048, backend=default_backend()
        )
        # Save for reuse
        _save_private_key(_private_key)
    return _private_key


def _get_public_key():
    """Load or derive RSA public key for RS256 verification."""
    global _public_key
    if _public_key is not None:
        return _public_key

    if settings.rsa_public_key_path:
        pub_path = Path(settings.rsa_public_key_path)
        with open(pub_path, "rb") as f:
            _public_key = serialization.load_pem_public_key(
                f.read(), backend=default_backend()
            )
    else:
        _public_key = _get_private_key().public_key()
    return _public_key


def _save_private_key(private_key) -> None:
    """Save generated RSA private key to disk for reuse with secure permissions."""
    if settings.app_env == "development" and not settings.rsa_private_key_path:
        pem = private_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=serialization.NoEncryption(),
        )
        key_path = settings.dev_rsa_key_path
        key_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Write with secure permissions (owner-only read/write)
        fd = os.open(key_path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, stat.S_IRUSR | stat.S_IWUSR)
        try:
            os.write(fd, pem)
        finally:
            os.close(fd)
        
        # Also save public key
        pub_pem = private_key.public_key().public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo,
        )
        pub_path = settings.dev_rsa_pub_path
        with open(pub_path, "wb") as f:
            f.write(pub_pem)


def rotate_keys() -> dict:
    """Generate new RSA key pair and save to disk.
    
    Returns:
        dict with new key paths and fingerprints
    """
    new_private_key = rsa.generate_private_key(
        public_exponent=65537, key_size=2048, backend=default_backend()
    )
    
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    old_key_path = settings.dev_rsa_key_path
    
    # Backup old key if exists
    if old_key_path.exists():
        backup_path = old_key_path.parent / f"dev_private_{timestamp}.pem.bak"
        old_key_path.rename(backup_path)
    
    # Save new key
    global _private_key, _public_key
    _private_key = None
    _public_key = None
    _save_private_key(new_private_key)
    
    return {
        "new_key_path": str(settings.dev_rsa_key_path),
        "backup_path": str(old_key_path.parent / f"dev_private_{timestamp}.pem.bak") if old_key_path.exists() else None,
        "rotated_at": datetime.now(timezone.utc).isoformat(),
    }


def hash_password(password: str) -> str:
    """Hash a password using bcrypt."""
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its bcrypt hash."""
    return pwd_context.verify(plain_password, hashed_password)


def create_access_token(data: dict, expires_delta: timedelta | None = None) -> str:
    """Create a JWT access token using RS256."""
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + (
        expires_delta or timedelta(seconds=settings.access_token_expire_seconds)
    )
    to_encode.update({
        "exp": expire,
        "iat": int(time.time()),
        "type": "access",
    })
    return jwt.encode(to_encode, _get_private_key(), algorithm="RS256")


def create_refresh_token(data: dict, expires_delta: timedelta | None = None) -> str:
    """Create a JWT refresh token using RS256."""
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + (
        expires_delta or timedelta(seconds=settings.refresh_token_expire_seconds)
    )
    to_encode.update({
        "exp": expire,
        "iat": int(time.time()),
        "type": "refresh",
    })
    return jwt.encode(to_encode, _get_private_key(), algorithm="RS256")


def decode_token(token: str) -> dict | None:
    """Decode and validate a JWT RS256 token. Returns None if invalid."""
    try:
        payload = jwt.decode(token, _get_public_key(), algorithms=["RS256"])
        return payload
    except (jwt.ExpiredSignatureError, jwt.InvalidTokenError, jwt.DecodeError):
        return None
