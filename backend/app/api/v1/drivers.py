"""Drivers & Vietnamese CCCD QR API routes (/api/v1/drivers/*)."""
from typing import List

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from backend.app.api.deps import get_current_driver, require_role
from backend.app.core.database import get_db
from backend.app.models.user import Driver, User
from backend.app.schemas.driver import (
    CccdQrParseRequest,
    CccdQrParseResponse,
    DriverCreateRequest,
    DriverResponse,
    DriverSelfUpdateRequest,
    DriverUpdateRequest,
)
from backend.app.services.cccd_parser import parse_vietnam_cccd_qr
from backend.app.services.driver_service import (
    create_driver,
    delete_driver,
    get_driver_profile,
    list_drivers,
    update_driver,
    update_self_profile,
)

router = APIRouter(prefix="/drivers", tags=["Drivers"])


@router.post("/parse-cccd-qr", response_model=CccdQrParseResponse)
def parse_cccd_qr(
    payload: CccdQrParseRequest,
    _: User = Depends(require_role("ADMIN")),
):
    return parse_vietnam_cccd_qr(payload.raw_qr)


@router.get("/me", response_model=DriverResponse)
def get_my_driver_profile(driver: Driver = Depends(get_current_driver)):
    return get_driver_profile(driver)


@router.put("/me", response_model=DriverResponse)
def update_my_driver_profile(
    payload: DriverSelfUpdateRequest,
    driver: Driver = Depends(get_current_driver),
    db: Session = Depends(get_db),
):
    return update_self_profile(driver, payload, db)


@router.get("", response_model=List[DriverResponse])
def get_all_drivers(
    _: User = Depends(require_role("ADMIN")),
    db: Session = Depends(get_db),
):
    return list_drivers(db)


@router.post("", response_model=DriverResponse, status_code=status.HTTP_201_CREATED)
def create_new_driver(
    payload: DriverCreateRequest,
    actor: User = Depends(require_role("ADMIN")),
    db: Session = Depends(get_db),
):
    return create_driver(payload, actor, db)


@router.put("/{driver_id}", response_model=DriverResponse)
def update_existing_driver(
    driver_id: int,
    payload: DriverUpdateRequest,
    actor: User = Depends(require_role("ADMIN")),
    db: Session = Depends(get_db),
):
    return update_driver(driver_id, payload, actor, db)


@router.delete("/{driver_id}")
def deactivate_existing_driver(
    driver_id: int,
    actor: User = Depends(require_role("ADMIN")),
    db: Session = Depends(get_db),
):
    delete_driver(driver_id, actor, db)
    return {"message": "Driver deactivated successfully"}
