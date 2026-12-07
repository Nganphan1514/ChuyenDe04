"""Aggregate export of all SQLAlchemy ORM models for Alembic autogenerate."""
from backend.app.models.fleet import CameraDevice, DrivingSession, Schedule, Vehicle
from backend.app.models.operations import AlertEvent, AuditLog, Incident, Notification
from backend.app.models.user import Driver, User

__all__ = [
    "User",
    "Driver",
    "Vehicle",
    "CameraDevice",
    "Schedule",
    "DrivingSession",
    "AlertEvent",
    "Incident",
    "Notification",
    "AuditLog",
]
