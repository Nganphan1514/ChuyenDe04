"""Camera Devices & Internal Edge Heartbeat routes."""
from typing import List

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from backend.app.api.deps import require_role, verify_edge_device
from backend.app.core.database import get_db
from backend.app.models.fleet import CameraDevice
from backend.app.models.user import User
from backend.app.schemas.device import (
    DeviceCreateRequest,
    DeviceCreateResponse,
    DeviceResponse,
    DeviceUpdateRequest,
    HeartbeatRequest,
)
from backend.app.services.alert_service import (
    delete_device,
    list_devices,
    record_heartbeat,
    register_device,
    update_device,
)

router = APIRouter(tags=["Devices"])


@router.post("/internal/heartbeat", response_model=DeviceResponse)
def post_device_heartbeat(
    payload: HeartbeatRequest,
    device: CameraDevice = Depends(verify_edge_device),
    db: Session = Depends(get_db),
):
    return record_heartbeat(device, payload, db)


@router.get("/devices", response_model=List[DeviceResponse])
def get_all_devices(
    _: User = Depends(require_role("ADMIN")),
    db: Session = Depends(get_db),
):
    return list_devices(db)


@router.post("/devices", response_model=DeviceCreateResponse, status_code=status.HTTP_201_CREATED)
def create_device(
    payload: DeviceCreateRequest,
    _: User = Depends(require_role("ADMIN")),
    db: Session = Depends(get_db),
):
    return register_device(payload, db)


@router.put("/devices/{device_id}", response_model=DeviceResponse)
def edit_device(
    device_id: int,
    payload: DeviceUpdateRequest,
    _: User = Depends(require_role("ADMIN")),
    db: Session = Depends(get_db),
):
    return update_device(device_id, payload.vehicle_id, db)


@router.delete("/devices/{device_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_device(
    device_id: int,
    _: User = Depends(require_role("ADMIN")),
    db: Session = Depends(get_db),
):
    delete_device(device_id, db)
    return None
