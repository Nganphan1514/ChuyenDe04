> [!NOTE]
> **Tài liệu lưu trữ giai đoạn Baseline (Prototype cũ).** Phiên bản chính thức cho hệ thống `v1.0.0` xem tại [docs/quality/CODE_REVIEW.md](../../docs/quality/CODE_REVIEW.md) và [docs/quality/REFACTORING_LOG.md](../../docs/quality/REFACTORING_LOG.md).

# Biên bản review mã SleepAlert

Đối chiếu API và mô-đun đo chỉ số với commit `e2b8357` và [đặc tả Chương 3](../../chapter-03-ai-for-requirements-product-analysis/docs/feature-specification.md).

| Phát hiện | Bằng chứng và tác động | Xử lý |
|---|---|---|
| Truy vấn với giới hạn không hợp lệ | Trước khi sửa, `events_db[-limit:]` với `limit=0` thành `events_db[0:]`, nên trả toàn bộ danh sách. Với `limit=-1`, phép cắt bắt đầu từ phần tử thứ hai. | Khai báo `limit >= 1` bằng FastAPI Query. Tích hợp kỳ vọng HTTP 422 cho hai giá trị này. |
| Route kiêm nhiệm quản lý nơi lưu | Route POST trực tiếp ghi vào danh sách toàn cục và sinh ID từ số phần tử. Route GET trực tiếp cắt danh sách. | Đưa hai thao tác vào `InMemoryAlertStore`. Test có thể đặt một store riêng cho từng ca. ID, mã phản hồi và thứ tự của các bản ghi hợp lệ giữ theo hành vi trước khi sửa. |
| Tính PERCLOS và điều kiện cảnh báo nằm ở hai mức khác nhau | `calculate_perclos()` nhận chuỗi boolean và trả tỷ lệ. Nó không quản lý cửa sổ trượt, hiệu chuẩn hoặc phân loại mức cảnh báo. | Kiểm thử hàm tính bằng đầu vào xác định. Kiểm thử luật cảnh báo sẽ bổ sung sau khi luồng Chương 6 có mặt. |
| Cảnh báo chưa được lưu bền | Store hiện nằm trong tiến trình backend. Khởi động lại sẽ mất sự kiện đã gửi trong phiên trước. | Ghi giới hạn trong tài liệu chạy demo. Thiết kế lưu bền và đồng bộ ngoại tuyến thuộc phạm vi tích hợp riêng. |

## Quyết định sau khi rà soát với AI

Nhận đề xuất tách lớp lưu vì có thể kiểm chứng bằng cùng hợp đồng API. Chọn giữ bộ nhớ trong bản demo hiện tại để giới hạn thay đổi. Tách việc chặn `limit` không hợp lệ thành một hành vi có test riêng. [Prompt dùng để tái hiện phiên review](../prompts/review-and-refactor.prompt.md).

Review PR tích hợp Chương 6 đang chờ thay đổi của Member 1. Xem [ma trận kiểm thử](../../chapter-08-ai-for-software-testing/docs/test-plan.md) để biết ca nào đã được chạy.
