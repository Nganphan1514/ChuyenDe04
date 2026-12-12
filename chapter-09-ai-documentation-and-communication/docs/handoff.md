# Hướng dẫn chạy và bàn giao SleepAlert

> Tài liệu lưu lại hợp đồng API của bản prototype. Kịch bản chạy với API hiện hành nằm ở [kịch bản demo Ngày 6](../../docs/report/DEMO_SCRIPT.md).

Hướng dẫn này chạy API FastAPI, test các hàm đo của Edge và gửi một cảnh báo mô phỏng qua HTTP. API lưu sự kiện trong bộ nhớ của tiến trình. Script dùng điểm mốc và lịch sử nhắm mắt tổng hợp. Camera, bộ phân loại trạng thái thực tế, còi trên thiết bị và đồng bộ ngoại tuyến nằm ngoài kịch bản này.

## Cài và chạy

Mở PowerShell tại thư mục `Code`, nơi có `backend/` và `requirements-test.txt`. Dùng Python 3.12 trở lên có pip.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-test.txt
.\.venv\Scripts\python.exe -m uvicorn backend.app:app --host 127.0.0.1 --port 8000
```

`requirements-test.txt` đủ cho API, kịch bản mô phỏng và kiểm thử hiện tại. Xem OpenAPI tại `http://127.0.0.1:8000/docs`. Giữ cửa sổ server mở và chạy các lệnh dưới đây ở cửa sổ thứ hai, cũng tại thư mục `Code`.

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m scripts.demo_alert_flow
```

Bộ test dùng ứng dụng ASGI trong tiến trình test và có thể chạy khi server đã tắt. Script demo cần server đang chạy. Khi thành công, script in mã `EVT-…` cùng thông báo đã xác minh cả POST và GET. Để chạy riêng các test tính chỉ số bằng thư viện chuẩn Python, dùng `python -m unittest discover -s tests -p test_metrics.py -v`.

Nếu cổng 8000 đang bận, chạy server với `--port 8001` và truyền `--base-url http://127.0.0.1:8001` cho script. Nếu pip báo lỗi phân giải PyPI, dùng môi trường đã cài đủ gói hoặc chạy bước cài từ mạng có thể truy cập PyPI.

## Hợp đồng API đang áp dụng

| Endpoint | Phản hồi |
|---|---|
| `GET /health` | HTTP 200 với `{"status":"healthy"}`. |
| `POST /api/v1/alerts` | HTTP 201 với `status`, `message` và `event_id`. Dữ liệu sai kiểu hoặc thiếu trường bắt buộc bị từ chối bằng HTTP 422. |
| `GET /api/v1/alerts?limit=50` | HTTP 200 với danh sách các sự kiện thêm gần nhất, theo thứ tự thêm trong nhóm kết quả. Giá trị mặc định là 50. `limit` nhỏ hơn 1 trả HTTP 422. |

Payload tối thiểu cho POST. Có thể thêm `driver_id`, `latitude`, `longitude` và `timestamp`. Backend tự gán thời điểm khi không gửi `timestamp`.

```json
{
  "vehicle_id": "DEMO-01",
  "event_type": "DROWSINESS_CRITICAL",
  "ear_value": 0.14,
  "perclos_value": 0.25,
  "pitch_angle": -24.5
}
```

## Phân công khi bàn giao

| Người | Phần trình bày |
|---|---|
| Member 1 | Kiến trúc, lý do chọn công nghệ và luồng Chương 6 sau khi tích hợp. |
| Member 2 | Lỗi giới hạn danh sách, thay đổi ở lớp lưu, test hồi quy, demo HTTP và giới hạn đã ghi nhận. |

Khi ghép Chương 6, hai thành viên đối chiếu hợp đồng POST/GET, bổ sung test theo các điều kiện cảnh báo đã triển khai và chạy lại demo theo đúng luồng của Member 1. [Biên bản review](../../chapter-07-ai-refactoring-and-code-review/docs/code-review.md) và [kết quả kiểm thử](../../chapter-08-ai-for-software-testing/docs/test-plan.md) ghi phần đã xác minh.
