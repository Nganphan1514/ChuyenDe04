"""FastAPI dependencies for fail-closed JWT Auth, 2-role RBAC, IDOR Guard, and X-Device-Key."""
from typing import Callable, Optional

from fastapi import Depends, Header, HTTPException, Query, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from backend.app.core.database import get_db
from backend.app.core.security import decode_token, verify_device_key_hash
from backend.app.models.fleet import CameraDevice
from backend.app.models.user import Driver, User

bearer_scheme = HTTPBearer(auto_error=False)


def _unauthorized(detail: str = "Could not validate credentials") -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail=detail,
        headers={"WWW-Authenticate": "Bearer"},
    )


def validate_access_token_fail_closed(token: str, db: Session) -> User:
    """Validate JWT access token against DB is_active and token_version (strictly fail-closed)."""
    try:
        payload = decode_token(token)
        if payload.get("type") != "access":
            raise _unauthorized("Invalid token type")
        user_id = int(payload.get("sub", ""))
        token_version = int(payload.get("tv", -1))
    except HTTPException:
        raise
    except Exception:
        raise _unauthorized("Invalid or expired token")

    try:
        user = db.query(User).filter(User.id == user_id).first()
    except Exception:
        # Fail-closed: database errors MUST deny access (never return True)
        raise _unauthorized("Authentication service unavailable")

    if user is None or not user.is_active or user.token_version != token_version:
        raise _unauthorized("Token has been revoked or user is inactive")

    return user


def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> User:
    if credentials is None or not credentials.credentials:
        raise _unauthorized("Missing authorization token")
    return validate_access_token_fail_closed(credentials.credentials, db)


def get_current_user_or_query_token(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(bearer_scheme),
    token: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
) -> User:
    """Support Bearer header or ?token= query param (required for browser EventSource SSE)."""
    raw_token = credentials.credentials if credentials and credentials.credentials else token
    if not raw_token:
        raise _unauthorized("Missing authorization token")
    return validate_access_token_fail_closed(raw_token, db)


def require_role(*allowed_roles: str) -> Callable[[User], User]:
    """RBAC guard enforcing strictly allowed roles (ADMIN, DRIVER)."""

    def _checker(current_user: User = Depends(get_current_user)) -> User:
        if current_user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions for this action",
            )
        return current_user

    return _checker


def get_current_driver(
    current_user: User = Depends(require_role("DRIVER")),
    db: Session = Depends(get_db),
) -> Driver:
    """Anti-IDOR dependency: always derive driver_id from verified JWT user."""
    driver = db.query(Driver).filter(Driver.user_id == current_user.id).first()
    if driver is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Driver profile not found for current user",
        )
    return driver


def verify_edge_device(
    x_device_key: Optional[str] = Header(default=None, alias="X-Device-Key"),
    x_device_code: Optional[str] = Header(default=None, alias="X-Device-Code"),
    db: Session = Depends(get_db),
) -> CameraDevice:
    """Authenticate Edge camera unit using X-Device-Key (fail-closed)."""
    if not x_device_key:
        raise _unauthorized("Missing X-Device-Key header")

    try:
        query = db.query(CameraDevice)
        if x_device_code:
            device = query.filter(CameraDevice.device_code == x_device_code).first()
            if device and verify_device_key_hash(x_device_key, device.device_key_hash):
                return device
            raise _unauthorized("Invalid device credentials")

        # Fallback: match against registered device key hashes
        devices = query.all()
        for device in devices:
            if verify_device_key_hash(x_device_key, device.device_key_hash):
                return device
    except HTTPException:
        raise
    except Exception:
        raise _unauthorized("Device authentication unavailable")

    raise _unauthorized("Invalid X-Device-Key")
