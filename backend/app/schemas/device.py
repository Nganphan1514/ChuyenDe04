"""Camera Device & Heartbeat Pydantic schemas."""
from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, Field

DeviceHealthStatus = Literal["ONLINE_HEALTHY", "ONLINE_DEGRADED", "OFFLINE"]


class HeartbeatRequest(BaseModel):
    device_code: Optional[str] = None
    fps: float = Field(default=0.0, ge=0.0, le=240.0)
    outbox_pending: int = Field(default=0, ge=0)
    camera_ok: bool = True


class DeviceCreateRequest(BaseModel):
    device_code: str = Field(..., min_length=3, max_length=50)
    vehicle_id: Optional[int] = None


class DeviceUpdateRequest(BaseModel):
    vehicle_id: Optional[int] = None


class DeviceResponse(BaseModel):
    id: int
    device_code: str
    vehicle_id: Optional[int] = None
    license_plate: Optional[str] = None
    last_heartbeat_at: Optional[datetime] = None
    last_fps: float
    outbox_pending: int
    camera_ok: bool
    health_status: DeviceHealthStatus
    created_at: datetime


class DeviceCreateResponse(BaseModel):
    device: DeviceResponse
    device_key: str = Field(..., description="Shown once on creation; configure in Edge .env")
