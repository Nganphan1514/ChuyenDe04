"""Integration Tests: Idempotent Edge Alerts, Lifecycle Transitions & 3-Tier Device Health."""
from datetime import datetime, timedelta, timezone

from backend.app.models.fleet import CameraDevice
from tests.integration.conftest import login_token


def test_idempotent_edge_alert_and_lifecycle_transitions(test_env):
    client = test_env["client"]
    admin_tok = login_token(client, "admin", "Admin@123")
    edge_headers = {"X-Device-Key": test_env["device_key"], "X-Device-Code": "CAM-01"}

    # Missing X-Device-Key rejected (401)
    unauth = client.post("/api/v1/internal/alerts", data={"event_id": "evt-no-key", "alert_type": "DROWSY"})
    assert unauth.status_code == 401

    # First delivery -> 201 Created
    first = client.post(
        "/api/v1/internal/alerts",
        headers=edge_headers,
        data={"event_id": "evt-idem-001", "alert_type": "DROWSY", "severity": "CRITICAL", "ear_value": "0.11"},
    )
    assert first.status_code == 201
    assert first.json()["idempotent_hit"] is False
    alert_id = first.json()["alert"]["id"]

    # Duplicate event_id retry -> 200 OK, idempotent_hit=True, no duplicate DB row
    second = client.post(
        "/api/v1/internal/alerts",
        headers=edge_headers,
        data={"event_id": "evt-idem-001", "alert_type": "DROWSY", "severity": "CRITICAL"},
    )
    assert second.status_code == 200
    assert second.json()["idempotent_hit"] is True
    assert second.json()["alert"]["id"] == alert_id

    # Invalid non-image snapshot rejected (400)
    bad_img = client.post(
        "/api/v1/internal/alerts",
        headers=edge_headers,
        data={"event_id": "evt-bad-img", "alert_type": "DROWSY"},
        files={"snapshot": ("evil.txt", b"not-an-image", "text/plain")},
    )
    assert bad_img.status_code == 400

    # Valid lifecycle: NEW -> ACKNOWLEDGED -> RESOLVED
    admin_headers = {"Authorization": f"Bearer {admin_tok}"}
    ack = client.patch(
        f"/api/v1/alerts/{alert_id}/status",
        headers=admin_headers,
        json={"status": "ACKNOWLEDGED", "resolution_note": "Đang gọi tài xế"},
    )
    assert ack.status_code == 200
    assert ack.json()["status"] == "ACKNOWLEDGED"

    res = client.patch(
        f"/api/v1/alerts/{alert_id}/status",
        headers=admin_headers,
        json={"status": "RESOLVED", "resolution_note": "Tài xế đã tấp nghỉ"},
    )
    assert res.status_code == 200
    assert res.json()["status"] == "RESOLVED"

    # Terminal state cannot transition back -> 400
    bad_transition = client.patch(
        f"/api/v1/alerts/{alert_id}/status",
        headers=admin_headers,
        json={"status": "ACKNOWLEDGED"},
    )
    assert bad_transition.status_code == 400


def test_device_heartbeat_3_tier_health_classification(test_env):
    client = test_env["client"]
    admin_tok = login_token(client, "admin", "Admin@123")
    edge_headers = {"X-Device-Key": test_env["device_key"], "X-Device-Code": "CAM-01"}
    admin_headers = {"Authorization": f"Bearer {admin_tok}"}

    # 1. Healthy heartbeat
    hb1 = client.post(
        "/api/v1/internal/heartbeat",
        headers=edge_headers,
        json={"device_code": "CAM-01", "fps": 29.5, "outbox_pending": 0, "camera_ok": True},
    )
    assert hb1.status_code == 200
    assert hb1.json()["health_status"] == "ONLINE_HEALTHY"

    # 2. Degraded heartbeat (low FPS or backlog >= 10)
    hb2 = client.post(
        "/api/v1/internal/heartbeat",
        headers=edge_headers,
        json={"device_code": "CAM-01", "fps": 12.0, "outbox_pending": 14, "camera_ok": True},
    )
    assert hb2.status_code == 200
    assert hb2.json()["health_status"] == "ONLINE_DEGRADED"

    # 3. Stale heartbeat (> 60s old) -> OFFLINE
    db = test_env["session_factory"]()
    cam = db.query(CameraDevice).filter(CameraDevice.device_code == "CAM-01").first()
    cam.last_heartbeat_at = datetime.now(timezone.utc) - timedelta(seconds=120)
    db.commit()
    db.close()

    devices = client.get("/api/v1/devices", headers=admin_headers)
    assert devices.status_code == 200
    assert devices.json()[0]["health_status"] == "OFFLINE"
