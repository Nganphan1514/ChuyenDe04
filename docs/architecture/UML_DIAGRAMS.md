# Sơ đồ UML SleepAlert

**D2-04 · Member 2.** Bộ sơ đồ bám theo [kiến trúc](ARCHITECTURE_OVERVIEW.md), [API](API_SPECIFICATION.md) và [lược đồ PostgreSQL](DATABASE_DESIGN.md). Các nhánh xử lý được đối chiếu với backend và Edge ở `94f1957`.

## 1. Use case và tác nhân

Mermaid flowchart biểu diễn tác nhân bên ngoài và các ca sử dụng trong ranh giới SleepAlert.

```mermaid
flowchart TD
    Admin["ADMIN"]
    Driver["DRIVER"]
    Edge["Edge Camera Unit"]
    subgraph SleepAlert
        Auth(["Đăng nhập và quản lý phiên"])
        Fleet(["Quản lý tài xế, xe và lịch"])
        Alert(["Giám sát cảnh báo và camera"])
        Personal(["Xem lịch, cảnh báo và hồ sơ cá nhân"])
        Incident(["Gửi và xử lý sự cố"])
        Sync(["Đồng bộ cảnh báo và heartbeat"])
    end
    Admin --- Auth
    Driver --- Auth
    Admin --- Fleet
    Admin --- Alert
    Admin --- Incident
    Driver --- Personal
    Driver --- Incident
    Edge --- Sync
```

Admin tạo tài xế bằng QR CCCD hoặc nhập tay. Driver chỉ xem dữ liệu thuộc hồ sơ của mình. Edge xác thực bằng `X-Device-Key` khi gửi cảnh báo và heartbeat.

## 2. Sequence cảnh báo và đồng bộ ngoại tuyến

```mermaid
sequenceDiagram
    participant Edge as Edge Runner
    participant Audio as Audio Worker
    participant Queue as SQLite Outbox
    participant API as FastAPI
    participant Admin as Admin Web SSE
    Admin->>API: GET /api/v1/events/stream
    Edge->>Audio: Xếp còi khi phát hiện DROWSY
    Note over Edge,Audio: Mục tiêu phát cảnh báo tại cabin dưới 500 ms
    Edge->>Queue: Lưu PENDING với event_id và ảnh nếu có
    Edge->>Queue: Đọc các sự kiện PENDING theo chu kỳ
    Edge->>API: POST /api/v1/internal/alerts
    alt Backend nhận sự kiện mới
        API->>API: Lưu cảnh báo vào PostgreSQL
        API-->>Admin: alert_created
        API-->>Edge: 201
        Edge->>Queue: Đánh dấu SENT
    else event_id đã được ghi nhận
        API-->>Edge: 200, bỏ qua sự kiện trùng
        Edge->>Queue: Đánh dấu SENT
    else Gửi thất bại
        Edge->>Queue: Ghi lỗi và tăng số lần thử
        Note over Edge,Queue: Giữ PENDING hoặc chuyển DEAD_LETTER khi đạt giới hạn
    end
```

Độ trễ 500 ms là mục tiêu của thiết kế. Nhánh offline vẫn phát cảnh báo tại cabin và lưu hàng đợi trên thiết bị.

## 3. Sequence tạo tài xế bằng QR CCCD

```mermaid
sequenceDiagram
    actor Admin
    participant Web as Admin Web
    participant API as FastAPI
    participant DB as PostgreSQL
    Admin->>Web: Mở form thêm tài xế
    alt Quét hoặc dán chuỗi QR
        Web->>API: POST /api/v1/drivers/parse-cccd-qr
        alt Đọc được dữ liệu
            API-->>Web: 200 và dữ liệu điền trước
        else Dữ liệu sai định dạng
            API-->>Web: 422
            Web-->>Admin: Báo lỗi và cho nhập tay
        end
    else Nhập tay
        Admin->>Web: Điền thông tin vào form
    end
    Admin->>Web: Kiểm tra và xác nhận lưu
    Web->>API: POST /api/v1/drivers
    API->>DB: Tạo User và Driver trong một transaction
    alt Tạo thành công
        DB-->>API: Commit
        API-->>Web: 201 và hồ sơ đã tạo
    else Trùng username hoặc CCCD
        API-->>Web: 409
        Web-->>Admin: Giữ form và hiển thị lỗi
    end
```

## 4. Sequence đăng nhập và làm mới token

```mermaid
sequenceDiagram
    actor Member as ADMIN hoặc DRIVER
    participant Web as Web client
    participant API as FastAPI
    participant DB as PostgreSQL
    Member->>Web: Nhập tài khoản và mật khẩu
    Web->>API: POST /api/v1/auth/login
    API->>DB: Đọc tài khoản, trạng thái và token_version
    alt Hợp lệ và tài khoản đang hoạt động
        API-->>Web: 200, access token, refresh token và user
        Web-->>Member: Mở trang chủ theo vai trò
    else Sai thông tin hoặc tài khoản bị khóa
        API-->>Web: 401
    end
    opt Cần làm mới access token
        Web->>API: POST /api/v1/auth/refresh
        API->>DB: Kiểm tra trạng thái và token_version
        alt Refresh hợp lệ
            API-->>Web: 200 và cặp token mới
        else Refresh hết hạn, bị thu hồi hoặc DB không khả dụng
            API-->>Web: 401
            Web-->>Member: Yêu cầu đăng nhập lại
        end
    end
```

## 5. Activity xử lý vòng đời cảnh báo

```mermaid
flowchart TD
    Open(["Mở chi tiết cảnh báo"]) --> Action["Gửi trạng thái và ghi chú nếu có"]
    Action --> Allowed{"Chuyển trạng thái hợp lệ?"}
    Allowed -->|Không| Reject["Giữ trạng thái và báo lỗi"]
    Allowed -->|Có| Store["Lưu trạng thái và ghi audit log"]
    Store --> Stream["Phát alert_updated qua SSE"]
    Stream --> End(["Cập nhật danh sách Admin"])
```

| Hiện tại | Đích hợp lệ trong backend |
|---|---|
| `NEW` | `ACKNOWLEDGED`, `RESOLVED`, `FALSE_ALARM` |
| `ACKNOWLEDGED` | `RESOLVED`, `FALSE_ALARM` |
| `RESOLVED`, `FALSE_ALARM` | Trạng thái kết thúc |

## 6. Activity lập lịch chống trùng ca

Sơ đồ áp dụng khi tạo lịch hoặc cập nhật lịch còn hiệu lực. Khi cập nhật, bỏ qua chính bản ghi đang sửa trong phép kiểm tra trùng.

```mermaid
flowchart TD
    Start(["Gửi lịch chạy"]) --> Valid{"Kết thúc sau bắt đầu?"}
    Valid -->|Không| Invalid["Trả 422"]
    Valid -->|Có| Compare["Đối chiếu lịch còn hiệu lực của xe hoặc tài xế"]
    Compare --> Overlap{"Khoảng thời gian giao nhau?"}
    Overlap -->|Có| Conflict["Trả 409 và giữ dữ liệu form"]
    Overlap -->|Không| Save["Lưu lịch vào PostgreSQL"]
    Save --> Done(["Trả lịch đã lưu"])
```

Hai ca liền nhau có thể dùng chung mốc kết thúc và bắt đầu. Giao nhau khi `existing.start_time < new.end_time` và `existing.end_time > new.start_time`. Dịch vụ so với các lịch `SCHEDULED` hoặc `IN_PROGRESS`.

## 7. Class các thực thể chính

```mermaid
classDiagram
    direction TB
    class User {
        +int id
        +string username
        +string role
        +boolean is_active
        +int token_version
    }
    class Driver {
        +int id
        +int user_id
        +string cccd_number
    }
    class Vehicle {
        +int id
        +string license_plate
        +int default_driver_id
    }
    class Schedule {
        +int id
        +datetime start_time
        +datetime end_time
        +string status
    }
    class DrivingSession {
        +int id
        +datetime started_at
        +datetime ended_at
    }
    class CameraDevice {
        +int id
        +string device_code
        +datetime last_heartbeat_at
    }
    class AlertEvent {
        +int id
        +string event_id
        +string alert_type
        +string status
        +string snapshot_path
    }
    class Incident {
        +int id
        +string status
    }
    class Notification {
        +int id
        +boolean is_read
    }
    class AuditLog {
        +int id
        +string action
        +string entity_type
    }
    Driver "0..1" --> "1" User : account
    Vehicle "0..*" --> "0..1" Driver : default driver
    Schedule "0..*" --> "1" Driver : assigned driver
    Schedule "0..*" --> "1" Vehicle : assigned vehicle
    DrivingSession "0..*" --> "0..1" Schedule : planned schedule
    DrivingSession "0..*" --> "1" Driver : driver
    DrivingSession "0..*" --> "1" Vehicle : vehicle
    CameraDevice "0..1" --> "0..1" Vehicle : installed on
    AlertEvent "0..*" --> "0..1" DrivingSession : observed during
    AlertEvent "0..*" --> "0..1" CameraDevice : originated from
    AlertEvent "0..*" --> "0..1" Driver : observed driver
    AlertEvent "0..*" --> "0..1" Vehicle : vehicle
    AlertEvent "0..*" --> "0..1" User : handled by
    Incident "0..*" --> "1" Driver : reported by
    Incident "0..*" --> "0..1" Vehicle : related vehicle
    Incident "0..*" --> "0..1" User : resolved by
    Notification "0..*" --> "1" User : recipient
    Notification "0..*" --> "0..1" User : sender
    AuditLog "0..*" --> "0..1" User : actor
```

Các trường trong sơ đồ là trích yếu. Xem khóa ngoại, tính nullable và ràng buộc ở [lược đồ DB](DATABASE_DESIGN.md) và [mô hình SQLAlchemy](../../backend/app/models/).
