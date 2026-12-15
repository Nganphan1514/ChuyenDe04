# ĐÁNH GIÁ ĐỊNH LƯỢNG HỆ THỐNG EDGE AI CV — SLEEPALERT

> **Học phần:** CS2028 – Chuyên đề 4: AI Product Development (End to End)  
> **Script tái hiện:** `python scripts/benchmark_edge_cv.py`  
> **Phạm vi đánh giá:** Hiệu chuẩn mắt 3 giây (`EyeCalibration`), bộ phân tích đa chỉ số 4 trạng thái (`DrowsinessAnalyzer`), tính độ đo sinh học (`EAR`, `MAR`, `PERCLOS`) và cơ chế Fail-Safe (`FACE_LOST`, `LOW_LIGHT`).

---

## Tổng duyệt Edge trước bảo vệ (13/12/2026)

**Nguồn chạy** `origin/main` tại `2404036`, Windows x64, Python 3.14.5 cho benchmark và unit test.

```powershell
python scripts/benchmark_edge_cv.py
python -m unittest discover -s tests/unit -v
```

- **ĐÃ CHẠY** — 7/7 kịch bản tín hiệu tổng hợp khớp trạng thái kỳ vọng trong 785 mẫu; ngưỡng EAR hiệu chuẩn là 0,2250. Vòng lặp benchmark đo trung bình **0,0055 ms/mẫu** khi thực thi analyzer trên các đặc trưng đã tạo sẵn. Phép đo bỏ qua camera, MediaPipe, loa, ghi ảnh và mạng.
- Accuracy, Precision, Recall và F1 đều 100% cho bài toán nhị phân có/không có cảnh báo trên 7 kịch bản. FPR 0% trên 2 kịch bản âm tính. Kiểm tra khớp đúng loại trạng thái được báo riêng bằng 7/7. **14/14 unit test Edge qua**.
- **CHƯA XÁC MINH** — Chưa có clip thật gán nhãn được cung cấp để tính báo sai hoặc bỏ sót. Không lấy số liệu tổng hợp làm độ chính xác trên camera.

### Kiểm tra mất kết nối

Dùng FastAPI và hai database SQLite thử nghiệm riêng cho backend và Edge. Cảnh báo DROWSY được tạo từ dữ liệu mô phỏng. Điểm nhận HTTP cục bộ tạm từ chối kết nối, sau đó mở lại để chuyển tiếp tới cùng backend thử. Luồng gửi dùng `EdgeApiClient` và `OfflineOutbox` thật.

| Mốc | Quan sát với event_id `bf8a1a9e-0d2f-423b-8cc0-a9eee21035bd` |
| --- | --- |
| Mất kết nối | Gửi thất bại, Outbox vẫn PENDING, backend có 0 bản ghi mang ID này. |
| Mở lại SQLite | Cùng ID vẫn nằm trong Outbox và `retry_count=1`. |
| Khôi phục đường gửi | Backend trả 201, bản ghi Outbox chuyển SENT. |
| Gửi lại cùng ID | Backend trả 200 và truy vấn danh sách cho đúng 1 bản ghi. |

### Diễn tập webcam tại bàn

**CHƯA XÁC MINH trên máy chạy kiểm thử.** OpenCV 4.11.0 và NumPy 1.26.4 nạp được với Python 3.10.11. Kiểm tra `VideoCapture` với DirectShow và Media Foundation ở index 0 và 1 đều không mở được camera trong phiên này. Vì vậy chưa ghi được trạng thái HUD, kết quả webcam hoặc tiếng còi thật.

Sau khi chuẩn bị phụ thuộc Edge trên máy demo như [hướng dẫn cài đặt](../guides/INSTALLATION_GUIDE.md), chạy từ thư mục repo:

```powershell
python -m edge_core.main
```

Với Windows và virtualenv đã cấu hình đúng, cũng có thể chạy `run_edge.bat`. Dùng backend thử và khóa thiết bị demo phù hợp nếu muốn kiểm tra đồng bộ lên dashboard.

| Thao tác | Dấu hiệu cần quan sát | Kết quả webcam |
| --- | --- | --- |
| Mở HUD và nhìn thẳng khoảng 3 giây | Hình chuyển động, FPS hiển thị, `CALIBRATING` chuyển sang trạng thái có EAR/Thr. | CHƯA XÁC MINH |
| Chớp mắt bình thường | Quan sát trạng thái và ghi lại nếu có báo nhầm. | CHƯA XÁC MINH |
| Nhắm mắt khoảng 2 giây, rồi mở lại | Quan sát `DROWSY`, viền đỏ, thời điểm còi và thời điểm trở về trạng thái bình thường. | CHƯA XÁC MINH |
| Cúi đầu khoảng 3 giây | Kiểm tra HUD hiện `DISTRACTED` nếu góc và thời gian đạt ngưỡng. | CHƯA XÁC MINH |
| Giảm sáng khi vẫn thấy mặt | Kiểm tra banner `LOW LIGHT`. Nếu mất mặt, banner `FAIL-SAFE` có ưu tiên cao hơn. | CHƯA XÁC MINH |

Phím `1` tạm dừng, `2` chạy lại và hiệu chuẩn lại, `q` thoát.

Nếu webcam chưa sẵn sàng, mở Dashboard và chạy `python -m scripts.demo_alert_flow --base-url http://127.0.0.1:8000` với backend demo đã seed. Đổi cổng trong URL nếu đang dùng backend khác. Script đã được chạy với FastAPI và SQLite thử nghiệm tại cổng 52370. Kết quả là HTTP 201 rồi 200 với cùng bản ghi. Khi bảo vệ, giới thiệu rõ đây là cảnh báo tổng hợp dùng để minh họa luồng truyền.

---

## 1. Kiến trúc AI & Lý do Lựa chọn Giải pháp

SleepAlert áp dụng kiến trúc **Hybrid Edge Computer Vision** gồm 2 tầng:
1. **Tầng Trích xuất Đặc trưng bằng Deep Learning (Pre-trained):** Sử dụng mô hình **MediaPipe Face Mesh (468 3D Facial Landmarks)** chạy trực tiếp trên CPU biên + thuật toán **OpenCV `solvePnP`** ước lượng góc quay đầu 3D (`Pitch`, `Yaw`).
2. **Tầng Suy luận Quyết định Đa chỉ số (Deterministic Rule-Based + Dynamic Calibration):**
   - Hiệu chuẩn ngưỡng mở mắt riêng theo từng tài xế trong 3.0 giây đầu (`EyeCalibration`: $EAR_{thresh} = 0.75 \times \text{median}(EAR_{base})$), điều chỉnh ngưỡng theo mẫu mở mắt của từng người.
   - Phân loại ưu tiên 4 trạng thái (`DROWSY` → `DISTRACTED` → `FATIGUED` → `AWAKE`) với cơ chế **hysteresis latch** (chỉ tắt còi khi tài xế mở mắt liên tục $\ge 0.5$s) và **Fail-Safe** (`FACE_LOST` khi mất mặt $\ge 3.0$s, cảnh báo `LOW_LIGHT` khi $V_{mean} < 30$).
   - **Vì sao chọn Rule-Based thay vì SVM/CNN tự huấn luyện ở bản MVP?** Minh bạch tuyệt đối (explainable AI cho an toàn giao thông), độ trễ tầng suy luận $< 0.01$ ms/frame, không phụ thuộc bộ dataset gán nhãn hàng chục nghìn giờ lái xe đêm, và có thể kiểm tra các ngưỡng bằng kịch bản tái hiện được.

---

## 2. Kết quả Thực nghiệm Định lượng (7 Kịch bản Chuẩn hóa @ 30 FPS)

Lượt đo tham chiếu của nhóm (`python scripts/benchmark_edge_cv.py`):

| Chỉ số đánh giá | Kết quả đo thực tế | Mục tiêu thiết kế | Đánh giá |
| :--- | :---: | :---: | :---: |
| Ngưỡng $EAR_{thresh}$ sau hiệu chuẩn 3s ($EAR_{base} = 0.30$) | `0.2250` | $0.75 \times 0.30 = 0.2250$ | **PASS** |
| Tổng số khung hình đánh giá | **785 frames** (7 kịch bản) | $\ge 500$ frames | **PASS** |
| Độ trễ trung bình tầng Analyzer (`DrowsinessAnalyzer.update`) | **0.0024 ms/frame** | $\le 1.0$ ms/frame | **PASS** |
| Thông lượng suy luận tối đa tầng Analyzer | **~416.534 lượt xử lý/giây trong benchmark** | $\ge 30$ FPS | **PASS** |
| **Accuracy nhị phân** (có hoặc không có cảnh báo) | **100.0%** (7/7) | $\ge 90\%$ | **PASS** |
| **Precision** (Độ chính xác cảnh báo) | **100.0%** | $\ge 90\%$ | **PASS** |
| **Recall / Sensitivity** (Độ nhạy phát hiện nguy hiểm) | **100.0%** | **100%** (an toàn tính mạng) | **PASS** |
| **F1-Score** | **100.0%** | $\ge 90\%$ | **PASS** |
| **False Positive Rate (FPR)** trên 2 kịch bản không kỳ vọng cảnh báo | **0.0%** | $\le 5\%$ | **PASS** |

### Bảng Chi tiết 7 Kịch bản Kiểm thử

| Mã kịch bản | Mô tả đầu vào (30 FPS) | Trạng thái kỳ vọng | Trạng thái đo được | Kết quả |
| :--- | :--- | :---: | :---: | :---: |
| `S1_Normal_Awake` | Lái xe tỉnh táo 5s (150 frames, $EAR=0.30$) | `AWAKE` | `AWAKE` | **PASS** |
| `S2_Natural_Blinks_NoFalseAlarm` | 2 lần chớp mắt tự nhiên 0.13s (4 frames/lần, PERCLOS 5.3%) | `AWAKE` | `AWAKE` | **PASS** |
| `S3_Heavy_Blinks_PERCLOS_Warn` | 3 lần nhắm mắt nặng 0.27s (8 frames/lần, PERCLOS 18.75% $\ge 15\%$) | `FATIGUED` | `FATIGUED` | **PASS** |
| `S4_Microsleep_2s` | Nhắm mắt liên tục 2.0s (60 frames, $EAR=0.12$) | `DROWSY` | `DROWSY` | **PASS** |
| `S5_HeadDown_Distraction` | Cúi đầu $Pitch=-28^\circ$ liên tục 2.5s (75 frames) | `DISTRACTED` | `DISTRACTED` | **PASS** |
| `S6_Yawning_Fatigue` | Ngáp $MAR=0.72$ liên tục 25 frames ($\ge 20$ frames) | `FATIGUED` | `FATIGUED` | **PASS** |
| `S7_FaceLost_LowLight_FailSafe` | Mất mặt 3.5s (105 frames) + thiếu sáng $V_{mean}=18 < 30$ | `FACE_LOST` | `FACE_LOST` | **PASS** |

### Log Thực thi Thực tế (`python scripts/benchmark_edge_cv.py`)

```text
=== SleepAlert Edge CV Quantitative Benchmark ===
Calibrated EAR threshold : 0.2250
Total frames evaluated   : 785
Avg analyzer latency     : 0.0024 ms/frame
Analyzer throughput      : 416,534 FPS
Accuracy=100.0% | Precision=100.0% | Recall=100.0% | F1=100.0% | FPR=0.0%

Scenario Results:
  - S1_Normal_Awake                    expected=AWAKE      got=AWAKE      [PASS]
  - S2_Natural_Blinks_NoFalseAlarm     expected=AWAKE      got=AWAKE      [PASS]
  - S3_Heavy_Blinks_PERCLOS_Warn       expected=FATIGUED   got=FATIGUED   [PASS]
  - S4_Microsleep_2s                   expected=DROWSY     got=DROWSY     [PASS]
  - S5_HeadDown_Distraction            expected=DISTRACTED got=DISTRACTED [PASS]
  - S6_Yawning_Fatigue                 expected=FATIGUED   got=FATIGUED   [PASS]
  - S7_FaceLost_LowLight_FailSafe      expected=FACE_LOST  got=FACE_LOST  [PASS]
```

---

## 3. Giới hạn Công bố Trung thực & Hướng Đánh giá Tiếp theo
- Các chỉ số trên đo chính xác **tầng hiệu chuẩn & tầng phân loại đa chỉ số** trên chuỗi telemetry chuẩn hóa (synthetic biometric sequences), tách biệt khỏi sai số phát hiện landmark của camera RGB thực tế.
- Trong môi trường xe đêm thực tế hoặc tài xế đeo kính râm tối màu, độ chính xác phụ thuộc vào chất lượng ánh sáng đầu vào của MediaPipe Face Mesh; phiên bản triển khai sản xuất (Post-MVP) cần bổ sung camera hồng ngoại **IR 850nm** và thu thập tập video thực tế (như NTHU-DDD / YawDD) để hiệu chỉnh thêm ngưỡng theo điều kiện ánh sáng Việt Nam.


## 4. Tổng duyệt trên bản tích hợp `2404036`

Chạy lại `python scripts/benchmark_edge_cv.py` trên Windows, Python 3.14.5. Kết quả 7/7 trạng thái đúng kỳ vọng trên 785 mẫu tín hiệu tổng hợp, ngưỡng EAR hiệu chuẩn là 0,2250. Thời gian trung bình của vòng lặp benchmark là 0,0093 ms/mẫu trong lượt này. Camera, MediaPipe, ghi ảnh, âm thanh và truyền mạng nằm ngoài phép đo.

- Accuracy, Precision, Recall và F1 nhị phân trong lượt này đều 100%, FPR 0%. Mẫu số là 7 kịch bản gồm 5 kịch bản kỳ vọng có cảnh báo và 2 kịch bản không kỳ vọng cảnh báo. Bảng 7/7 dùng thêm điều kiện khớp nhãn trạng thái.
- **Video thực địa và camera/loa thật:** chưa có tập clip gán nhãn hoặc số đo được cung cấp cho lượt tổng duyệt này. Khi ghi được clip, lưu điều kiện ánh sáng, nhãn kỳ vọng, trạng thái quan sát, cảnh báo sai hoặc bỏ sót và mốc bắt đầu đo độ trễ. Xem [kịch bản tổng duyệt](../report/DEMO_SCRIPT.md).
