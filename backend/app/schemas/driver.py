"""Driver & Vietnamese CCCD QR Pydantic schemas."""
from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, Field


class CccdQrParseRequest(BaseModel):
    raw_qr: str = Field(..., min_length=10, description="Raw pipe-delimited string scanned from Vietnamese CCCD QR")


class CccdQrParseResponse(BaseModel):
    cccd_number: str
    old_cmnd_number: Optional[str] = None
    full_name: str
    date_of_birth: date
    gender: str
    address: str
    issue_date: Optional[date] = None
    suggested_username: str


class DriverCreateRequest(BaseModel):
    username: str = Field(..., min_length=3, max_length=64)
    password: str = Field(..., min_length=6, max_length=128)
    full_name: str = Field(..., min_length=2, max_length=120)
    cccd_number: str = Field(..., min_length=9, max_length=20)
    date_of_birth: Optional[date] = None
    gender: Optional[str] = Field(default=None, max_length=16)
    address: Optional[str] = Field(default=None, max_length=255)
    phone: Optional[str] = Field(default=None, max_length=20)
    license_number: Optional[str] = Field(default=None, max_length=32)


class DriverUpdateRequest(BaseModel):
    full_name: Optional[str] = Field(default=None, min_length=2, max_length=120)
    date_of_birth: Optional[date] = None
    gender: Optional[str] = Field(default=None, max_length=16)
    address: Optional[str] = Field(default=None, max_length=255)
    phone: Optional[str] = Field(default=None, max_length=20)
    license_number: Optional[str] = Field(default=None, max_length=32)
    is_active: Optional[bool] = None


class DriverSelfUpdateRequest(BaseModel):
    phone: Optional[str] = Field(default=None, max_length=20)
    address: Optional[str] = Field(default=None, max_length=255)


class DriverResponse(BaseModel):
    id: int
    user_id: int
    username: str
    full_name: str
    is_active: bool
    cccd_number: str
    date_of_birth: Optional[date] = None
    gender: Optional[str] = None
    address: Optional[str] = None
    phone: Optional[str] = None
    license_number: Optional[str] = None
    created_at: datetime
