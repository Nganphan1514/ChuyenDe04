"""Integration tests for Login Rate Limiting, Change Password, Devices CRUD, Notifications History, Sessions & SSE."""
import asyncio
import threading

from backend.app.services.auth_service import login_rate_limiter
from backend.app.services.sse_manager import SSEManager
from tests.integration.conftest import login_token


def test_change_password_revokes_old_token_and_rate_limiter(test_env):
    client = test_env["client"]
    driver_token = login_token(client, "driver01", "Driver@123")
    headers = {"Authorization": f"Bearer {driver_token}"}

    # Wrong current password rejected
    bad = client.post(
        "/api/v1/auth/change-password",
        json={"current_password": "WrongPassword", "new_password": "NewDriver@456"},
        headers=headers,
    )
    assert bad.status_code == 400

    # Valid password change rotates token_version and returns fresh token
    ok = client.post(
        "/api/v1/auth/change-password",
        json={"current_password": "Driver@123", "new_password": "NewDriver@456"},
        headers=headers,
    )
    assert ok.status_code == 200
    new_token = ok.json()["access_token"]

    # Old token is immediately rejected (fail-closed)
    assert client.get("/api/v1/auth/me", headers=headers).status_code == 401
    # New token works
    assert client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {new_token}"}).status_code == 200

    # Brute-force rate limiter triggers 429 after 10 failed attempts
    for _ in range(10):
        resp = client.post("/api/v1/auth/login", json={"username": "driver01", "password": "BadPassword1"})
        assert resp.status_code == 401
    blocked = client.post("/api/v1/auth/login", json={"username": "driver01", "password": "NewDriver@456"})
    assert blocked.status_code == 429
    login_rate_limiter.reset_all()


def test_devices_crud_notifications_history_and_driving_sessions(test_env):
    client = test_env["client"]
    ids = test_env["ids"]
    admin_headers = {"Authorization": f"Bearer {login_token(client, 'admin', 'Admin@123')}"}
    driver_headers = {"Authorization": f"Bearer {login_token(client, 'driver01', 'Driver@123')}"}

    # Register, update, and delete camera device
    created = client.post("/api/v1/devices", json={"device_code": "CAM-99"}, headers=admin_headers)
    assert created.status_code == 201
    dev_id = created.json()["device"]["id"]
    assert created.json()["device_key"].startswith("sa_dev_")

    updated = client.put(f"/api/v1/devices/{dev_id}", json={"vehicle_id": None}, headers=admin_headers)
    assert updated.status_code == 200
    assert updated.json()["device_code"] == "CAM-99"

    deleted = client.delete(f"/api/v1/devices/{dev_id}", headers=admin_headers)
    assert deleted.status_code == 204

    # Lookup driver01 user_id via /api/v1/drivers
    drivers = client.get("/api/v1/drivers", headers=admin_headers).json()
    d1_user_id = next(d["user_id"] for d in drivers if d["id"] == ids["d1_id"])

    # Admin notification history
    sent = client.post(
        "/api/v1/notifications",
        json={
            "recipient_user_id": d1_user_id,
            "title": "Nhắc nghỉ giữa ca",
            "message": "Vui lòng dừng nghỉ tại trạm Hải Vân.",
        },
        headers=admin_headers,
    )
    assert sent.status_code == 201
    all_notes = client.get("/api/v1/notifications", headers=admin_headers)
    assert all_notes.status_code == 200
    assert len(all_notes.json()) >= 1
    assert client.get("/api/v1/notifications", headers=driver_headers).status_code == 403

    # Driving sessions start -> list -> end
    started = client.post(
        "/api/v1/sessions/start",
        json={
            "driver_id": ids["d1_id"],
            "vehicle_id": ids["v1_id"],
            "calibrated_ear_base": 0.31,
        },
        headers=admin_headers,
    )
    assert started.status_code == 201
    session_id = started.json()["id"]
    assert started.json()["status"] == "ACTIVE"

    # Duplicate active session on same vehicle rejected (409)
    dup = client.post(
        "/api/v1/sessions/start",
        json={"driver_id": ids["d1_id"], "vehicle_id": ids["v1_id"]},
        headers=admin_headers,
    )
    assert dup.status_code == 409

    # Driver can list own sessions
    my_sessions = client.get("/api/v1/sessions", headers=driver_headers)
    assert my_sessions.status_code == 200
    assert any(s["id"] == session_id for s in my_sessions.json())

    ended = client.patch(f"/api/v1/sessions/{session_id}/end", headers=admin_headers)
    assert ended.status_code == 200
    assert ended.json()["status"] == "COMPLETED"
    assert ended.json()["ended_at"] is not None


def test_sse_manager_publish_sync_is_thread_safe():
    async def _run():
        mgr = SSEManager()
        q = mgr.subscribe()

        def _worker():
            mgr.publish_sync("alert_updated", {"id": 42, "status": "ACKNOWLEDGED"})

        t = threading.Thread(target=_worker)
        t.start()
        t.join(timeout=2.0)

        msg = await asyncio.wait_for(q.get(), timeout=2.0)
        assert "event: alert_updated" in msg
        assert '"id": 42' in msg
        mgr.unsubscribe(q)

    asyncio.run(_run())


def test_sse_stream_requires_bearer_header_and_rejects_query_token(test_env):
    client = test_env["client"]
    admin_tok = login_token(client, "admin", "Admin@123")
    driver_tok = login_token(client, "driver01", "Driver@123")

    # Query-string ?token= must be strictly rejected (prevents JWT exposure in URLs/logs)
    query_resp = client.get(f"/api/v1/events/stream?token={admin_tok}")
    assert query_resp.status_code == 401

    # Driver role with Bearer header must be forbidden (Admin-only stream)
    driver_resp = client.get("/api/v1/events/stream", headers={"Authorization": f"Bearer {driver_tok}"})
    assert driver_resp.status_code == 403

    # Admin role with Authorization: Bearer header establishes SSE stream
    with client.stream("GET", "/api/v1/events/stream", headers={"Authorization": f"Bearer {admin_tok}"}) as resp:
        assert resp.status_code == 200
        assert "text/event-stream" in resp.headers.get("content-type", "")
        first_line = next(resp.iter_lines())
        assert "event: connected" in first_line
