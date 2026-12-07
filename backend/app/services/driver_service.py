"""Driver management service with atomic user+driver creation and PII masking."""
from typing import List

from sqlalchemy.orm import Session, joinedload

from backend.app.core.exceptions import ConflictError, NotFoundError
from backend.app.core.security import hash_password
from backend.app.models.fleet import Schedule
from backend.app.models.operations import AuditLog
from backend.app.models.user import Driver, User
from backend.app.schemas.driver import (
    DriverCreateRequest,
    DriverResponse,
    DriverSelfUpdateRequest,
    DriverUpdateRequest,
)


def mask_sensitive_id(value: str) -> str:
    """Mask CCCD / license numbers to preserve privacy in list views (e.g. 079******345)."""
    if not value or len(value) <= 6:
        return "***"
    return f"{value[:3]}{'*' * (len(value) - 6)}{value[-3:]}"


def _to_driver_response(driver: Driver, mask_pii: bool = True) -> DriverResponse:
    user = driver.user
    return DriverResponse(
        id=driver.id,
        user_id=driver.user_id,
        username=user.username,
        full_name=user.full_name,
        is_active=user.is_active,
        cccd_number=mask_sensitive_id(driver.cccd_number) if mask_pii else driver.cccd_number,
        date_of_birth=driver.date_of_birth,
        gender=driver.gender,
        address=driver.address,
        phone=driver.phone,
        license_number=mask_sensitive_id(driver.license_number)
        if (mask_pii and driver.license_number)
        else driver.license_number,
        created_at=driver.created_at,
    )


def list_drivers(db: Session) -> List[DriverResponse]:
    drivers = (
        db.query(Driver)
        .options(joinedload(Driver.user))
        .join(User)
        .order_by(Driver.id.desc())
        .all()
    )
    return [_to_driver_response(d, mask_pii=True) for d in drivers]


def get_driver_profile(driver: Driver) -> DriverResponse:
    return _to_driver_response(driver, mask_pii=False)


def create_driver(payload: DriverCreateRequest, actor: User, db: Session) -> DriverResponse:
    username = payload.username.strip()
    cccd = payload.cccd_number.strip()

    if db.query(User).filter(User.username == username).first():
        raise ConflictError(f"Username '{username}' already exists")
    if db.query(Driver).filter(Driver.cccd_number == cccd).first():
        raise ConflictError(f"CCCD number '{cccd}' already exists")

    user = User(
        username=username,
        password_hash=hash_password(payload.password),
        full_name=payload.full_name.strip(),
        role="DRIVER",
        is_active=True,
        token_version=1,
    )
    db.add(user)
    db.flush()

    driver = Driver(
        user_id=user.id,
        cccd_number=cccd,
        date_of_birth=payload.date_of_birth,
        gender=payload.gender,
        address=payload.address,
        phone=payload.phone,
        license_number=payload.license_number,
    )
    db.add(driver)
    db.flush()

    db.add(
        AuditLog(
            actor_user_id=actor.id,
            action="CREATE_DRIVER",
            entity_type="driver",
            entity_id=driver.id,
            detail=f"Created driver username={username}",
        )
    )
    db.commit()
    db.refresh(driver)
    return _to_driver_response(driver, mask_pii=True)


def update_driver(driver_id: int, payload: DriverUpdateRequest, actor: User, db: Session) -> DriverResponse:
    driver = db.query(Driver).filter(Driver.id == driver_id).first()
    if driver is None:
        raise NotFoundError(f"Driver {driver_id} not found")

    user = driver.user
    if payload.full_name is not None:
        user.full_name = payload.full_name.strip()
    if payload.date_of_birth is not None:
        driver.date_of_birth = payload.date_of_birth
    if payload.gender is not None:
        driver.gender = payload.gender
    if payload.address is not None:
        driver.address = payload.address
    if payload.phone is not None:
        driver.phone = payload.phone
    if payload.license_number is not None:
        driver.license_number = payload.license_number
    if payload.is_active is not None and payload.is_active != user.is_active:
        user.is_active = payload.is_active
        if not payload.is_active:
            # Immediately revoke all active JWT tokens when deactivating account
            user.token_version += 1
        db.add(
            AuditLog(
                actor_user_id=actor.id,
                action="TOGGLE_DRIVER_ACTIVE",
                entity_type="driver",
                entity_id=driver.id,
                detail=f"Set is_active={payload.is_active}",
            )
        )

    db.commit()
    db.refresh(driver)
    return _to_driver_response(driver, mask_pii=True)


def delete_driver(driver_id: int, actor: User, db: Session) -> None:
    driver = db.query(Driver).filter(Driver.id == driver_id).first()
    if driver is None:
        raise NotFoundError(f"Driver {driver_id} not found")

    active_schedule = (
        db.query(Schedule)
        .filter(Schedule.driver_id == driver_id, Schedule.status.in_(["SCHEDULED", "IN_PROGRESS"]))
        .first()
    )
    if active_schedule:
        raise ConflictError("Cannot delete driver with active or upcoming schedules")

    user = driver.user
    user.is_active = False
    user.token_version += 1
    db.add(
        AuditLog(
            actor_user_id=actor.id,
            action="DEACTIVATE_DRIVER",
            entity_type="driver",
            entity_id=driver.id,
            detail=f"Deactivated driver username={user.username}",
        )
    )
    db.commit()


def update_self_profile(driver: Driver, payload: DriverSelfUpdateRequest, db: Session) -> DriverResponse:
    if payload.phone is not None:
        driver.phone = payload.phone.strip()
    if payload.address is not None:
        driver.address = payload.address.strip()
    db.commit()
    db.refresh(driver)
    return _to_driver_response(driver, mask_pii=False)
