"""Shared pytest fixtures for Backend API integration & security tests."""
from datetime import date
import os
from pathlib import Path
import tempfile

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from backend.app.core.config import get_settings
from backend.app.core.database import Base, get_db
from backend.app.core.security import hash_device_key, hash_password
from backend.app.main import create_app
from backend.app.models.fleet import CameraDevice, Vehicle
from backend.app.models.user import Driver, User
from backend.app.services.auth_service import login_rate_limiter

TEST_DEVICE_KEY = "sa_dev_test_integration_key_001"


@pytest.fixture()
def test_env(tmp_path: Path, monkeypatch):
    login_rate_limiter.reset_all()
    snap_dir = tmp_path / "snapshots"
    snap_dir.mkdir(parents=True, exist_ok=True)
    monkeypatch.setenv("SNAPSHOT_STORAGE_DIR", str(snap_dir))
    monkeypatch.setenv("APP_ENV", "testing")
    get_settings.cache_clear()

    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)

    db = TestingSessionLocal()
    admin = User(
        username="admin",
        password_hash=hash_password("Admin@123"),
        full_name="Admin Test",
        role="ADMIN",
        is_active=True,
        token_version=1,
    )
    u1 = User(
        username="driver01",
        password_hash=hash_password("Driver@123"),
        full_name="Nguyễn Văn An",
        role="DRIVER",
        is_active=True,
        token_version=1,
    )
    u2 = User(
        username="driver02",
        password_hash=hash_password("Driver@123"),
        full_name="Trần Văn Bình",
        role="DRIVER",
        is_active=True,
        token_version=1,
    )
    db.add_all([admin, u1, u2])
    db.flush()

    d1 = Driver(user_id=u1.id, cccd_number="079200012345", date_of_birth=date(1995, 5, 15), phone="0901111111")
    d2 = Driver(user_id=u2.id, cccd_number="079200067890", date_of_birth=date(1993, 8, 20), phone="0902222222")
    db.add_all([d1, d2])
    db.flush()

    v1 = Vehicle(license_plate="43A-9999", model="Hyundai 15T", vehicle_type="TRUCK", default_driver_id=d1.id)
    v2 = Vehicle(license_plate="43B-5678", model="Thaco 10T", vehicle_type="TRUCK", default_driver_id=d2.id)
    db.add_all([v1, v2])
    db.flush()

    cam = CameraDevice(
        device_code="CAM-01",
        device_key_hash=hash_device_key(TEST_DEVICE_KEY),
        vehicle_id=v1.id,
    )
    db.add(cam)
    db.commit()

    ids = {"admin_id": admin.id, "d1_id": d1.id, "d2_id": d2.id, "v1_id": v1.id, "v2_id": v2.id, "cam_id": cam.id}
    db.close()

    app = create_app()

    def _override_get_db():
        session = TestingSessionLocal()
        try:
            yield session
        finally:
            session.close()

    app.dependency_overrides[get_db] = _override_get_db

    with TestClient(app) as client:
        yield {
            "client": client,
            "session_factory": TestingSessionLocal,
            "ids": ids,
            "device_key": TEST_DEVICE_KEY,
        }

    get_settings.cache_clear()


def login_token(client: TestClient, username: str, password: str) -> str:
    resp = client.post("/api/v1/auth/login", json={"username": username, "password": password})
    assert resp.status_code == 200, resp.text
    return resp.json()["access_token"]
