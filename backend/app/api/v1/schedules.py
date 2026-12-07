"""Schedules API routes (/api/v1/schedules/*)."""
from typing import List, Optional

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from backend.app.api.deps import get_current_driver, require_role
from backend.app.core.database import get_db
from backend.app.models.user import Driver, User
from backend.app.schemas.schedule import ScheduleCreateRequest, ScheduleResponse, ScheduleUpdateRequest
from backend.app.services.fleet_service import (
    create_schedule,
    delete_schedule,
    list_schedules,
    update_schedule,
)

router = APIRouter(prefix="/schedules", tags=["Schedules"])


@router.get("/me", response_model=List[ScheduleResponse])
def get_my_schedules(driver: Driver = Depends(get_current_driver), db: Session = Depends(get_db)):
    return list_schedules(db, driver_id=driver.id)


@router.get("", response_model=List[ScheduleResponse])
def get_all_schedules(
    driver_id: Optional[int] = Query(default=None),
    vehicle_id: Optional[int] = Query(default=None),
    status_filter: Optional[str] = Query(default=None, alias="status"),
    _: User = Depends(require_role("ADMIN")),
    db: Session = Depends(get_db),
):
    return list_schedules(db, driver_id=driver_id, vehicle_id=vehicle_id, status_filter=status_filter)


@router.post("", response_model=ScheduleResponse, status_code=status.HTTP_201_CREATED)
def post_schedule(
    payload: ScheduleCreateRequest,
    _: User = Depends(require_role("ADMIN")),
    db: Session = Depends(get_db),
):
    return create_schedule(payload, db)


@router.put("/{schedule_id}", response_model=ScheduleResponse)
def put_schedule(
    schedule_id: int,
    payload: ScheduleUpdateRequest,
    _: User = Depends(require_role("ADMIN")),
    db: Session = Depends(get_db),
):
    return update_schedule(schedule_id, payload, db)


@router.delete("/{schedule_id}")
def remove_schedule(
    schedule_id: int,
    _: User = Depends(require_role("ADMIN")),
    db: Session = Depends(get_db),
):
    delete_schedule(schedule_id, db)
    return {"message": "Schedule deleted successfully"}
