"""Notifications API routes (/api/v1/notifications/*)."""
from typing import List

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from backend.app.api.deps import get_current_user, require_role
from backend.app.core.database import get_db
from backend.app.models.user import User
from backend.app.schemas.notification import NotificationCreateRequest, NotificationResponse
from backend.app.services.fleet_service import (
    create_notification,
    list_all_notifications,
    list_my_notifications,
    mark_notification_read,
)

router = APIRouter(prefix="/notifications", tags=["Notifications"])


@router.get("", response_model=List[NotificationResponse])
def get_all_notifications(
    _: User = Depends(require_role("ADMIN")),
    db: Session = Depends(get_db),
):
    return list_all_notifications(db)


@router.post("", response_model=NotificationResponse, status_code=status.HTTP_201_CREATED)
def send_notification(
    payload: NotificationCreateRequest,
    sender: User = Depends(require_role("ADMIN")),
    db: Session = Depends(get_db),
):
    return create_notification(payload, sender, db)


@router.get("/me", response_model=List[NotificationResponse])
def get_my_notifications(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return list_my_notifications(current_user, db)


@router.patch("/{notification_id}/read", response_model=NotificationResponse)
def read_notification(
    notification_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return mark_notification_read(notification_id, current_user, db)
