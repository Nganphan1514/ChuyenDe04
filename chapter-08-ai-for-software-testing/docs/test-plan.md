> [!NOTE]
> **Tài liệu lưu trữ giai đoạn Baseline (Prototype cũ).** Phiên bản chính thức cho hệ thống `v1.0.0` xem tại [docs/testing/TEST_PLAN.md](../../docs/testing/TEST_PLAN.md) và [docs/testing/TEST_REPORT.md](../../docs/testing/TEST_REPORT.md).

# Ma trận kiểm thử SleepAlert

| Ca kiểm thử | Đầu vào và kết quả mong đợi | Kết quả tại lần cập nhật này |
|---|---|---|
| UT-01 · EAR | 6 điểm tổng hợp cho EAR 0.5. Thiếu điểm báo lỗi. Chiều rộng bằng 0 trả 0. | Đạt cả 3 test. |
| UT-02 · MAR | 4 điểm tổng hợp cho MAR 0.5. Thiếu điểm báo lỗi. Chiều rộng bằng 0 trả 0. | Đạt cả 3 test. |
| UT-03 · PERCLOS | 300 mẫu với 0, 45, 75 hoặc 300 lần nhắm mắt cho tỷ lệ 0, 0.15, 0.25 hoặc 1. Chuỗi rỗng trả 0. | Đạt cả 2 test. |
| IT-01 · Health | GET `/health` trả HTTP 200 và trạng thái `healthy`. | Chờ chạy với FastAPI. |
| IT-02 · Ghi và đọc | POST cảnh báo hợp lệ trả HTTP 201 và một ID. GET trả lại dữ liệu đã gửi. | Chờ chạy với FastAPI. |
| IT-03 · Dữ liệu thiếu | Bỏ `vehicle_id` thì POST trả HTTP 422 và store vẫn rỗng. | Chờ chạy với FastAPI. |
| IT-04 · Giới hạn danh sách | Thêm 3 sự kiện, GET với `limit=2` trả hai sự kiện thêm sau. Giá trị 0 và -1 trả HTTP 422. | Chờ chạy với FastAPI. |
| ST-01 · Luồng qua HTTP | Script tính EAR và PERCLOS từ dữ liệu mô phỏng, gửi một sự kiện, rồi đọc lại và so sánh payload. | Đã kiểm tra nhánh đọc lại thành công và nhánh thiếu sự kiện với phản hồi HTTP giả lập. Chờ chạy với backend thật. |

8 bài kiểm thử hàm đã chạy với Python 3.12. Lần cài thư viện HTTP tại môi trường làm việc gặp lỗi phân giải `pypi.org`. Các bước cài và chạy lại nằm trong [hướng dẫn bàn giao](../../chapter-09-ai-documentation-and-communication/docs/handoff.md).

Các mốc 0.15 và 0.25 trong UT-03 kiểm chứng phép tính trên dữ liệu tổng hợp. Phân loại FR-04/FR-05, thời gian nhắm mắt, hiệu chuẩn, camera và luồng ngoại tuyến cần ca riêng sau khi có triển khai tương ứng. Kịch bản ST-01 gán loại sự kiện để kiểm tra luồng dữ liệu.
