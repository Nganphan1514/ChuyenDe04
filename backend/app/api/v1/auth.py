"""Authentication API routes (/api/v1/auth/*)."""
from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from backend.app.api.deps import get_current_user
from backend.app.core.database import get_db
from backend.app.models.user import User
from backend.app.schemas.auth import (
    ChangePasswordRequest,
    LoginRequest,
    RefreshRequest,
    RefreshResponse,
    TokenResponse,
    UserSummary,
)
from backend.app.services.auth_service import (
    authenticate_user,
    build_user_summary,
    change_user_password,
    refresh_user_tokens,
    revoke_user_tokens,
)

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, request: Request, db: Session = Depends(get_db)):
    client_ip = request.client.host if request.client else "unknown"
    return authenticate_user(payload.username, payload.password, db, client_ip=client_ip)


@router.post("/refresh", response_model=RefreshResponse)
def refresh(payload: RefreshRequest, db: Session = Depends(get_db)):
    return refresh_user_tokens(payload.refresh_token, db)


@router.post("/logout")
def logout(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    revoke_user_tokens(current_user, db)
    return {"message": "Logged out successfully"}


@router.post("/change-password", response_model=TokenResponse)
def change_password(
    payload: ChangePasswordRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return change_user_password(current_user, payload.current_password, payload.new_password, db)


@router.get("/me", response_model=UserSummary)
def get_me(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return build_user_summary(current_user, db)
