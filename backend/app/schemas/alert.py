"""Alert Pydantic schemas."""
from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, Field

AlertType = Literal["DROWSY", "FATIGUED", "DISTRACTED", "FACE_LOST"]
AlertSeverity = Literal["LOW", "MEDIUM", "HIGH", "CRITICAL"]
AlertStatus = Literal["NEW", "ACKNOWLEDGED", "RESOLVED", "FALSE_ALARM"]


class AlertStatusUpdateRequest(BaseModel):
    status: Literal["ACKNOWLEDGED", "RESOLVED", "FALSE_ALARM"]
    resolution_note: Optional[str] = Field(default=None, max_length=1000)


class AlertResponse(BaseModel):
    id: int
    event_id: str
    driver_id: Optional[int] = None
    driver_name: Optional[str] = None
    vehicle_id: Optional[int] = None
    license_plate: Optional[str] = None
    device_id: Optional[int] = None
    device_code: Optional[str] = None
    alert_type: str
    severity: str
    status: str
    ear_value: Optional[float] = None
    mar_value: Optional[float] = None
    perclos_value: Optional[float] = None
    head_pitch: Optional[float] = None
    head_yaw: Optional[float] = None
    snapshot_path: Optional[str] = None
    resolution_note: Optional[str] = None
    handled_by: Optional[int] = None
    occurred_at: datetime
    created_at: datetime


class InternalAlertIngestResponse(BaseModel):
    idempotent_hit: bool
    alert: AlertResponse
