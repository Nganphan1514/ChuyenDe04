"""Integration Tests: Vietnamese QR CCCD Parser, Driver Masking & Conflict-Free Schedules."""
from tests.integration.conftest import login_token


def test_parse_vietnam_cccd_qr_valid_and_invalid(test_env):
    client = test_env["client"]
    admin_tok = login_token(client, "admin", "Admin@123")
    headers = {"Authorization": f"Bearer {admin_tok}"}

    valid = client.post(
        "/api/v1/drivers/parse-cccd-qr",
        headers=headers,
        json={"raw_qr": "079200099988|272123456|LÊ MINH TUẤN|20081993|Nam|Hải Châu, Đà Nẵng|12052021"},
    )
    assert valid.status_code == 200
    data = valid.json()
    assert data["cccd_number"] == "079200099988"
    assert data["date_of_birth"] == "1993-08-20"
    assert data["suggested_username"] == "leminhtuan"

    invalid = client.post(
        "/api/v1/drivers/parse-cccd-qr",
        headers=headers,
        json={"raw_qr": "INVALID_QR_STRING"},
    )
    assert invalid.status_code == 422


def test_driver_creation_masking_and_duplicate_conflict(test_env):
    client = test_env["client"]
    admin_tok = login_token(client, "admin", "Admin@123")
    headers = {"Authorization": f"Bearer {admin_tok}"}

    payload = {
        "username": "leminhtuan",
        "password": "Password@123",
        "full_name": "Lê Minh Tuấn",
        "cccd_number": "079200099988",
        "phone": "0905111222",
    }
    created = client.post("/api/v1/drivers", headers=headers, json=payload)
    assert created.status_code == 201
    assert created.json()["cccd_number"] == "079******988"

    # Duplicate username/CCCD returns 409 Conflict
    dup = client.post("/api/v1/drivers", headers=headers, json=payload)
    assert dup.status_code == 409


def test_schedule_overlap_prevention_returns_409(test_env):
    client = test_env["client"]
    admin_tok = login_token(client, "admin", "Admin@123")
    headers = {"Authorization": f"Bearer {admin_tok}"}
    d1_id, d2_id = test_env["ids"]["d1_id"], test_env["ids"]["d2_id"]
    v1_id, v2_id = test_env["ids"]["v1_id"], test_env["ids"]["v2_id"]

    # Base schedule: 08:00 - 12:00
    s1 = client.post(
        "/api/v1/schedules",
        headers=headers,
        json={
            "driver_id": d1_id,
            "vehicle_id": v1_id,
            "route_name": "Đà Nẵng - Huế",
            "start_time": "2026-12-10T08:00:00Z",
            "end_time": "2026-12-10T12:00:00Z",
        },
    )
    assert s1.status_code == 201

    # Overlapping driver (same driver d1, different vehicle v2, 10:00 - 14:00) -> 409
    s_driver_conflict = client.post(
        "/api/v1/schedules",
        headers=headers,
        json={
            "driver_id": d1_id,
            "vehicle_id": v2_id,
            "route_name": "Đà Nẵng - Quảng Nam",
            "start_time": "2026-12-10T10:00:00Z",
            "end_time": "2026-12-10T14:00:00Z",
        },
    )
    assert s_driver_conflict.status_code == 409

    # Overlapping vehicle (different driver d2, same vehicle v1, 11:00 - 15:00) -> 409
    s_vehicle_conflict = client.post(
        "/api/v1/schedules",
        headers=headers,
        json={
            "driver_id": d2_id,
            "vehicle_id": v1_id,
            "route_name": "Đà Nẵng - Quảng Ngãi",
            "start_time": "2026-12-10T11:00:00Z",
            "end_time": "2026-12-10T15:00:00Z",
        },
    )
    assert s_vehicle_conflict.status_code == 409

    # Non-overlapping adjacent schedule (12:00 - 16:00) -> 201 OK
    s_ok = client.post(
        "/api/v1/schedules",
        headers=headers,
        json={
            "driver_id": d1_id,
            "vehicle_id": v1_id,
            "route_name": "Huế - Đà Nẵng",
            "start_time": "2026-12-10T12:00:00Z",
            "end_time": "2026-12-10T16:00:00Z",
        },
    )
    assert s_ok.status_code == 201
