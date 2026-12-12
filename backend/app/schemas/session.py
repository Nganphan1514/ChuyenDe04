"""DrivingSession Pydantic schemas."""
from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, Field

SessionStatus = Literal["ACTIVE", "COMPLETED"]


class SessionStartRequest(BaseModel):
    driver_id: int
    vehicle_id: int
    schedule_id: Optional[int] = None
    calibrated_ear_base: Optional[float] = Field(default=None, ge=0.05, le=1.0)


class SessionResponse(BaseModel):
    id: int
    schedule_id: Optional[int] = None
    driver_id: int
    vehicle_id: int
    started_at: datetime
    ended_at: Optional[datetime] = None
    calibrated_ear_base: Optional[float] = None
    status: SessionStatus
