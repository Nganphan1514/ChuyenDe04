"""Incidents API routes (/api/v1/incidents/*)."""
from typing import List

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from backend.app.api.deps import get_current_driver, get_current_user, require_role
from backend.app.core.database import get_db
from backend.app.models.user import Driver, User
from backend.app.schemas.incident import (
    IncidentAdminUpdateRequest,
    IncidentCreateRequest,
    IncidentResponse,
)
from backend.app.services.fleet_service import (
    create_incident,
    list_incidents_for_user,
    respond_to_incident,
)

router = APIRouter(prefix="/incidents", tags=["Incidents"])


@router.post("", response_model=IncidentResponse, status_code=status.HTTP_201_CREATED)
def submit_incident(
    payload: IncidentCreateRequest,
    driver: Driver = Depends(get_current_driver),
    db: Session = Depends(get_db),
):
    return create_incident(driver, payload, db)


@router.get("", response_model=List[IncidentResponse])
def get_incidents(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return list_incidents_for_user(current_user, db)


@router.patch("/{incident_id}", response_model=IncidentResponse)
def update_incident_status(
    incident_id: int,
    payload: IncidentAdminUpdateRequest,
    actor: User = Depends(require_role("ADMIN")),
    db: Session = Depends(get_db),
):
    return respond_to_incident(incident_id, payload, actor, db)
