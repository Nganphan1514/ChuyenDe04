"""Vehicle Pydantic schemas."""
from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, Field

VehicleStatus = Literal["ACTIVE", "MAINTENANCE", "INACTIVE"]


class VehicleCreateRequest(BaseModel):
    license_plate: str = Field(..., min_length=4, max_length=20)
    model: str = Field(..., min_length=2, max_length=100)
    vehicle_type: str = Field(default="TRUCK", max_length=50)
    status: VehicleStatus = "ACTIVE"
    default_driver_id: Optional[int] = None


class VehicleUpdateRequest(BaseModel):
    license_plate: Optional[str] = Field(default=None, min_length=4, max_length=20)
    model: Optional[str] = Field(default=None, min_length=2, max_length=100)
    vehicle_type: Optional[str] = Field(default=None, max_length=50)
    status: Optional[VehicleStatus] = None
    default_driver_id: Optional[int] = None


class VehicleResponse(BaseModel):
    id: int
    license_plate: str
    model: str
    vehicle_type: str
    status: str
    default_driver_id: Optional[int] = None
    default_driver_name: Optional[str] = None
    created_at: datetime
