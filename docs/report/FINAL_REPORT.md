# Báo cáo cuối kỳ · SleepAlert

**Môn học** · Chuyên đề 4 — Phát triển sản phẩm phần mềm với AI

**Mốc QA** · 12/12/2026, bản tích hợp dựa trên `main` tại `c2c5d98`

**Hồ sơ** · [Hướng dẫn sử dụng](../guides/USER_GUIDE.md) · [Báo cáo kiểm thử](../testing/TEST_REPORT.md) · [Kịch bản demo](DEMO_SCRIPT.md) · [Câu hỏi bảo vệ](DEFENSE_QA.md)

## 1. Bài toán và phạm vi

SleepAlert hỗ trợ phát hiện dấu hiệu buồn ngủ, mất tập trung và mệt mỏi cho đội xe. Hệ thống đưa ra cảnh báo ngay tại thiết bị, lưu sự kiện khi kết nối gián đoạn và giúp người quản lý theo dõi, xử lý cảnh báo. Tài xế được xem lịch, nhận thông báo và báo sự cố qua web trên điện thoại. Yêu cầu MVP và mức ưu tiên nằm trong [PRD](../requirements/PRD.md).

## 2. Giải pháp và luồng dữ liệu

- **Edge Python** nhận khung hình từ camera. MediaPipe Face Mesh cung cấp landmark để OpenCV và các hàm Edge tính EAR, MAR, PERCLOS, Pitch/Yaw và độ sáng. Sau khi hiệu chuẩn mắt, bộ luật theo thời gian phân loại trạng thái. Worker âm thanh và worker đồng bộ chạy tách khỏi vòng đọc camera.
- **Backend FastAPI** nhận heartbeat và các cảnh báo từ thiết bị qua REST. Edge xác thực bằng khóa thiết bị; Web xác thực JWT và dùng vai trò Admin/Driver. Backend kiểm tra quyền truy cập theo bản ghi, quản lý vòng đời cảnh báo, lưu dữ liệu và phát sự kiện SSE. PostgreSQL là cơ sở dữ liệu triển khai. Đợt QA này sử dụng SQLite tạm.
- **Frontend React, Vite và Tailwind** cung cấp dashboard trực tiếp và các trang quản lý tài xế, xe, lịch, thiết bị và sự cố. Tài xế có cổng riêng, tối ưu cho chiều rộng điện thoại.
- **Khi mất kết nối**, Edge dùng SQLite Outbox để giữ sự kiện PENDING. Sau khi gửi thành công, bản ghi chuyển SENT. Cùng `event_id` trả về bản ghi đã có. Nếu thử quá giới hạn, sự kiện chuyển DEAD_LETTER để kiểm tra.

Tham chiếu [kiến trúc](../architecture/ARCHITECTURE_OVERVIEW.md) và [đặc tả tính năng](../requirements/FEATURE_SPECIFICATION.md).

## 3. Đối chiếu chuẩn đầu ra

| Chuẩn | Tỷ trọng | Minh chứng và kết quả |
| --- | --- | --- |
| CLO2 | 30% | Dùng AI hỗ trợ khám phá sản phẩm, phân rã 14 MVP, dựng yêu cầu và soạn thiết kế. Nhóm đối chiếu đề xuất với hiện trạng và thu hẹp phạm vi theo PRD. [Khám phá](../ai-evidence/01-product-discovery/EVIDENCE_01_PRODUCT_DISCOVERY.md) · [Yêu cầu](../ai-evidence/02-requirement-analysis/EVIDENCE_02_REQUIREMENTS.md) · [Kiến trúc](../ai-evidence/04-architecture/EVIDENCE_04_ARCHITECTURE.md) |
| CLO3 | 35% | Dùng AI hỗ trợ triển khai, phản biện code và xem lại luồng API/UI. Đối chiếu đề xuất với source, chỉnh theo kết quả build và kiểm thử. [Code generation](../ai-evidence/06-code-generation/EVIDENCE_06_CODE_GENERATION.md) · [Code review](../ai-evidence/08-code-review/EVIDENCE_08_CODE_REVIEW.md) · [QA](../ai-evidence/09-testing/EVIDENCE_09_TESTING.md) |
| CLO4 | 35% | Trình bày sản phẩm bằng tài liệu hướng dẫn, kết quả thực nghiệm, demo và câu hỏi bảo vệ. Công bố rõ phần chạy trên dữ liệu tổng hợp và phần còn cần phần cứng. [Hướng dẫn người dùng](../guides/USER_GUIDE.md) · [Báo cáo QA](../testing/TEST_REPORT.md) · [Minh chứng tài liệu](../ai-evidence/10-documentation/EVIDENCE_10_DOCUMENTATION.md) |

## 4. Kết quả và giới hạn

Bản kiểm thử có **32/32 ca pytest qua** và build frontend thành công. QA đã xác nhận SSE thực trên localhost, nhận sự kiện có ảnh, gửi lại Outbox theo cùng ID, lọc phạm vi theo quyền và hai cổng ở **375 px / 1440 px**. Kết quả xác nhận các kịch bản được liệt kê trong báo cáo QA. Độ chính xác trên dữ liệu lái xe thực, âm thanh/camera thật và nhịp demo trên máy sạch cần xác minh riêng.

## 5. Đóng góp có thể đối chiếu

Tỷ trọng **70/30** phản ánh [phân công của nhóm](../team/TEAM_ASSIGNMENT.md). Các đầu ra và commit dưới đây dùng để đối chiếu phần thực hiện. Tỷ trọng không được suy ra từ số dòng hay số PR.

| Thành viên | Tỷ trọng | Đầu ra thực hiện và minh chứng |
| --- | --- | --- |
| Member 1 (Tech Lead) | 70% | Edge CV `6dc7523`, âm thanh và fail-safe `b18ec93`, Outbox `e5fb8a1`, Admin realtime `c29f143`, refactor backend/Edge `506732f`, unit/integration `e2eabee` / `8cc7711`, hướng dẫn kỹ thuật `7cbce9a`. |
| Member 2 (Frontend, UML, QA, Docs) | 30% | UML `82a9fee`, xác thực và cổng Tài xế `b068e09` / `49fc222`, QR tài xế và trang quản trị `dd26fd4` / `bf9e927`, refactor frontend `0211302` trên nhánh PR riêng, QA D6-01 và hồ sơ demo D6-04 trong PR Ngày 6. |

## 6. Bàn giao

Dùng [hướng dẫn cài đặt](../guides/INSTALLATION_GUIDE.md) để chuẩn bị máy demo và [hướng dẫn triển khai](../deployment/DEPLOYMENT_GUIDE.md) để cấu hình môi trường chạy. Việc duyệt kết quả máy sạch và phát hành phiên bản thuộc bước D6-05.
