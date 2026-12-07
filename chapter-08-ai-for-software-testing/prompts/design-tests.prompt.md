# P8.1 — Thiết kế test cho SleepAlert

Dựa vào `edge_core/detection/metrics.py`, `backend/app.py` và đặc tả Chương 3, tạo dữ liệu tổng hợp với giá trị EAR và MAR tính tay được. Kiểm tra đầu vào thiếu điểm, mẫu số bằng 0 và các tỷ lệ PERCLOS 0, 0.15, 0.25, 1.

Kiểm tra POST hợp lệ rồi GET cùng sự kiện, thiếu trường bắt buộc, giới hạn danh sách và HTTP 422 với giới hạn không dương. Mỗi ca HTTP dùng dữ liệu lưu riêng. Thêm kịch bản gửi số đo mô phỏng tới backend đang chạy và kiểm tra dữ liệu trả về. Ghi điều kiện chạy và phân biệt kết quả thực tế với ca đang chờ thực thi.
