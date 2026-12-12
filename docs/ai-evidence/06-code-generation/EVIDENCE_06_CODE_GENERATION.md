# MINH CHỨNG AI — PHASE 6: CODE GENERATION (CLO2 & CLO3)

> **Giai đoạn:** Phase 6 – AI-Assisted Implementation (Backend FastAPI + Edge Vision Core + React Frontend)  
> **Mã minh chứng:** `AI-EV-06`  
> **Thành viên thực hiện:** Phan Thị Thanh Ngân (`23IT179` – `MEMBER_01`) & Võ Xuân Ngọc (`23IT180` – `MEMBER_02`)

---

## 1. Prompt V1 (Sinh Mã nguồn Theo Hợp đồng Kiến trúc)
> Xem đầy đủ tại [implement-system.prompt.md](../../../chapter-06-ai-for-coding/prompts/implement-system.prompt.md) — Yêu cầu sinh mã nguồn sạch theo Clean Modular Monolith cho 3 phân hệ: Backend FastAPI (`backend/app/`), Edge Vision Core (`edge_core/`), và Web Responsive React/Tailwind (`frontend/src/`).

## 2. Đầu ra AI V1 & Kiểm soát Chỉnh sửa của Nhóm (Human-in-the-loop)
1. **Phát hiện xung đột gói Python (`backend/app.py` vs `backend/app/`):** Repo gốc còn file prototype `backend/app.py` chứa `allow_origins=["*"]`. Nhóm chủ động xóa bỏ file cũ và chuẩn hóa entrypoint tại `backend/app/main.py`.
2. **Khắc phục lỗi `.gitignore` chặn `docker-compose.yml` và `.github/workflows/ci.yml`:** Dòng `*.yml` ban đầu vô tình ẩn cả file Docker Compose lẫn GitHub Actions CI; nhóm đã bổ sung ngoại lệ `!docker-compose.yml` và `!.github/workflows/*.yml`.
3. **Thiết kế Unit Test độc lập cho Edge AI:** Nhóm yêu cầu thêm tham số `now: Optional[float]` vào `DrowsinessAnalyzer.update()` và `EyeCalibration.update()` để test chính xác các ngưỡng `1.5s`, `2.0s`, `3.0s` tức thì không cần `time.sleep`, đồng thời lazy-import `mediapipe`.
4. **Cơ chế Anti-IDOR, Snapshot Guard & Chống Brute-Force:** Kiểm tra tên file bằng regex `^[A-Za-z0-9_.-]+$`, kiểm tra `resolve()` nằm trong `storage_root`, kiểm tra sở hữu `AlertEvent.driver_id == current_driver.id`, thêm `LoginRateLimiter` (`429`) và `POST /auth/change-password`.
5. **Bổ sung đầy đủ UI quản trị thực tế:** Ngoài 7 trang Admin ban đầu và 5 trang Driver mobile-first, nhóm bổ sung Modal Đăng ký Camera (hiển thị `device_key` 1 lần + Copy), trang Lịch sử Thông báo (`NotificationsPage.jsx`), và form Đổi mật khẩu trên `DriverProfilePage.jsx` tự cập nhật session token mới.

## 3. Prompt V2 (Cải tiến Mã nguồn)
> "Áp dụng đầy đủ các ràng buộc kiểm soát trên: giữ `edge_core/main.py` gọn nhẹ (< 220 dòng), tách `api.js` xử lý refresh JWT đồng thời trên `401` (chia sẻ 1 `pendingRefresh` tránh race condition), sửa `SSEManager.publish_sync()` an toàn đa luồng khi gọi từ sync FastAPI route, không dùng dữ liệu mock trong tầng nghiệp vụ."

### Trích đoạn Đối chiếu Thực tế: Before (AI V1) vs After (Human-in-the-loop V2)

**1. Sửa lỗi Race-Condition Event Loop trong `backend/app/services/sse_manager.py` (commit `cda5afc`):**
```diff
-    def publish_sync(self, event_name: str, data: Dict[str, Any]) -> None:
-        payload = f"event: {event_name}\ndata: {json.dumps(data, default=str)}\n\n"
-        for queue in list(self._subscribers):
-            try:
-                queue.put_nowait(payload)
-            except asyncio.QueueFull:
-                dead.append(queue)
+    def publish_sync(self, event_name: str, data: Dict[str, Any]) -> None:
+        """Broadcast an event safely from sync worker threads or async handlers."""
+        payload = f"event: {event_name}\ndata: {json.dumps(data, default=str)}\n\n"
+        for queue, loop in list(self._subscribers.items()):
+            if loop is not None and not loop.is_closed():
+                if running_loop is loop:
+                    self._enqueue_nowait(queue, payload)
+                else:
+                    loop.call_soon_threadsafe(self._enqueue_nowait, queue, payload)
```
*Lý do sửa:* FastAPI chạy các sync route (`PATCH /alerts/{id}/status`) trên AnyIO worker threadpool; gọi trực tiếp `asyncio.Queue.put_nowait()` từ thread khác không đánh thức event loop của Uvicorn. Lưu kèm `asyncio.AbstractEventLoop` lúc `subscribe()` và đẩy qua `loop.call_soon_threadsafe(...)` giải quyết triệt để lỗi treo thông báo SSE.

## 4. Kết quả Xác minh Thực tế
- Toàn bộ 18+ module Python vượt qua `python -m py_compile` 0 lỗi; `frontend` build sạch 1.687 modules bằng Vite (`npm run build`).
- Các commit triển khai chính: Backend (`63ad9f6`, `70343e7`, `a73e90f`, `5ab811b`, `13776a5`), Edge (`6dc7523`, `b18ec93`, `e5fb8a1`), Frontend (`d0e84e2`, `b068e09`, `49fc222`, `c29f143`, `dd26fd4`, `bf9e927`), và bản hoàn thiện `v1.0.0` (`cda5afc`).

## 5. Bài học về Giới hạn của AI
AI sinh code từng file rất tốt nhưng dễ bỏ sót **tương tác giữa các file cấu hình** (`.gitignore`, xung đột module cũ/mới) và **khả năng test định lượng** (`time.monotonic()` khó test nếu không inject `now`); lập trình viên phải đóng vai trò kiến trúc sư kiểm soát từng ranh giới module.
