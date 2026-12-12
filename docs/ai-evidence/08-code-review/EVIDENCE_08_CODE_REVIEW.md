# MINH CHỨNG AI — PHASE 7: CODE REVIEW & REFACTORING (CLO2 & CLO3)

> **Giai đoạn:** Phase 7 – Refactoring & AI Code Review (`P7.1`, `P7.2`)  
> **Mã minh chứng:** `AI-EV-08`  
> **Thành viên thực hiện:** Phan Thị Thanh Ngân (`23IT179`) & Võ Xuân Ngọc (`23IT180`)

---

## 1. Prompt V1 (Rà soát Mã nguồn — `P7.1`)
> "Rà soát toàn bộ `backend/app/` và `edge_core/` theo checklist bảo mật (JWT, IDOR, upload, path traversal), hiệu năng DB (SQL N+1), độ tin cậy offline (SQLite crash-safety) và ưu tiên cảnh báo khẩn cấp. Báo cáo rõ file/dòng và mức độ nghiêm trọng."

## 2. Kết quả AI & Phản biện Kỹ thuật của Nhóm (Human-in-the-loop)
- **7 phát hiện đợt 1 (`CR-01` → `CR-07`) được nhóm xác nhận & sửa trong `506732f`:**
  1. `CR-01` (High): Upload snapshot không giới hạn dung lượng & định dạng → thêm giới hạn 5 MB + kiểm tra magic bytes JPEG/PNG (`backend/app/api/v1/alerts.py`).
  2. `CR-02` (High): SQL N+1 ở `list_alerts` & `list_devices` → bổ sung `joinedload` (`backend/app/services/alert_service.py`).
  3. `CR-03` (High): Thiếu kiểm tra `JWT_SECRET_KEY` mặc định khi chạy production → thêm `validate_production_secrets()` fail-fast (`backend/app/core/config.py`).
  4. `CR-04..CR-07` (Medium/Low): Bật SQLite WAL mode, chuẩn hóa UTC, ưu tiên còi khẩn cấp trong queue, xóa import thừa.
- **4 phát hiện bổ sung đợt 2 (Rà soát trước bảo vệ — `feat/v1-defense-ready`):**
  1. `list_incidents_for_user` vẫn còn N+1 → bổ sung `joinedload(Incident.driver).joinedload(Driver.user), joinedload(Incident.vehicle)`.
  2. `/api/v1/auth/login` chưa có chống brute-force → bổ sung `LoginRateLimiter` (`HTTP 429` sau 10 lần sai/60s).
  3. Bảng `driving_sessions` có trong schema nhưng chưa có router → bổ sung `backend/app/api/v1/sessions.py` (`POST /sessions/start`, `PATCH /sessions/{id}/end`, `GET /sessions`).
  4. React Frontend trùng lặp bảng/modal/badge giữa các trang Admin → tách thành shared components (`DataTable`, `Modal`, `StatusBadge`, `useResource` — commit `0211302`).

## 3. Prompt V2 (Cải tiến)
Yêu cầu AI chỉ tái cấu trúc có mục tiêu theo từng mã `CR`, giữ nguyên hợp đồng API đang chạy và viết kèm unit/integration test hồi quy cho từng lỗi đã sửa.

### Trích đoạn Đối chiếu Thực tế: Before (AI V1) vs After (Human-in-the-loop V2)

**1. `CR-01` — Chặn Upload quá cỡ & giả mạo định dạng trong `backend/app/api/v1/alerts.py` (commit `506732f`):**
```diff
+MAX_SNAPSHOT_BYTES = 5 * 1024 * 1024  # 5 MB
+
+def _validate_snapshot_bytes(data: bytes) -> None:
+    if len(data) > MAX_SNAPSHOT_BYTES:
+        raise HTTPException(status_code=413, detail="Snapshot exceeds 5 MB limit")
+    is_jpeg = data.startswith(b"\xff\xd8\xff")
+    is_png = data.startswith(b"\x89PNG\r\n\x1a\n")
+    if not (is_jpeg or is_png):
+        raise HTTPException(status_code=400, detail="Snapshot must be a valid JPEG or PNG image")
...
     snapshot_bytes = await snapshot.read() if snapshot is not None else None
+    if snapshot_bytes:
+        _validate_snapshot_bytes(snapshot_bytes)
```

**2. `CR-08` — Loại bỏ truyền JWT qua URL Query String trên SSE trong `frontend/src/hooks/useAlertStream.js` & `backend/app/api/v1/alerts.py` (commit `50d01c9`):**
```diff
-    const url = `${API_BASE}/events/stream?token=${encodeURIComponent(accessToken)}`;
-    const eventSource = new EventSource(url);
+    const response = await fetch(`${API_BASE}/events/stream`, {
+      method: "GET",
+      headers: {
+        Authorization: `Bearer ${accessToken}`,
+        Accept: "text/event-stream",
+      },
+      cache: "no-store",
+      signal: activeController.signal,
+    });
```
```diff
 @router.get("/events/stream")
 async def stream_alert_events(
-    current_user: User = Depends(get_current_user_or_query_token),
+    _: User = Depends(require_role("ADMIN")),
 ):
```
*Lý do sửa:* Tránh lộ JWT Access Token trong access log của Nginx/Uvicorn, proxy log và lịch sử trình duyệt; đồng thời xóa bỏ hoàn toàn `get_current_user_or_query_token` khỏi `backend/app/api/deps.py` và bổ sung test hồi quy xác nhận `?token=<jwt>` trả về `HTTP 401`.

## 4. Kết quả Xác minh
- Xem chi tiết tại [CODE_REVIEW.md](../../quality/CODE_REVIEW.md) và [REFACTORING_LOG.md](../../quality/REFACTORING_LOG.md).
- Toàn bộ unit test Edge (22/22) và benchmark Edge CV (7/7 kịch bản) đều PASS sau refactor.
