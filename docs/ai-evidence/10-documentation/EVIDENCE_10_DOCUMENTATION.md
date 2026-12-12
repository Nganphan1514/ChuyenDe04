# MINH CHỨNG AI — PHASE 9: TECHNICAL DOCUMENTATION, DEPLOYMENT & DEMO (CLO2, CLO3 & CLO4)

> **Giai đoạn:** Phase 9 – Technical Documentation, Deployment & Final Defense Handoff (`P9.1`, `P9.2`)  
> **Mã minh chứng:** `AI-EV-10`  
> **Thành viên thực hiện:** Võ Xuân Ngọc (`23IT180` – `MEMBER_02`) & Phan Thị Thanh Ngân (`23IT179` – `MEMBER_01`)

---

## 1. Prompt V1 (Soạn Tài liệu Bàn giao, Triển khai & Kịch bản Bảo vệ)
> Xem [document-handoff.prompt.md](../../../chapter-09-ai-documentation-and-communication/prompts/document-handoff.prompt.md) — "Đối chiếu trực tiếp source code hiện hành để soạn hướng dẫn cài đặt, hướng dẫn sử dụng 2 vai trò, hướng dẫn Docker, Báo cáo Cuối kỳ chuẩn CS2028, kịch bản Demo 7 phút và bộ câu hỏi phản biện."

## 2. Đầu ra AI V1 & Hiệu chỉnh của Nhóm (Human-in-the-loop)

| Phát hiện khi rà soát bản nháp AI | Điều chỉnh thực tế của nhóm |
| :--- | :--- |
| Bản nháp `FINAL_REPORT.md` ban đầu chỉ dài 45 dòng, thiếu tên sinh viên thật & MSSV, thiếu sơ đồ kiến trúc và số liệu định lượng AI. | Viết lại hoàn chỉnh 7 chương chuẩn đại học, điền tên thật + MSSV (`Phan Thị Thanh Ngân – 23IT179`, `Võ Xuân Ngọc – 23IT180`), nhúng sơ đồ Mermaid và kết quả `AI_EVALUATION.md`. |
| `README.md` mục Quickstart bỏ sót hướng dẫn chạy Frontend; `docker-compose.yml` chỉ có `db`. | Bổ sung đầy đủ lệnh chạy Frontend, tạo `backend/Dockerfile`, `frontend/Dockerfile` (Nginx tắt buffering SSE), `docker-compose.yml` full-stack và 3 file `.bat` chạy nhanh Windows. |
| `PROJECT_STATUS.md`, `PROGRESS_TRACKING.md` và prompts Chương 7–9 còn sót thông tin cũ (`Phase 1`, `backend/app.py`, `Code`). | Cập nhật đồng bộ toàn bộ lên trạng thái `v1.0.0 Ready for Defense` và gắn banner lưu trữ lịch sử cho tài liệu cũ ở `docs/01-overview/`, `docs/02-architecture/`. |
| Script `demo_alert_flow.py` cũ gọi sai endpoint prototype không có xác thực. | Chuyển sang `POST /api/v1/internal/alerts` kèm `X-Device-Code` / `X-Device-Key` và xác minh idempotency `201 → 200`. |

## 3. Prompt V2 (Cải tiến & Đối chiếu Rubric CS2028)
> "Đối chiếu 100% hồ sơ tài liệu với Rubric Mục 10 của đề cương CS2028 (`CLO2 30%`, `CLO3 35%`, `CLO4 35%`), bảo đảm mọi số liệu báo cáo đều có lệnh tái hiện thực tế và công bố trung thực giới hạn phần cứng."

## 4. Kết quả Đầu ra Bàn giao
- [FINAL_REPORT.md](../../report/FINAL_REPORT.md) · [DEMO_SCRIPT.md](../../report/DEMO_SCRIPT.md) · [DEFENSE_QA.md](../../report/DEFENSE_QA.md)
- [INSTALLATION_GUIDE.md](../../guides/INSTALLATION_GUIDE.md) · [DEVELOPER_GUIDE.md](../../guides/DEVELOPER_GUIDE.md) · [USER_GUIDE.md](../../guides/USER_GUIDE.md)
- [DEPLOYMENT_GUIDE.md](../../deployment/DEPLOYMENT_GUIDE.md) · [KNOWN_ISSUES.md](../../deployment/KNOWN_ISSUES.md)

## 5. Bài học về Giới hạn của AI
AI có thể soạn tài liệu trôi chảy nhưng dễ để sót **sự lệch pha giữa tài liệu cũ và code mới** (stale docs/prompts); việc đối chiếu từng lệnh, từng đường dẫn và từng số liệu thực nghiệm trước khi gắn tag `v1.0.0` là bắt buộc để đảm bảo tính trung thực học thuật.
