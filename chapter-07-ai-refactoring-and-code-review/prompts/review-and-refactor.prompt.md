# P7.1 & P7.2 — AI Code Review & Refactoring cho SleepAlert (Clean Modular Monolith)

## Phạm vi Rà soát
Đọc toàn bộ `backend/app/`, `edge_core/` và `frontend/src/` đối chiếu với `docs/architecture/SECURITY_DESIGN.md` và `docs/requirements/PRD.md`.

## Checklist Bắt buộc
1. **Bảo mật:** Kiểm tra JWT fail-closed, `JWT_SECRET_KEY` production guard, chống brute-force `/auth/login`, chống IDOR ở `/snapshots/{filename}` và `/me`, kiểm tra dung lượng (5 MB) & magic bytes JPEG/PNG khi upload snapshot.
2. **Đồng thời & Độ tin cậy:** Kiểm tra thread-safety của `SSEManager.publish_sync()` khi gọi từ sync worker threadpool; kiểm tra chế độ `WAL` của SQLite Offline Outbox; kiểm tra khởi tạo `pyttsx3` trong worker thread trên Windows.
3. **Hiệu năng & Chất lượng mã:** Phát hiện truy vấn SQL N+1 (`joinedload` cho Alerts, Devices, Incidents), bảng schema chưa có endpoint (`driving_sessions`), và tái cấu trúc component/hook dùng chung trên React (`DataTable`, `Modal`, `StatusBadge`, `useResource`).

## Định dạng Đầu ra
Với mỗi phát hiện (`CR-01` → `CR-N`), ghi rõ: mức độ (`High/Medium/Low`), đường dẫn file/dòng, tác động thực tế, phương án sửa tối thiểu không phá vỡ API đang chạy, và cách kiểm chứng hồi quy.
