# Câu hỏi phản biện · SleepAlert

| Câu hỏi | Câu trả lời ngắn |
| --- | --- |
| AI trong tính năng phát hiện là phần nào? | MediaPipe Face Mesh đã huấn luyện sẵn trích landmark. Nhóm dùng các luật theo EAR, MAR, PERCLOS và Head Pose để phân loại trạng thái. |
| Tại sao cần hiệu chuẩn 3 giây? | EAR ở trạng thái mở mắt thay đổi theo từng người và góc đặt camera. Lấy median khi nhìn thẳng rồi dùng ngưỡng 0,75 × EAR cơ sở giúp ngưỡng bám theo mẫu cá nhân. |
| Nhắm mắt 1,5 giây nghĩa là gì? | Với dữ liệu đủ điều kiện, bộ luật dùng quãng thời gian liên tục dưới ngưỡng để nhận DROWSY. Đây là ngưỡng cấu hình của sản phẩm. |
| Nếu trời tối hoặc mặt ra ngoài khung? | Hệ thống phát hiện độ sáng thấp hoặc mất khuôn mặt kéo dài, hiển thị cảnh báo chất lượng đầu vào. Các ca này có kiểm thử bằng dữ liệu tổng hợp. |
| Còi có làm giảm tốc độ vòng camera? | Vòng camera gửi yêu cầu vào hàng đợi và worker phát âm thanh riêng. Đã đo lượt dispatch mô phỏng. Cần đo âm thanh bắt đầu trên thiết bị thật để kiểm tra ngưỡng 500 ms. |
| Mất 4G thì cảnh báo đến Admin thế nào? | Edge vẫn xử lý cục bộ và lưu SQLite Outbox. Khi kết nối lại, worker gửi theo cùng event_id. API nhận lại cùng ID sẽ trả bản ghi cũ. Hết retry chuyển DEAD_LETTER để xử lý tiếp. |
| Vì sao SSE phù hợp? | Dashboard chủ yếu nhận sự kiện một chiều từ máy chủ. Các thao tác cập nhật, truy vấn danh sách và gửi sự cố vẫn dùng REST. |
| Tài xế có thể thấy ảnh cảnh báo người khác không? | Backend xác định vai trò và quyền sở hữu từ phiên đăng nhập. Kết quả kiểm thử có ca xác minh truy cập ảnh ngoài phạm vi bị từ chối. |
| Vì sao chống trùng lịch ở backend? | Cùng một xe hay tài xế chỉ được xếp vào các khoảng thời gian không giao nhau. Backend kiểm tra dữ liệu có thẩm quyền và trả 409 khi trùng, kể cả khi thao tác đến từ client khác. |
| Có số liệu độ chính xác ngoài đường không? | Đợt này có unit test dữ liệu tổng hợp, kiểm thử API, các luồng nghiệp vụ và responsive. Muốn kết luận về độ chính xác cần video đã gán nhãn, nhiều điều kiện ánh sáng và đo false positives/false negatives. |
| Dùng AI để làm đồ án thì nhóm kiểm chứng thế nào? | Nhóm đọc lại yêu cầu, chọn đề xuất phù hợp, đối chiếu routes/UI, chạy test và ghi giới hạn. Nhóm đã tự phát hiện & sửa lỗi `SSEManager` không thread-safe, lỗi cross-thread `pyttsx3` trên Windows, lỗi import `edge_core.alerts`, và 8 phát hiện Code Review `CR-01..CR-08` (gồm loại bỏ JWT khỏi URL query string ở SSE). |
| 70/30 dựa trên gì? | Tỷ trọng đi theo phân công giữa Phan Thị Thanh Ngân (`23IT179` – 70%) và Võ Xuân Ngọc (`23IT180` – 30%). Báo cáo liệt kê đầy đủ đầu ra và commit hash của từng người để đối chiếu. |
| Khi nhiều Admin mở Dashboard SSE cùng lúc và thao tác cập nhật trạng thái thì có lỗi concurrency không? | Ban đầu AI sinh `queue.put_nowait()` trực tiếp từ sync route (worker threadpool) — không an toàn luồng. Nhóm đã sửa `SSEManager` lưu `(queue, loop)` và dùng `loop.call_soon_threadsafe(...)`, có test đa luồng xác minh. |
| Nếu kẻ tấn công brute-force mật khẩu hoặc đánh cắp JWT cũ thì hệ thống xử lý ra sao? | `/api/v1/auth/login` có Sliding-Window Rate Limiter trả `HTTP 429` sau 10 lần sai/60s. Khi logout, khóa tài khoản hoặc đổi mật khẩu (`/auth/change-password`), `token_version` tăng lên và toàn bộ token cũ bị từ chối ngay lập tức theo cơ chế fail-closed. Ngoài ra cả SSE `/events/stream` và `/snapshots/{filename}` đều bắt buộc header `Authorization: Bearer` (không nhận `?token=` trên URL). |
| Nhóm đo độ chính xác và độ trễ của Edge AI như thế nào? | Benchmark chạy 7 kịch bản tín hiệu tổng hợp, 785 mẫu, và 7/7 trạng thái khớp kỳ vọng. Thời gian 0,0093 ms/mẫu là thời gian trung bình của vòng lặp benchmark trong lượt tổng duyệt. Cần phép đo riêng để kết luận về video, camera và loa. |
| Vì sao lịch sử Git tập trung vào tuần cuối? | Các mốc PR và PushEvent kiểm tra được tập trung vào tháng 12. Ngày commit trong Git khác với thời gian GitHub nhận push. Với tuần thiếu bản ghi, nhóm ghi chưa đủ bằng chứng và trình bày phần việc qua diff, test và demo. |

---

## Phân công Làm chủ Mã nguồn khi Vấn đáp Trực tiếp (Deep-Dive Code Ownership)

Mỗi thành viên chịu trách nhiệm mở trực tiếp file mã nguồn trên IDE và giải thích chi tiết cơ chế hoạt động nếu hội đồng kiểm tra:

- **`MEMBER_01` — Phan Thị Thanh Ngân (`23IT179`):**
  - Cơ chế `token_version` fail-closed & loại bỏ `?token=` trong `backend/app/api/deps.py`.
  - Thuật toán chống trùng lịch `[start_time, end_time)` chuẩn hóa UTC trong `backend/app/services/fleet_service.py`.
  - Cơ chế `loop.call_soon_threadsafe(...)` chống race-condition trong `backend/app/services/sse_manager.py`.
  - Hàng đợi bền SQLite WAL `OfflineOutbox` + idempotent `event_id` trong `edge_core/sync/offline_outbox.py`.
  - Công thức hiệu chuẩn mắt 3 giây `EyeCalibration` ($0.75 \times \text{median}(EAR_{base})$) & 4 trạng thái hysteresis latch trong `edge_core/detection/`.
- **`MEMBER_02` — Võ Xuân Ngọc (`23IT180`):**
  - Cơ chế `pendingRefresh` chia sẻ 1 promise refresh JWT khi gặp đồng thời nhiều `HTTP 401` trong `frontend/src/services/api.js`.
  - Hook `useResource.js` hủy request cũ bằng `AbortController` & `useAlertStream.js` đọc SSE bằng `fetch()` streaming + `Authorization: Bearer`.
  - Luồng quét & fallback dán chuỗi QR CCCD Việt Nam trong `frontend/src/components/QrCccdScannerModal.jsx`.
  - Quy trình kiểm thử responsive `375px` (Driver Mobile) / `1440px` (Admin Desktop) & hệ thống test QA trong `docs/testing/TEST_REPORT.md`.

## Lời trình bày khoảng 60 giây của Ngọc

> Em là Võ Xuân Ngọc, phụ trách frontend, QA và hồ sơ bảo vệ. Em làm luồng đăng nhập, cổng Tài xế trên điện thoại và các màn hình Admin quản lý tài xế, quét QR CCCD, xe, lịch chạy và sự cố. Sau đó em tách các phần giao diện dùng chung và kiểm tra lại các luồng chính.
>
> Trong QA, em dùng AI để lập ma trận ca từ PRD, rồi đối chiếu source và chạy thử. Bộ test ban đầu bỏ sót đường import âm thanh. Khi chạy smoke test em gặp lỗi, sửa export sang `AsyncAudioEngine` và kiểm tra lại worker.
>
> Ở lượt tổng duyệt, dashboard nhận cảnh báo tổng hợp qua SSE. Em mở chi tiết và xử lý đến trạng thái hoàn tất. Ở cổng Tài xế 375 px, em xem lịch, thông báo và gửi sự cố thành công. Các PR, diff và kết quả kiểm thử nằm trong báo cáo. Phần đo bằng camera và loa thật cần kiểm tra trên máy demo.

## Năm câu Ngọc nên tập

| Câu hỏi | Câu trả lời ngắn |
| --- | --- |
| Vì sao dùng SSE? | Dashboard cần nhận sự kiện một chiều từ server. Frontend đọc stream với Bearer header. Các thao tác cập nhật vẫn dùng REST. |
| Hệ thống phân quyền thế nào? | ProtectedRoute điều hướng theo vai trò. Backend xác minh JWT và quyền sở hữu từng bản ghi, ví dụ ảnh cảnh báo của tài xế. |
| QR CCCD hoạt động thế nào? | Web quét hoặc nhận chuỗi dán, backend parse để điền form. Danh sách che số CCCD. Có thể demo bằng QR giả hoặc nhập tay. |
| Ý nghĩa của kết quả 7/7 là gì? | Bảy kịch bản tín hiệu sinh tổng hợp khớp trạng thái kỳ vọng. Muốn kết luận trên video thật cần dữ liệu gán nhãn và phép đo từ camera. |
| Thầy kiểm tra phần em làm ở đâu? | Mở PR 28, 30, 31 và 32 để xem diff và mốc hoạt động; đối chiếu ca kiểm thử trong báo cáo. Tuần thiếu bằng chứng push được ghi riêng. |

Ví dụ để mở code khi được hỏi. Yêu cầu AI dựng ma trận QA → smoke test phát hiện lỗi import → đổi export sang `AsyncAudioEngine` → xác minh worker xử lý hai loại cảnh báo. [Minh chứng QA](../ai-evidence/09-testing/EVIDENCE_09_TESTING.md) · [Diff PR #32](https://github.com/Nganphan1514/ChuyenDe04/pull/32/files)

## Ba câu Ngân nên tập

- MediaPipe Face Mesh trích landmark. Edge tính EAR, MAR, PERCLOS và góc đầu, rồi dùng bộ luật theo thời gian để phân loại.
- Khi gián đoạn kết nối, Outbox giữ sự kiện theo event_id. Lượt thử localhost xác nhận bản ghi qua PENDING → SENT và backend trả 201/200 cho cùng ID.
- Benchmark đo tầng luật trên tín hiệu tổng hợp. Video thực và thời gian từ camera đến còi cần kiểm tra riêng.
