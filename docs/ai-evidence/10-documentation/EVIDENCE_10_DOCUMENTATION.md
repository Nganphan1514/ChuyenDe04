# Minh chứng AI hỗ trợ tài liệu và demo (P9.2)

**D6-04 · Member 2**

## Yêu cầu và nguồn dùng để soạn

Dùng AI để phác thảo hướng dẫn cho hai vai trò và kịch bản trình bày trong 7 phút. Đối chiếu từng nút, route, biến môi trường và kết quả kỳ vọng với repo. Gắn báo cáo CLO2/CLO3/CLO4 với minh chứng đã có và phân công của hai thành viên.

## Hiệu chỉnh trong lúc kiểm tra

| Đề xuất hoặc phát hiện | Đối chiếu và điều chỉnh |
| --- | --- |
| Tái dùng script demo cũ | Script gọi endpoint của prototype. Đã chuyển sang đường ingest có khóa thiết bị thử, cùng event_id cho hai lần gửi. Trên SQLite thử, script thật trả HTTP 201 và HTTP 200 cho cùng ID. |
| Chạy demo QR bằng webcam | Giữ ca quét trên máy demo và thêm đường dán QR giả đã xác nhận trong QA. |
| Trình bày tác động khi mất mạng | Kịch bản tách ca phần cứng khỏi ca thử kết nối localhost. Đối chiếu báo cáo để chỉ nêu số liệu đã chạy. |
| Tổng hợp 70/30 và CLO | Giữ tỷ trọng theo bảng phân công, thêm commit và đầu ra kiểm chứng được, ghi rõ phần PR riêng. |

## Đầu ra bàn giao

- [Hướng dẫn người dùng](../../guides/USER_GUIDE.md)
- [Báo cáo cuối kỳ](../../report/FINAL_REPORT.md)
- [Demo 7 phút và phương án fallback](../../report/DEMO_SCRIPT.md)
- [Câu hỏi phản biện](../../report/DEFENSE_QA.md)
- [Báo cáo QA](../../testing/TEST_REPORT.md)
