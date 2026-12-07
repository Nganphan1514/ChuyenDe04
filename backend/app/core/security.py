"""Security primitives: bcrypt password hashing, JWT tokens, and device API key hashing."""
from datetime import datetime, timedelta, timezone
import hashlib
import hmac
import secrets
from typing import Any, Dict

import bcrypt
import jwt

from backend.app.core.config import get_settings


def hash_password(plain_password: str) -> str:
    """Hash a plaintext password using bcrypt."""
    salt = bcrypt.gensalt(rounds=12)
    return bcrypt.hashpw(plain_password.encode("utf-8"), salt).decode("utf-8")


def verify_password(plain_password: str, password_hash: str) -> bool:
    """Verify plaintext password against bcrypt hash (fail-closed)."""
    try:
        return bcrypt.checkpw(plain_password.encode("utf-8"), password_hash.encode("utf-8"))
    except Exception:
        return False


def create_access_token(user_id: int, role: str, token_version: int) -> str:
    settings = get_settings()
    now = datetime.now(timezone.utc)
    payload: Dict[str, Any] = {
        "sub": str(user_id),
        "role": role,
        "tv": token_version,
        "type": "access",
        "iat": int(now.timestamp()),
        "exp": int((now + timedelta(minutes=settings.access_token_expire_minutes)).timestamp()),
    }
    return jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)


def create_refresh_token(user_id: int, token_version: int) -> str:
    settings = get_settings()
    now = datetime.now(timezone.utc)
    payload: Dict[str, Any] = {
        "sub": str(user_id),
        "tv": token_version,
        "type": "refresh",
        "iat": int(now.timestamp()),
        "exp": int((now + timedelta(days=settings.refresh_token_expire_days)).timestamp()),
    }
    return jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)


def decode_token(token: str) -> Dict[str, Any]:
    """Decode and validate JWT signature & expiration."""
    settings = get_settings()
    return jwt.decode(token, settings.jwt_secret_key, algorithms=[settings.jwt_algorithm])


def generate_device_key() -> str:
    """Generate a high-entropy random API key for an Edge camera device."""
    return f"sa_dev_{secrets.token_urlsafe(24)}"


def hash_device_key(raw_key: str) -> str:
    """SHA-256 hex digest of an Edge device key for database storage."""
    return hashlib.sha256(raw_key.encode("utf-8")).hexdigest()


def verify_device_key_hash(raw_key: str, expected_hash: str) -> bool:
    """Constant-time verification of Edge device key against stored SHA-256 hash."""
    if not raw_key or not expected_hash:
        return False
    computed = hash_device_key(raw_key)
    return hmac.compare_digest(computed, expected_hash)
