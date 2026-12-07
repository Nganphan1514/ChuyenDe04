"""Incident Pydantic schemas."""
from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, Field

IncidentStatus = Literal["OPEN", "IN_PROGRESS", "RESOLVED"]


class IncidentCreateRequest(BaseModel):
    vehicle_id: Optional[int] = None
    title: str = Field(..., min_length=3, max_length=160)
    description: str = Field(..., min_length=5, max_length=2000)


class IncidentAdminUpdateRequest(BaseModel):
    status: Literal["IN_PROGRESS", "RESOLVED"]
    admin_response: str = Field(..., min_length=2, max_length=2000)


class IncidentResponse(BaseModel):
    id: int
    driver_id: int
    driver_name: Optional[str] = None
    vehicle_id: Optional[int] = None
    license_plate: Optional[str] = None
    title: str
    description: str
    status: str
    admin_response: Optional[str] = None
    resolved_by: Optional[int] = None
    created_at: datetime
    updated_at: datetime
