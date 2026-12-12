"""Driving Sessions API routes (/api/v1/sessions/*)."""
from datetime import datetime, timezone
from typing import List, Optional

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from backend.app.api.deps import get_current_user, require_role
from backend.app.core.database import get_db
from backend.app.core.exceptions import ConflictError, NotFoundError
from backend.app.models.fleet import DrivingSession, Schedule, Vehicle
from backend.app.models.user import Driver, User
from backend.app.schemas.session import SessionResponse, SessionStartRequest

router = APIRouter(prefix="/sessions", tags=["Driving Sessions"])


def _to_session_response(item: DrivingSession) -> SessionResponse:
    return SessionResponse(
        id=item.id,
        schedule_id=item.schedule_id,
        driver_id=item.driver_id,
        vehicle_id=item.vehicle_id,
        started_at=item.started_at,
        ended_at=item.ended_at,
        calibrated_ear_base=item.calibrated_ear_base,
        status=item.status,
    )


@router.post("/start", response_model=SessionResponse, status_code=status.HTTP_201_CREATED)
def start_driving_session(
    payload: SessionStartRequest,
    _: User = Depends(require_role("ADMIN")),
    db: Session = Depends(get_db),
):
    if not db.query(Driver).filter(Driver.id == payload.driver_id).first():
        raise NotFoundError(f"Driver {payload.driver_id} not found")
    if not db.query(Vehicle).filter(Vehicle.id == payload.vehicle_id).first():
        raise NotFoundError(f"Vehicle {payload.vehicle_id} not found")
    if payload.schedule_id is not None:
        if not db.query(Schedule).filter(Schedule.id == payload.schedule_id).first():
            raise NotFoundError(f"Schedule {payload.schedule_id} not found")

    active_exists = (
        db.query(DrivingSession)
        .filter(DrivingSession.vehicle_id == payload.vehicle_id, DrivingSession.status == "ACTIVE")
        .first()
    )
    if active_exists:
        raise ConflictError(f"Vehicle {payload.vehicle_id} already has an ACTIVE driving session")

    session = DrivingSession(
        schedule_id=payload.schedule_id,
        driver_id=payload.driver_id,
        vehicle_id=payload.vehicle_id,
        calibrated_ear_base=payload.calibrated_ear_base,
        status="ACTIVE",
    )
    db.add(session)
    db.commit()
    db.refresh(session)
    return _to_session_response(session)


@router.patch("/{session_id}/end", response_model=SessionResponse)
def end_driving_session(
    session_id: int,
    _: User = Depends(require_role("ADMIN")),
    db: Session = Depends(get_db),
):
    session = db.query(DrivingSession).filter(DrivingSession.id == session_id).first()
    if session is None:
        raise NotFoundError(f"Driving session {session_id} not found")
    if session.status == "COMPLETED":
        raise ConflictError("Driving session is already COMPLETED")
    session.status = "COMPLETED"
    session.ended_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(session)
    return _to_session_response(session)


@router.get("", response_model=List[SessionResponse])
def list_driving_sessions(
    status_filter: Optional[str] = Query(default=None, alias="status"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    q = db.query(DrivingSession)
    if current_user.role == "DRIVER":
        driver = db.query(Driver).filter(Driver.user_id == current_user.id).first()
        if driver is None:
            return []
        q = q.filter(DrivingSession.driver_id == driver.id)
    if status_filter:
        q = q.filter(DrivingSession.status == status_filter.upper())
    return [_to_session_response(s) for s in q.order_by(DrivingSession.started_at.desc()).all()]
