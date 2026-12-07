# QUY TRÌNH LÀM VIỆC & GIT WORKFLOW

## 1. Chiến lược nhánh Git (Git Branching)
- `main`: Nhánh ổn định, chỉ chứa các phiên bản đã kiểm thử đạt chuẩn (release theo mốc Phase). **Cấm commit trực tiếp vào `main`.**
- `develop`: Nhánh tích hợp chung của 2 thành viên.
- `feature/<ma-chuc-nang>-<mo-ta>`: Nhánh phát triển từng tính năng (ví dụ: `feature/mvp07-jwt-auth`, `feature/mvp08-qr-cccd`).
- `fix/<mo-ta-loi>`: Nhánh sửa lỗi.
- `docs/<phase-x>`: Nhánh cập nhật tài liệu từng Phase.

## 2. Quy ước Commit Message (Conventional Commits)
- `feat(scope): ...` — thêm tính năng mới
- `fix(scope): ...` — sửa lỗi
- `docs(scope): ...` — cập nhật tài liệu / minh chứng AI
- `test(scope): ...` — bổ sung hoặc cập nhật kiểm thử
- `refactor(scope): ...` — tái cấu trúc mã nguồn

## 3. Quy trình Pull Request & Review
1. Mỗi thành viên chỉ làm việc trên nhánh riêng của mình và không sửa chung file nếu chưa trao đổi trước.
2. Trước khi tạo PR vào `develop`: chạy toàn bộ test liên quan và kiểm tra không lộ `.env` / secret.
3. Thành viên còn lại review PR, xác nhận đúng nghiệp vụ và đạt tiêu chuẩn code trước khi merge.
4. Khi hoàn thành 1 Phase và vượt qua Gate kiểm duyệt: merge `develop` → `main` và cập nhật `docs/PROJECT_STATUS.md`.
