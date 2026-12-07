# P7.1 — Review và refactor API cảnh báo

Đọc `backend/app.py`, `edge_core/detection/metrics.py` và đặc tả Chương 3. Với mỗi phát hiện, ghi vị trí, đầu vào tái hiện, tác động, mức ưu tiên và một cách kiểm chứng. Phân biệt lỗi có thể tái hiện với phần chức năng đang ở mức thiết kế.

Đề xuất thay đổi nhỏ để route gọi một lớp lưu sự kiện. Giữ cấu trúc phản hồi, ID theo thứ tự thêm và kết quả của giới hạn dương. Phân tích riêng hành vi của `limit=0` và `limit=-1`, sau đó đề xuất một test hồi quy.
