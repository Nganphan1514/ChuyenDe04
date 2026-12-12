"""Alert lifecycle, idempotent ingestion, snapshot ownership guard, and device health logic."""
from datetime import datetime, timezone
from pathlib import Path
import re
from typing import List, Optional, Tuple

from sqlalchemy.orm import Session, joinedload

from backend.app.core.config import get_settings
from backend.app.core.exceptions import AppError, ConflictError, ForbiddenError, NotFoundError
from backend.app.core.security import generate_device_key, hash_device_key
from backend.app.models.fleet import CameraDevice, Schedule, Vehicle
from backend.app.models.operations import AlertEvent, AuditLog
from backend.app.models.user import Driver, User
from backend.app.schemas.alert import AlertResponse, AlertStatusUpdateRequest
from backend.app.schemas.device import (
    DeviceCreateRequest,
    DeviceCreateResponse,
    DeviceHealthStatus,
    DeviceResponse,
    HeartbeatRequest,
)
from backend.app.services.sse_manager import sse_manager

SAFE_FILENAME_RE = re.compile(r"^[A-Za-z0-9_.-]+$")

ALLOWED_TRANSITIONS = {
    "NEW": {"ACKNOWLEDGED", "RESOLVED", "FALSE_ALARM"},
    "ACKNOWLEDGED": {"RESOLVED", "FALSE_ALARM"},
    "RESOLVED": set(),
    "FALSE_ALARM": set(),
}


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


def to_alert_response(a: AlertEvent) -> AlertResponse:
    return AlertResponse(
        id=a.id,
        event_id=a.event_id,
        driver_id=a.driver_id,
        driver_name=a.driver.user.full_name if a.driver and a.driver.user else None,
        vehicle_id=a.vehicle_id,
        license_plate=a.vehicle.license_plate if a.vehicle else None,
        device_id=a.device_id,
        device_code=a.device.device_code if a.device else None,
        alert_type=a.alert_type,
        severity=a.severity,
        status=a.status,
        ear_value=a.ear_value,
        mar_value=a.mar_value,
        perclos_value=a.perclos_value,
        head_pitch=a.head_pitch,
        head_yaw=a.head_yaw,
        snapshot_path=a.snapshot_path,
        resolution_note=a.resolution_note,
        handled_by=a.handled_by,
        occurred_at=a.occurred_at,
        created_at=a.created_at,
    )


def _resolve_active_driver_for_vehicle(vehicle: Optional[Vehicle], occurred_at: datetime, db: Session) -> Optional[int]:
    if vehicle is None:
        return None
    active_sched = (
        db.query(Schedule)
        .filter(
            Schedule.vehicle_id == vehicle.id,
            Schedule.status.in_(["SCHEDULED", "IN_PROGRESS"]),
            Schedule.start_time <= occurred_at,
            Schedule.end_time >= occurred_at,
        )
        .first()
    )
    if active_sched:
        return active_sched.driver_id
    return vehicle.default_driver_id


def ingest_edge_alert(
    *,
    device: CameraDevice,
    event_id: str,
    alert_type: str,
    severity: str,
    ear_value: Optional[float],
    mar_value: Optional[float],
    perclos_value: Optional[float],
    head_pitch: Optional[float],
    head_yaw: Optional[float],
    occurred_at: Optional[datetime],
    snapshot_bytes: Optional[bytes],
    db: Session,
) -> Tuple[AlertResponse, bool]:
    """Idempotently ingest an Edge alert event and broadcast SSE on first arrival."""
    clean_event_id = event_id.strip()
    existing = db.query(AlertEvent).filter(AlertEvent.event_id == clean_event_id).first()
    if existing is not None:
        return to_alert_response(existing), True

    ts = occurred_at or _utcnow()
    vehicle = device.vehicle
    driver_id = _resolve_active_driver_for_vehicle(vehicle, ts, db)

    snapshot_filename: Optional[str] = None
    if snapshot_bytes:
        settings = get_settings()
        safe_id = re.sub(r"[^A-Za-z0-9_-]", "", clean_event_id)[:36] or "snap"
        snapshot_filename = f"snap_{safe_id}.jpg"
        dest = settings.snapshot_dir_path / snapshot_filename
        dest.write_bytes(snapshot_bytes)

    alert = AlertEvent(
        event_id=clean_event_id,
        driver_id=driver_id,
        vehicle_id=vehicle.id if vehicle else None,
        device_id=device.id,
        alert_type=alert_type,
        severity=severity,
        status="NEW",
        ear_value=ear_value,
        mar_value=mar_value,
        perclos_value=perclos_value,
        head_pitch=head_pitch,
        head_yaw=head_yaw,
        snapshot_path=snapshot_filename,
        occurred_at=ts,
    )
    db.add(alert)
    db.commit()
    db.refresh(alert)

    response = to_alert_response(alert)
    sse_manager.publish_sync("alert_created", response.model_dump(mode="json"))
    return response, False


def list_alerts(
    db: Session,
    status_filter: Optional[str] = None,
    alert_type: Optional[str] = None,
    driver_id: Optional[int] = None,
) -> List[AlertResponse]:
    q = db.query(AlertEvent).options(
        joinedload(AlertEvent.driver).joinedload(Driver.user),
        joinedload(AlertEvent.vehicle),
        joinedload(AlertEvent.device),
    )
    if status_filter:
        q = q.filter(AlertEvent.status == status_filter)
    if alert_type:
        q = q.filter(AlertEvent.alert_type == alert_type)
    if driver_id is not None:
        q = q.filter(AlertEvent.driver_id == driver_id)
    return [to_alert_response(a) for a in q.order_by(AlertEvent.occurred_at.desc()).limit(200).all()]


def transition_alert_status(
    alert_id: int, payload: AlertStatusUpdateRequest, actor: User, db: Session
) -> AlertResponse:
    alert = db.query(AlertEvent).filter(AlertEvent.id == alert_id).first()
    if alert is None:
        raise NotFoundError(f"Alert {alert_id} not found")

    allowed = ALLOWED_TRANSITIONS.get(alert.status, set())
    if payload.status not in allowed:
        raise AppError(
            f"Invalid alert lifecycle transition: {alert.status} -> {payload.status}",
            status_code=400,
        )

    old_status = alert.status
    alert.status = payload.status
    if payload.resolution_note is not None:
        alert.resolution_note = payload.resolution_note.strip()
    alert.handled_by = actor.id

    db.add(
        AuditLog(
            actor_user_id=actor.id,
            action="ALERT_STATUS_CHANGE",
            entity_type="alert_event",
            entity_id=alert.id,
            detail=f"{old_status} -> {payload.status} | note={alert.resolution_note or ''}",
        )
    )
    db.commit()
    db.refresh(alert)

    response = to_alert_response(alert)
    sse_manager.publish_sync("alert_updated", response.model_dump(mode="json"))
    return response


def resolve_authorized_snapshot_path(filename: str, current_user: User, db: Session) -> Path:
    """Validate safe filename (anti path-traversal) and enforce ADMIN / owning DRIVER access."""
    if not SAFE_FILENAME_RE.fullmatch(filename) or ".." in filename:
        raise AppError("Invalid snapshot filename", status_code=400)

    if current_user.role == "DRIVER":
        driver = db.query(Driver).filter(Driver.user_id == current_user.id).first()
        if driver is None:
            raise ForbiddenError("Driver profile not found")
        owned_alert = (
            db.query(AlertEvent)
            .filter(AlertEvent.snapshot_path == filename, AlertEvent.driver_id == driver.id)
            .first()
        )
        if owned_alert is None:
            raise ForbiddenError("You do not have permission to access this snapshot")

    settings = get_settings()
    file_path = (settings.snapshot_dir_path / filename).resolve()
    storage_root = settings.snapshot_dir_path.resolve()
    if storage_root not in file_path.parents or not file_path.is_file():
        raise NotFoundError("Snapshot file not found")
    return file_path


# --- Camera Devices & 3-tier Health Classification ---

def compute_device_health(device: CameraDevice, now: Optional[datetime] = None) -> DeviceHealthStatus:
    ref = now or _utcnow()
    if device.last_heartbeat_at is None:
        return "OFFLINE"

    last_hb = device.last_heartbeat_at
    if last_hb.tzinfo is None:
        last_hb = last_hb.replace(tzinfo=timezone.utc)

    age_seconds = (ref - last_hb).total_seconds()
    if age_seconds > 60.0:
        return "OFFLINE"
    if (not device.camera_ok) or device.last_fps < 20.0 or device.outbox_pending >= 10:
        return "ONLINE_DEGRADED"
    return "ONLINE_HEALTHY"


def to_device_response(device: CameraDevice) -> DeviceResponse:
    return DeviceResponse(
        id=device.id,
        device_code=device.device_code,
        vehicle_id=device.vehicle_id,
        license_plate=device.vehicle.license_plate if device.vehicle else None,
        last_heartbeat_at=device.last_heartbeat_at,
        last_fps=device.last_fps,
        outbox_pending=device.outbox_pending,
        camera_ok=device.camera_ok,
        health_status=compute_device_health(device),
        created_at=device.created_at,
    )


def record_heartbeat(device: CameraDevice, payload: HeartbeatRequest, db: Session) -> DeviceResponse:
    device.last_heartbeat_at = _utcnow()
    device.last_fps = payload.fps
    device.outbox_pending = payload.outbox_pending
    device.camera_ok = payload.camera_ok
    db.commit()
    db.refresh(device)
    return to_device_response(device)


def list_devices(db: Session) -> List[DeviceResponse]:
    devices = (
        db.query(CameraDevice)
        .options(joinedload(CameraDevice.vehicle))
        .order_by(CameraDevice.id.asc())
        .all()
    )
    return [to_device_response(d) for d in devices]


def register_device(payload: DeviceCreateRequest, db: Session) -> DeviceCreateResponse:
    code = payload.device_code.strip().upper()
    if db.query(CameraDevice).filter(CameraDevice.device_code == code).first():
        raise ConflictError(f"Camera device '{code}' already exists")
    if payload.vehicle_id is not None:
        if not db.query(Vehicle).filter(Vehicle.id == payload.vehicle_id).first():
            raise NotFoundError(f"Vehicle {payload.vehicle_id} not found")
        if db.query(CameraDevice).filter(CameraDevice.vehicle_id == payload.vehicle_id).first():
            raise ConflictError(f"Vehicle {payload.vehicle_id} already has a registered camera device")

    raw_key = generate_device_key()
    device = CameraDevice(
        device_code=code,
        device_key_hash=hash_device_key(raw_key),
        vehicle_id=payload.vehicle_id,
    )
    db.add(device)
    db.commit()
    db.refresh(device)
    return DeviceCreateResponse(device=to_device_response(device), device_key=raw_key)


def update_device(device_id: int, vehicle_id: Optional[int], db: Session) -> DeviceResponse:
    device = db.query(CameraDevice).filter(CameraDevice.id == device_id).first()
    if device is None:
        raise NotFoundError(f"Camera device {device_id} not found")
    if vehicle_id is not None:
        if not db.query(Vehicle).filter(Vehicle.id == vehicle_id).first():
            raise NotFoundError(f"Vehicle {vehicle_id} not found")
        existing = (
            db.query(CameraDevice)
            .filter(CameraDevice.vehicle_id == vehicle_id, CameraDevice.id != device_id)
            .first()
        )
        if existing:
            raise ConflictError(f"Vehicle {vehicle_id} already has a registered camera device")
    device.vehicle_id = vehicle_id
    db.commit()
    db.refresh(device)
    return to_device_response(device)


def delete_device(device_id: int, db: Session) -> None:
    device = db.query(CameraDevice).filter(CameraDevice.id == device_id).first()
    if device is None:
        raise NotFoundError(f"Camera device {device_id} not found")
    db.delete(device)
    db.commit()
