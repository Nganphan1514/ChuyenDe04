"""Alerts, Internal Edge Ingest, and SSE Realtime Stream routes."""
from datetime import datetime
from typing import List, Optional

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, Response, UploadFile, status
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from backend.app.api.deps import (
    get_current_driver,
    get_current_user_or_query_token,
    require_role,
    verify_edge_device,
)
from backend.app.core.database import get_db
from backend.app.models.fleet import CameraDevice
from backend.app.models.user import Driver, User
from backend.app.schemas.alert import (
    AlertResponse,
    AlertStatusUpdateRequest,
    InternalAlertIngestResponse,
)
from backend.app.services.alert_service import (
    ingest_edge_alert,
    list_alerts,
    transition_alert_status,
)
from backend.app.services.sse_manager import sse_manager

router = APIRouter(tags=["Alerts"])

VALID_ALERT_TYPES = {"DROWSY", "FATIGUED", "DISTRACTED", "FACE_LOST"}
VALID_SEVERITIES = {"LOW", "MEDIUM", "HIGH", "CRITICAL"}
MAX_SNAPSHOT_BYTES = 5 * 1024 * 1024  # 5 MB


def _validate_snapshot_bytes(data: bytes) -> None:
    if len(data) > MAX_SNAPSHOT_BYTES:
        raise HTTPException(status_code=413, detail="Snapshot exceeds 5 MB limit")
    is_jpeg = data.startswith(b"\xff\xd8\xff")
    is_png = data.startswith(b"\x89PNG\r\n\x1a\n")
    if not (is_jpeg or is_png):
        raise HTTPException(status_code=400, detail="Snapshot must be a valid JPEG or PNG image")


@router.post("/internal/alerts", response_model=InternalAlertIngestResponse, status_code=status.HTTP_201_CREATED)
async def receive_edge_alert(
    response: Response,
    event_id: str = Form(..., min_length=8, max_length=36),
    alert_type: str = Form(...),
    severity: str = Form(default="HIGH"),
    ear_value: Optional[float] = Form(default=None),
    mar_value: Optional[float] = Form(default=None),
    perclos_value: Optional[float] = Form(default=None),
    head_pitch: Optional[float] = Form(default=None),
    head_yaw: Optional[float] = Form(default=None),
    occurred_at: Optional[datetime] = Form(default=None),
    snapshot: Optional[UploadFile] = File(default=None),
    device: CameraDevice = Depends(verify_edge_device),
    db: Session = Depends(get_db),
):
    clean_type = alert_type.strip().upper()
    clean_severity = severity.strip().upper()
    if clean_type not in VALID_ALERT_TYPES:
        raise HTTPException(status_code=422, detail=f"Invalid alert_type '{alert_type}'")
    if clean_severity not in VALID_SEVERITIES:
        raise HTTPException(status_code=422, detail=f"Invalid severity '{severity}'")

    snapshot_bytes = await snapshot.read() if snapshot is not None else None
    if snapshot_bytes:
        _validate_snapshot_bytes(snapshot_bytes)
    alert_resp, idempotent_hit = ingest_edge_alert(
        device=device,
        event_id=event_id,
        alert_type=clean_type,
        severity=clean_severity,
        ear_value=ear_value,
        mar_value=mar_value,
        perclos_value=perclos_value,
        head_pitch=head_pitch,
        head_yaw=head_yaw,
        occurred_at=occurred_at,
        snapshot_bytes=snapshot_bytes,
        db=db,
    )
    if idempotent_hit:
        response.status_code = status.HTTP_200_OK
    return InternalAlertIngestResponse(idempotent_hit=idempotent_hit, alert=alert_resp)


@router.get("/alerts", response_model=List[AlertResponse])
def get_all_alerts(
    status_filter: Optional[str] = Query(default=None, alias="status"),
    alert_type: Optional[str] = Query(default=None),
    driver_id: Optional[int] = Query(default=None),
    _: User = Depends(require_role("ADMIN")),
    db: Session = Depends(get_db),
):
    return list_alerts(db, status_filter=status_filter, alert_type=alert_type, driver_id=driver_id)


@router.get("/alerts/me", response_model=List[AlertResponse])
def get_my_alerts(
    driver: Driver = Depends(get_current_driver),
    db: Session = Depends(get_db),
):
    return list_alerts(db, driver_id=driver.id)


@router.patch("/alerts/{alert_id}/status", response_model=AlertResponse)
def patch_alert_status(
    alert_id: int,
    payload: AlertStatusUpdateRequest,
    actor: User = Depends(require_role("ADMIN")),
    db: Session = Depends(get_db),
):
    return transition_alert_status(alert_id, payload, actor, db)


@router.get("/events/stream")
async def stream_alert_events(
    current_user: User = Depends(get_current_user_or_query_token),
):
    if current_user.role != "ADMIN":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin role required for SSE stream")
    queue = sse_manager.subscribe()
    return StreamingResponse(
        sse_manager.event_stream(queue),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )
