"""Notification Pydantic schemas."""
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class NotificationCreateRequest(BaseModel):
    recipient_user_id: int
    title: str = Field(..., min_length=2, max_length=160)
    message: str = Field(..., min_length=2, max_length=2000)


class NotificationResponse(BaseModel):
    id: int
    recipient_user_id: int
    sender_user_id: Optional[int] = None
    title: str
    message: str
    is_read: bool
    created_at: datetime
