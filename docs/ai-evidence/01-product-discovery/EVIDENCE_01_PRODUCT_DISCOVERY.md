# MINH CHỨNG AI — PHASE 1: PRODUCT DISCOVERY (CLO2 & CLO3)

> **Giai đoạn:** Phase 1 – Product Discovery  
> **Mã minh chứng:** `AI-EV-01`  
> **Thành viên thực hiện:** `MEMBER_01` & `MEMBER_02`

---

## 1. Vấn đề cần giải quyết
Chuyển đổi từ dự án cũ `DACN1` (đã phình to thành 29 bảng, 6 vai trò RBAC, Mobile Expo, Face 128D, Khiếu nại, Checklist) sang một phạm vi **MVP tinh gọn, đúng trọng tâm an toàn giao thông và khả thi cho nhóm 2 sinh viên** trong học phần Chuyên đề 4.

## 2. Prompt ban đầu (Giai đoạn khảo sát & đề xuất)
> "Phân tích dự án cũ `D:\PROJECT\DACN1` và tài liệu hiện có tại `ChuyenDe04`, đề xuất phạm vi sản phẩm MVP cho phiên bản tái xây dựng từ đầu theo đúng nguyên tắc không overengineering cho nhóm 2 sinh viên."

## 3. Kết quả AI tạo ra (Vòng 1)
AI đã lập bảng kiểm toán `OLD_PROJECT_AUDIT.md`, phát hiện các vấn đề kiến trúc (Edge kết nối trực tiếp DB, `mysql_service.py` 2.566 dòng, lỗi fail-open ở `auth_guard.py`, 29 bảng quá cồng kềnh) và phân loại danh sách chức năng thành `KEEP / IMPROVE / REMOVE / ADD / UNKNOWN`.

## 4. Nhận xét & Phản biện của thành viên (Human-in-the-loop — CLO3)
- **Điểm AI làm tốt:** Chỉ ra đúng lỗ hổng kiến trúc Edge ↔ DB, lỗi bảo mật fail-open và không tự ý quyết định các tính năng mở rộng mà liệt kê vào mục `UNKNOWN` để nhóm tự chọn.
- **Điểm cần điều chỉnh theo thực tế nhóm:**
  - Nhóm muốn **giữ lại tính năng Quét QR CCCD tạo tài khoản tài xế** (AI ban đầu chỉ đặt ở nhóm `UNKNOWN`) vì đây là tính năng rất trực quan khi demo quản trị.
  - Nhóm quyết định **bỏ Face 128D**, **bỏ Mobile App riêng** (dùng Web Responsive), **bỏ SVM** (dùng Rule-based đa chỉ số), và **rút gọn còn 2 vai trò (`ADMIN`, `DRIVER`)** để tập trung tuyệt đối vào chất lượng kiến trúc, kiểm thử và demo.

## 5. Prompt đã cải tiến / Xác nhận phạm vi (Vòng 2)
Nhóm cung cấp 5 quyết định phạm vi rõ ràng (A1–A5) tại Gate Phase 0 để khóa biên giới MVP và yêu cầu xây dựng tài liệu `docs/analysis/PRODUCT_DISCOVERY.md` bám sát 10 hạng mục bắt buộc.

## 6. Kết quả sau cải tiến
Tài liệu [PRODUCT_DISCOVERY.md](../../analysis/PRODUCT_DISCOVERY.md) đã phản ánh chính xác:
- 2 Personas rõ ràng (`DRIVER`, `ADMIN`).
- 14 hạng mục In-Scope MVP (`MVP-01` đến `MVP-14`) bám sát giá trị cốt lõi.
- 6 hạng mục Out-of-Scope minh bạch để ngăn scope creep.
- Bảng phân tích rủi ro kèm biện pháp xử lý thực tế (kể cả rủi ro HTTPS camera khi quét QR CCCD).

## 7. Kết luận & Xác nhận thành viên
- [x] `MEMBER_01` (Phan Thị Thanh Ngân – `23IT179`) đã rà soát tính khả thi kỹ thuật (Edge + Backend + QR CCCD) và đồng bộ 100% với `chapter-01-ai-in-software-engineering/docs/project-brief.md` (07/12/2026).
- [x] `MEMBER_02` (Võ Xuân Ngọc – `23IT180`) đã rà soát nhu cầu người dùng & tính khả thi giao diện Web Responsive (Desktop 1440px / Mobile 375px).
