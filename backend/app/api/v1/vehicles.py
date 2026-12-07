"""Vehicles API routes (/api/v1/vehicles/*)."""
from typing import List

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from backend.app.api.deps import require_role
from backend.app.core.database import get_db
from backend.app.models.user import User
from backend.app.schemas.vehicle import VehicleCreateRequest, VehicleResponse, VehicleUpdateRequest
from backend.app.services.fleet_service import (
    create_vehicle,
    delete_vehicle,
    list_vehicles,
    update_vehicle,
)

router = APIRouter(prefix="/vehicles", tags=["Vehicles"])


@router.get("", response_model=List[VehicleResponse])
def get_vehicles(_: User = Depends(require_role("ADMIN")), db: Session = Depends(get_db)):
    return list_vehicles(db)


@router.post("", response_model=VehicleResponse, status_code=status.HTTP_201_CREATED)
def post_vehicle(
    payload: VehicleCreateRequest,
    _: User = Depends(require_role("ADMIN")),
    db: Session = Depends(get_db),
):
    return create_vehicle(payload, db)


@router.put("/{vehicle_id}", response_model=VehicleResponse)
def put_vehicle(
    vehicle_id: int,
    payload: VehicleUpdateRequest,
    _: User = Depends(require_role("ADMIN")),
    db: Session = Depends(get_db),
):
    return update_vehicle(vehicle_id, payload, db)


@router.delete("/{vehicle_id}")
def remove_vehicle(
    vehicle_id: int,
    _: User = Depends(require_role("ADMIN")),
    db: Session = Depends(get_db),
):
    delete_vehicle(vehicle_id, db)
    return {"message": "Vehicle deleted successfully"}
