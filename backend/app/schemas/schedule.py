"""Schedule Pydantic schemas."""
from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, Field, model_validator

ScheduleStatus = Literal["SCHEDULED", "IN_PROGRESS", "COMPLETED", "CANCELLED"]


class ScheduleCreateRequest(BaseModel):
    driver_id: int
    vehicle_id: int
    route_name: str = Field(..., min_length=2, max_length=160)
    start_time: datetime
    end_time: datetime

    @model_validator(mode="after")
    def validate_time_order(self) -> "ScheduleCreateRequest":
        if self.end_time <= self.start_time:
            raise ValueError("end_time must be strictly greater than start_time")
        return self


class ScheduleUpdateRequest(BaseModel):
    driver_id: Optional[int] = None
    vehicle_id: Optional[int] = None
    route_name: Optional[str] = Field(default=None, min_length=2, max_length=160)
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    status: Optional[ScheduleStatus] = None


class ScheduleResponse(BaseModel):
    id: int
    driver_id: int
    driver_name: Optional[str] = None
    vehicle_id: int
    license_plate: Optional[str] = None
    route_name: str
    start_time: datetime
    end_time: datetime
    status: str
    created_at: datetime
