"""Authentication business logic (login, refresh, logout, change-password, rate limiting)."""
from collections import defaultdict, deque
import threading
import time
from typing import Deque, Dict

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from backend.app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)
from backend.app.models.user import Driver, User
from backend.app.schemas.auth import RefreshResponse, TokenResponse, UserSummary


class LoginRateLimiter:
    """In-memory sliding-window rate limiter protecting /auth/login against brute-force."""

    def __init__(self, max_failures: int = 10, window_seconds: float = 60.0) -> None:
        self.max_failures = max_failures
        self.window_seconds = window_seconds
        self._failures: Dict[str, Deque[float]] = defaultdict(deque)
        self._lock = threading.Lock()

    def _prune(self, bucket: Deque[float], now: float) -> None:
        cutoff = now - self.window_seconds
        while bucket and bucket[0] < cutoff:
            bucket.popleft()

    def check(self, key: str) -> None:
        now = time.monotonic()
        with self._lock:
            bucket = self._failures[key]
            self._prune(bucket, now)
            if len(bucket) >= self.max_failures:
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail="Too many failed login attempts. Please try again in 1 minute.",
                )

    def record_failure(self, key: str) -> None:
        now = time.monotonic()
        with self._lock:
            bucket = self._failures[key]
            self._prune(bucket, now)
            bucket.append(now)

    def clear(self, key: str) -> None:
        with self._lock:
            self._failures.pop(key, None)

    def reset_all(self) -> None:
        with self._lock:
            self._failures.clear()


login_rate_limiter = LoginRateLimiter()


def build_user_summary(user: User, db: Session) -> UserSummary:
    driver_id = None
    if user.role == "DRIVER":
        driver = db.query(Driver).filter(Driver.user_id == user.id).first()
        if driver:
            driver_id = driver.id
    return UserSummary(
        id=user.id,
        username=user.username,
        full_name=user.full_name,
        role=user.role,
        is_active=user.is_active,
        driver_id=driver_id,
    )


def authenticate_user(
    username: str, password: str, db: Session, client_ip: str = "unknown"
) -> TokenResponse:
    clean_username = username.strip()
    rate_key = f"{client_ip}:{clean_username.lower()}"
    login_rate_limiter.check(rate_key)

    user = db.query(User).filter(User.username == clean_username).first()
    if user is None or not verify_password(password, user.password_hash):
        login_rate_limiter.record_failure(rate_key)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password",
        )
    if not user.is_active:
        login_rate_limiter.record_failure(rate_key)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Account is deactivated",
        )

    login_rate_limiter.clear(rate_key)
    access_token = create_access_token(user.id, user.role, user.token_version)
    refresh_token = create_refresh_token(user.id, user.token_version)
    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        user=build_user_summary(user, db),
    )


def refresh_user_tokens(refresh_token: str, db: Session) -> RefreshResponse:
    try:
        payload = decode_token(refresh_token)
        if payload.get("type") != "refresh":
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token")
        user_id = int(payload.get("sub", ""))
        token_version = int(payload.get("tv", -1))
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired refresh token")

    try:
        user = db.query(User).filter(User.id == user_id).first()
    except Exception:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Authentication unavailable")

    if user is None or not user.is_active or user.token_version != token_version:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Refresh token revoked")

    return RefreshResponse(
        access_token=create_access_token(user.id, user.role, user.token_version),
        refresh_token=create_refresh_token(user.id, user.token_version),
    )


def revoke_user_tokens(user: User, db: Session) -> None:
    """Increment token_version to immediately revoke all active access/refresh tokens."""
    user.token_version += 1
    db.add(user)
    db.commit()


def change_user_password(
    user: User, current_password: str, new_password: str, db: Session
) -> TokenResponse:
    """Verify current password, update bcrypt hash, rotate token_version, and issue fresh tokens."""
    if not verify_password(current_password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Current password is incorrect",
        )
    if current_password == new_password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="New password must be different from current password",
        )
    user.password_hash = hash_password(new_password)
    user.token_version += 1
    db.add(user)
    db.commit()
    db.refresh(user)
    return TokenResponse(
        access_token=create_access_token(user.id, user.role, user.token_version),
        refresh_token=create_refresh_token(user.id, user.token_version),
        user=build_user_summary(user, db),
    )
