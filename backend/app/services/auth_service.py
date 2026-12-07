"""Authentication business logic (login, refresh, logout with fail-closed revocation)."""
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from backend.app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    verify_password,
)
from backend.app.models.user import Driver, User
from backend.app.schemas.auth import RefreshResponse, TokenResponse, UserSummary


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


def authenticate_user(username: str, password: str, db: Session) -> TokenResponse:
    user = db.query(User).filter(User.username == username.strip()).first()
    if user is None or not verify_password(password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password",
        )
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Account is deactivated",
        )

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
