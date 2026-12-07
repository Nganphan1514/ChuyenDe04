"""Integration & Security Tests: JWT Fail-Closed Revocation, 2-Role RBAC & IDOR Guard."""
from tests.integration.conftest import login_token

MINIMAL_JPEG = b"\xff\xd8\xff\xe0\x00\x10JFIF\x00\x01\x01\x00\x00\x01\x00\x01\x00\x00\xff\xd9"


def test_login_refresh_and_logout_fail_closed_revocation(test_env):
    client = test_env["client"]
    login_res = client.post("/api/v1/auth/login", json={"username": "driver01", "password": "Driver@123"})
    assert login_res.status_code == 200
    body = login_res.json()
    access = body["access_token"]
    refresh = body["refresh_token"]

    # Token works before logout
    me_res = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {access}"})
    assert me_res.status_code == 200
    assert me_res.json()["username"] == "driver01"

    # Refresh works
    ref_res = client.post("/api/v1/auth/refresh", json={"refresh_token": refresh})
    assert ref_res.status_code == 200

    # Logout increments token_version -> old access & refresh tokens immediately rejected (401)
    out_res = client.post("/api/v1/auth/logout", headers={"Authorization": f"Bearer {access}"})
    assert out_res.status_code == 200

    assert client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {access}"}).status_code == 401
    assert client.post("/api/v1/auth/refresh", json={"refresh_token": refresh}).status_code == 401


def test_admin_deactivate_driver_immediately_revokes_token(test_env):
    client = test_env["client"]
    admin_tok = login_token(client, "admin", "Admin@123")
    d1_tok = login_token(client, "driver01", "Driver@123")
    d1_id = test_env["ids"]["d1_id"]

    # Deactivate driver01
    upd = client.put(
        f"/api/v1/drivers/{d1_id}",
        headers={"Authorization": f"Bearer {admin_tok}"},
        json={"is_active": False},
    )
    assert upd.status_code == 200

    # Driver01's existing token must fail immediately with 401
    assert client.get("/api/v1/drivers/me", headers={"Authorization": f"Bearer {d1_tok}"}).status_code == 401


def test_rbac_driver_blocked_from_admin_routes(test_env):
    client = test_env["client"]
    d1_tok = login_token(client, "driver01", "Driver@123")
    headers = {"Authorization": f"Bearer {d1_tok}"}

    assert client.get("/api/v1/drivers", headers=headers).status_code == 403
    assert client.get("/api/v1/devices", headers=headers).status_code == 403
    assert client.get("/api/v1/alerts", headers=headers).status_code == 403


def test_snapshot_idor_and_path_traversal_guard(test_env):
    client = test_env["client"]
    admin_tok = login_token(client, "admin", "Admin@123")
    d1_tok = login_token(client, "driver01", "Driver@123")
    d2_tok = login_token(client, "driver02", "Driver@123")

    # Edge uploads an alert with snapshot for vehicle 1 (default driver = driver01)
    ingest = client.post(
        "/api/v1/internal/alerts",
        headers={"X-Device-Key": test_env["device_key"], "X-Device-Code": "CAM-01"},
        data={"event_id": "evt-idor-001", "alert_type": "DROWSY", "severity": "CRITICAL"},
        files={"snapshot": ("snap.jpg", MINIMAL_JPEG, "image/jpeg")},
    )
    assert ingest.status_code == 201
    snap_name = ingest.json()["alert"]["snapshot_path"]
    assert snap_name

    # Admin & owning driver01 can view snapshot (200)
    assert client.get(f"/api/v1/snapshots/{snap_name}", headers={"Authorization": f"Bearer {admin_tok}"}).status_code == 200
    assert client.get(f"/api/v1/snapshots/{snap_name}", headers={"Authorization": f"Bearer {d1_tok}"}).status_code == 200

    # Other driver (driver02) is blocked with 403 Forbidden (Anti-IDOR)
    assert client.get(f"/api/v1/snapshots/{snap_name}", headers={"Authorization": f"Bearer {d2_tok}"}).status_code == 403

    # Path traversal attempt is rejected with 400
    assert client.get("/api/v1/snapshots/..secret.jpg", headers={"Authorization": f"Bearer {admin_tok}"}).status_code == 400
