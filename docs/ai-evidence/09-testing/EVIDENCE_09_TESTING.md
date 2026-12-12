# Minh chứng AI hỗ trợ kiểm thử (P8.1–P8.3)

**D6-01 · Member 2**

## Yêu cầu giao cho AI

Dùng PRD và acceptance criteria để tạo ma trận MVP-01 đến MVP-14. Đối chiếu từng kỳ vọng với test, API và UI đã có. Chạy kiểm thử tự động và thử hai vai trò trên cơ sở dữ liệu tạm. Ghi lại kết quả thực tế và những phần cần phần cứng.

## Phản biện và xác minh

- Ở lượt rà soát đầu, 32 ca pytest qua nhưng nhóm test chưa chạm đường import của gói âm thanh. Smoke test chạy trực tiếp mới phát hiện lỗi này. Sau khi đổi export, worker và tra cứu trạm nghỉ chạy được.
- SSE được xác nhận trên FastAPI đang chạy với event ingest và cập nhật cảnh báo, tách khỏi kiểm tra DOM.
- Browser chạy bản build React ở hai chiều rộng. Người dùng 375 px có năm đích điều hướng cao ít nhất 44 px. Cổng Admin ở 1440 px có bảy đích và không tràn ngang khung.
- Dữ liệu thử là seed, ảnh tổng hợp và QR giả. Nhánh các ca dùng phần cứng được ghi riêng trong báo cáo.

## Trích kết quả quan sát

```text
32 passed, 2 warnings, 4 subtests passed
Vite 5.4.21: 1680 modules transformed, built in 29.71s
QA-03 PASS audio worker dispatched both messages, 0.33 ms, speaker disabled
QA-04 PASS offline fallback and async cache (one network attempt)
QA-06 PASS retry retained after reopening SQLite; backend HTTP 201 then 200 for same event_id
QA-10 PASS actual SSE connected, alert_created and alert_updated; authorized snapshot HTTP 200
PASS admin 1440px 7 routes
PASS driver 375px 5 routes
```

[Xem kế hoạch](../../testing/TEST_PLAN.md) · [Ca kiểm thử](../../testing/TEST_CASES.md) · [Kết quả theo ca](../../testing/TEST_REPORT.md).
