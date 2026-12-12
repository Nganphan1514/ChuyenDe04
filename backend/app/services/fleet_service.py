"""Fleet business logic: Vehicles, Conflict-Free Schedules, Incidents, Notifications."""
from datetime import datetime, timezone
from typing import List, Optional

from sqlalchemy import or_
from sqlalchemy.orm import Session, joinedload

from backend.app.core.exceptions import AppError, ConflictError, ForbiddenError, NotFoundError
from backend.app.models.fleet import Schedule, Vehicle
from backend.app.models.operations import Incident, Notification
from backend.app.models.user import Driver, User
from backend.app.schemas.incident import IncidentAdminUpdateRequest, IncidentCreateRequest, IncidentResponse
from backend.app.schemas.notification import NotificationCreateRequest, NotificationResponse
from backend.app.schemas.schedule import ScheduleCreateRequest, ScheduleResponse, ScheduleUpdateRequest
from backend.app.schemas.vehicle import VehicleCreateRequest, VehicleResponse, VehicleUpdateRequest


def _to_vehicle_response(v: Vehicle) -> VehicleResponse:
    return VehicleResponse(
        id=v.id,
        license_plate=v.license_plate,
        model=v.model,
        vehicle_type=v.vehicle_type,
        status=v.status,
        default_driver_id=v.default_driver_id,
        default_driver_name=v.default_driver.user.full_name if v.default_driver and v.default_driver.user else None,
        created_at=v.created_at,
    )


def _to_utc(dt: datetime) -> datetime:
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def list_vehicles(db: Session) -> List[VehicleResponse]:
    vehicles = (
        db.query(Vehicle)
        .options(joinedload(Vehicle.default_driver).joinedload(Driver.user))
        .order_by(Vehicle.id.desc())
        .all()
    )
    return [_to_vehicle_response(v) for v in vehicles]


def create_vehicle(payload: VehicleCreateRequest, db: Session) -> VehicleResponse:
    plate = payload.license_plate.strip().upper()
    if db.query(Vehicle).filter(Vehicle.license_plate == plate).first():
        raise ConflictError(f"Vehicle with license plate '{plate}' already exists")
    if payload.default_driver_id is not None:
        if not db.query(Driver).filter(Driver.id == payload.default_driver_id).first():
            raise NotFoundError(f"Default driver {payload.default_driver_id} not found")

    vehicle = Vehicle(
        license_plate=plate,
        model=payload.model.strip(),
        vehicle_type=payload.vehicle_type.strip(),
        status=payload.status,
        default_driver_id=payload.default_driver_id,
    )
    db.add(vehicle)
    db.commit()
    db.refresh(vehicle)
    return _to_vehicle_response(vehicle)


def update_vehicle(vehicle_id: int, payload: VehicleUpdateRequest, db: Session) -> VehicleResponse:
    vehicle = db.query(Vehicle).filter(Vehicle.id == vehicle_id).first()
    if vehicle is None:
        raise NotFoundError(f"Vehicle {vehicle_id} not found")

    if payload.license_plate is not None:
        plate = payload.license_plate.strip().upper()
        dup = db.query(Vehicle).filter(Vehicle.license_plate == plate, Vehicle.id != vehicle_id).first()
        if dup:
            raise ConflictError(f"Vehicle with license plate '{plate}' already exists")
        vehicle.license_plate = plate
    if payload.model is not None:
        vehicle.model = payload.model.strip()
    if payload.vehicle_type is not None:
        vehicle.vehicle_type = payload.vehicle_type.strip()
    if payload.status is not None:
        vehicle.status = payload.status
    if payload.default_driver_id is not None:
        if not db.query(Driver).filter(Driver.id == payload.default_driver_id).first():
            raise NotFoundError(f"Driver {payload.default_driver_id} not found")
        vehicle.default_driver_id = payload.default_driver_id

    db.commit()
    db.refresh(vehicle)
    return _to_vehicle_response(vehicle)


def delete_vehicle(vehicle_id: int, db: Session) -> None:
    vehicle = db.query(Vehicle).filter(Vehicle.id == vehicle_id).first()
    if vehicle is None:
        raise NotFoundError(f"Vehicle {vehicle_id} not found")
    active_sched = (
        db.query(Schedule)
        .filter(Schedule.vehicle_id == vehicle_id, Schedule.status.in_(["SCHEDULED", "IN_PROGRESS"]))
        .first()
    )
    if active_sched:
        raise ConflictError("Cannot delete vehicle with active or upcoming schedules")
    db.delete(vehicle)
    db.commit()


# --- Schedules (with strict overlap prevention on driver_id AND vehicle_id) ---

def _to_schedule_response(s: Schedule) -> ScheduleResponse:
    return ScheduleResponse(
        id=s.id,
        driver_id=s.driver_id,
        driver_name=s.driver.user.full_name if s.driver and s.driver.user else None,
        vehicle_id=s.vehicle_id,
        license_plate=s.vehicle.license_plate if s.vehicle else None,
        route_name=s.route_name,
        start_time=s.start_time,
        end_time=s.end_time,
        status=s.status,
        created_at=s.created_at,
    )


def _assert_no_schedule_conflict(
    db: Session,
    driver_id: int,
    vehicle_id: int,
    start_time: datetime,
    end_time: datetime,
    exclude_schedule_id: Optional[int] = None,
) -> None:
    start_utc = _to_utc(start_time)
    end_utc = _to_utc(end_time)
    if end_utc <= start_utc:
        raise AppError("end_time must be strictly greater than start_time", status_code=422)

    query = db.query(Schedule).filter(
        Schedule.status.in_(["SCHEDULED", "IN_PROGRESS"]),
        Schedule.start_time < end_utc,
        Schedule.end_time > start_utc,
        or_(Schedule.driver_id == driver_id, Schedule.vehicle_id == vehicle_id),
    )
    if exclude_schedule_id is not None:
        query = query.filter(Schedule.id != exclude_schedule_id)

    conflict = query.first()
    if conflict is not None:
        reasons = []
        if conflict.driver_id == driver_id:
            reasons.append(f"driver_id={driver_id}")
        if conflict.vehicle_id == vehicle_id:
            reasons.append(f"vehicle_id={vehicle_id}")
        raise ConflictError(
            f"Schedule overlap detected for {', '.join(reasons)} "
            f"with existing schedule #{conflict.id} ({conflict.start_time.isoformat()} - {conflict.end_time.isoformat()})"
        )


def list_schedules(
    db: Session,
    driver_id: Optional[int] = None,
    vehicle_id: Optional[int] = None,
    status_filter: Optional[str] = None,
) -> List[ScheduleResponse]:
    q = db.query(Schedule).options(
        joinedload(Schedule.driver).joinedload(Driver.user),
        joinedload(Schedule.vehicle),
    )
    if driver_id is not None:
        q = q.filter(Schedule.driver_id == driver_id)
    if vehicle_id is not None:
        q = q.filter(Schedule.vehicle_id == vehicle_id)
    if status_filter:
        q = q.filter(Schedule.status == status_filter)
    return [_to_schedule_response(s) for s in q.order_by(Schedule.start_time.desc()).all()]


def create_schedule(payload: ScheduleCreateRequest, db: Session) -> ScheduleResponse:
    if not db.query(Driver).filter(Driver.id == payload.driver_id).first():
        raise NotFoundError(f"Driver {payload.driver_id} not found")
    if not db.query(Vehicle).filter(Vehicle.id == payload.vehicle_id).first():
        raise NotFoundError(f"Vehicle {payload.vehicle_id} not found")

    _assert_no_schedule_conflict(
        db=db,
        driver_id=payload.driver_id,
        vehicle_id=payload.vehicle_id,
        start_time=payload.start_time,
        end_time=payload.end_time,
    )

    schedule = Schedule(
        driver_id=payload.driver_id,
        vehicle_id=payload.vehicle_id,
        route_name=payload.route_name.strip(),
        start_time=payload.start_time,
        end_time=payload.end_time,
        status="SCHEDULED",
    )
    db.add(schedule)
    db.commit()
    db.refresh(schedule)
    return _to_schedule_response(schedule)


def update_schedule(schedule_id: int, payload: ScheduleUpdateRequest, db: Session) -> ScheduleResponse:
    schedule = db.query(Schedule).filter(Schedule.id == schedule_id).first()
    if schedule is None:
        raise NotFoundError(f"Schedule {schedule_id} not found")

    new_driver_id = payload.driver_id if payload.driver_id is not None else schedule.driver_id
    new_vehicle_id = payload.vehicle_id if payload.vehicle_id is not None else schedule.vehicle_id
    new_start = payload.start_time if payload.start_time is not None else schedule.start_time
    new_end = payload.end_time if payload.end_time is not None else schedule.end_time
    new_status = payload.status if payload.status is not None else schedule.status

    if new_status in ("SCHEDULED", "IN_PROGRESS"):
        _assert_no_schedule_conflict(
            db=db,
            driver_id=new_driver_id,
            vehicle_id=new_vehicle_id,
            start_time=new_start,
            end_time=new_end,
            exclude_schedule_id=schedule_id,
        )

    schedule.driver_id = new_driver_id
    schedule.vehicle_id = new_vehicle_id
    schedule.start_time = new_start
    schedule.end_time = new_end
    schedule.status = new_status
    if payload.route_name is not None:
        schedule.route_name = payload.route_name.strip()

    db.commit()
    db.refresh(schedule)
    return _to_schedule_response(schedule)


def delete_schedule(schedule_id: int, db: Session) -> None:
    schedule = db.query(Schedule).filter(Schedule.id == schedule_id).first()
    if schedule is None:
        raise NotFoundError(f"Schedule {schedule_id} not found")
    db.delete(schedule)
    db.commit()


# --- Incidents ---

def _to_incident_response(inc: Incident) -> IncidentResponse:
    return IncidentResponse(
        id=inc.id,
        driver_id=inc.driver_id,
        driver_name=inc.driver.user.full_name if inc.driver and inc.driver.user else None,
        vehicle_id=inc.vehicle_id,
        license_plate=inc.vehicle.license_plate if inc.vehicle else None,
        title=inc.title,
        description=inc.description,
        status=inc.status,
        admin_response=inc.admin_response,
        resolved_by=inc.resolved_by,
        created_at=inc.created_at,
        updated_at=inc.updated_at,
    )


def create_incident(driver: Driver, payload: IncidentCreateRequest, db: Session) -> IncidentResponse:
    if payload.vehicle_id is not None:
        if not db.query(Vehicle).filter(Vehicle.id == payload.vehicle_id).first():
            raise NotFoundError(f"Vehicle {payload.vehicle_id} not found")
    incident = Incident(
        driver_id=driver.id,
        vehicle_id=payload.vehicle_id,
        title=payload.title.strip(),
        description=payload.description.strip(),
        status="OPEN",
    )
    db.add(incident)
    db.commit()
    db.refresh(incident)
    return _to_incident_response(incident)


def list_incidents_for_user(user: User, db: Session) -> List[IncidentResponse]:
    q = db.query(Incident).options(
        joinedload(Incident.driver).joinedload(Driver.user),
        joinedload(Incident.vehicle),
    )
    if user.role == "DRIVER":
        driver = db.query(Driver).filter(Driver.user_id == user.id).first()
        if driver is None:
            return []
        q = q.filter(Incident.driver_id == driver.id)
    return [_to_incident_response(i) for i in q.order_by(Incident.created_at.desc()).all()]


def respond_to_incident(
    incident_id: int, payload: IncidentAdminUpdateRequest, actor: User, db: Session
) -> IncidentResponse:
    incident = db.query(Incident).filter(Incident.id == incident_id).first()
    if incident is None:
        raise NotFoundError(f"Incident {incident_id} not found")
    incident.status = payload.status
    incident.admin_response = payload.admin_response.strip()
    incident.resolved_by = actor.id
    db.commit()
    db.refresh(incident)
    return _to_incident_response(incident)


# --- Notifications ---

def _to_notification_response(n: Notification) -> NotificationResponse:
    return NotificationResponse(
        id=n.id,
        recipient_user_id=n.recipient_user_id,
        sender_user_id=n.sender_user_id,
        title=n.title,
        message=n.message,
        is_read=n.is_read,
        created_at=n.created_at,
    )


def create_notification(payload: NotificationCreateRequest, sender: User, db: Session) -> NotificationResponse:
    recipient = db.query(User).filter(User.id == payload.recipient_user_id).first()
    if recipient is None:
        raise NotFoundError(f"Recipient user {payload.recipient_user_id} not found")
    notif = Notification(
        recipient_user_id=recipient.id,
        sender_user_id=sender.id,
        title=payload.title.strip(),
        message=payload.message.strip(),
        is_read=False,
    )
    db.add(notif)
    db.commit()
    db.refresh(notif)
    return _to_notification_response(notif)


def list_my_notifications(user: User, db: Session) -> List[NotificationResponse]:
    items = (
        db.query(Notification)
        .filter(Notification.recipient_user_id == user.id)
        .order_by(Notification.created_at.desc())
        .all()
    )
    return [_to_notification_response(n) for n in items]


def list_all_notifications(db: Session) -> List[NotificationResponse]:
    items = db.query(Notification).order_by(Notification.created_at.desc()).all()
    return [_to_notification_response(n) for n in items]


def mark_notification_read(notification_id: int, user: User, db: Session) -> NotificationResponse:
    notif = db.query(Notification).filter(Notification.id == notification_id).first()
    if notif is None:
        raise NotFoundError(f"Notification {notification_id} not found")
    if notif.recipient_user_id != user.id:
        raise ForbiddenError("Cannot mark another user's notification as read")
    notif.is_read = True
    db.commit()
    db.refresh(notif)
    return _to_notification_response(notif)
