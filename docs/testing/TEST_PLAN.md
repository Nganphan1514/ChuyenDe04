# Kế hoạch kiểm thử SleepAlert

**D6-01 · P8.1/P8.3 · Member 2**

Nguồn phạm vi: [PRD](../requirements/PRD.md), [Acceptance Criteria](../requirements/ACCEPTANCE_CRITERIA.md), [danh sách ca kiểm thử](TEST_CASES.md).

## Mục tiêu và môi trường

Kiểm tra 14 yêu cầu MVP theo ba lớp Edge, API và Web. Ưu tiên cảnh báo khi nhắm mắt kéo dài, đồng bộ lại sau mất kết nối, phân quyền hai vai trò, chống trùng ca và giao diện Tài xế ở 375 px.

- Chạy unit test Edge bằng dữ liệu tổng hợp. Kiểm tra thời điểm phát hiện, cửa sổ PERCLOS, thiếu sáng và cơ chế SQLite Outbox.
- Chạy FastAPI và SQLite tạm bằng dữ liệu seed. Dùng tài khoản demo, ảnh tổng hợp và chuỗi CCCD giả. Các ca xác thực bên dưới đối chiếu với bộ test hiện có của repo.
- Build React và chạy hai vai trò qua trình duyệt Chromium. Kiểm tra khung nhìn **375 px** cho Tài xế và **1440 px** cho Admin, điều hướng, nút chạm và cuộn.
- Dùng localhost và dữ liệu thử nghiệm. Với camera và âm thanh, chỉ chạy trên bàn hoặc trong xe đang đỗ an toàn. Ngắt kết nối tới backend của môi trường thử để quan sát Outbox trước và sau khi khôi phục.

## Thứ tự chạy

1. Chạy Edge unit test, baseline và kiểm thử integration.
2. Kiểm tra build, khởi động API thử nghiệm, seed hai vai trò và thiết bị.
3. Chạy luồng Admin (tài xế, QR, xe, lịch, cảnh báo, thiết bị, sự cố) và Tài xế (lịch, ảnh cảnh báo, thông báo, sự cố, hồ sơ).
4. Chạy kịch bản Edge trên phần cứng nếu có. Ghi thời gian, số sự kiện và điều kiện thử cho từng ca.

```powershell
python -m unittest discover -s tests/unit -v
python -m unittest discover -s tests -p test_metrics.py -v
python -m pytest -v
npm --prefix frontend run build
```

## Tiêu chí và cách ghi kết quả

**PASS** khi kết quả quan sát khớp kỳ vọng, **FAIL** khi sai kỳ vọng, **BLOCKED** khi môi trường cản trở, **CHƯA CHẠY** khi ca chưa được thực thi. Tách ca mô phỏng khỏi ca camera/loa thực. Kết quả của SQLite áp dụng cho môi trường kiểm thử đó. Ghi commit, lệnh và giới hạn xác minh trong [báo cáo](TEST_REPORT.md). Mọi lỗi hoặc ca chặn demo được chuyển sang D6-02 hoặc đầu việc release để xử lý hay chạy lại.
