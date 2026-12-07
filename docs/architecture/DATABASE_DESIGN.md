# DATABASE DESIGN & ERD (POSTGRESQL 16) — SLEEPALERT

> **Phase:** PHASE 4 – System Architecture (`P5.3`)  
> **Phụ trách:** `MEMBER_01`  
> **Chuẩn hóa:** 3NF — 10 bảng tiếng Anh thay thế hoàn toàn 29 bảng cồng kềnh của `DACN1`.  
> **Nguyên tắc lưu trữ ảnh:** Tuyệt đối **không lưu `BYTEA`** trong PostgreSQL; ảnh snapshot được lưu dạng JPEG tại `storage/snapshots/` và DB chỉ lưu đường dẫn tương đối `snapshot_path`.

---

## 1. Sơ đồ Thực thể Quan hệ (Mermaid ERD)

```mermaid
erDiagram
    users ||--o| drivers : "1-to-0..1"
    users ||--o{ notifications : "receives"
    users ||--o{ audit_logs : "performs"
    drivers ||--o{ vehicles : "default_driver"
    drivers ||--o{ schedules : "assigned"
    vehicles ||--o{ schedules : "scheduled"
    vehicles ||--o| camera_devices : "mounted"
    schedules ||--o{ driving_sessions : "executes"
    drivers ||--o{ driving_sessions : "drives"
    vehicles ||--o{ driving_sessions : "used_in"
    driving_sessions ||--o{ alert_events : "records"
    drivers ||--o{ alert_events : "triggers"
    vehicles ||--o{ alert_events : "originates"
    camera_devices ||--o{ alert_events : "captures"
    drivers ||--o{ incidents : "reports"
    vehicles ||--o{ incidents : "involves"

    users {
        serial id PK
        varchar username UK
        varchar password_hash
        varchar full_name
        varchar role "ADMIN | DRIVER"
        boolean is_active
        int token_version
        timestamptz created_at
    }
    drivers {
        serial id PK
        int user_id FK, UK
        varchar cccd_number UK
        date date_of_birth
        varchar gender
        varchar address
        varchar phone
        varchar license_number
        timestamptz created_at
    }
    vehicles {
        serial id PK
        varchar license_plate UK
        varchar model
        varchar vehicle_type
        varchar status "ACTIVE | MAINTENANCE | INACTIVE"
        int default_driver_id FK
        timestamptz created_at
    }
    camera_devices {
        serial id PK
        varchar device_code UK
        varchar device_key_hash
        int vehicle_id FK, UK
        timestamptz last_heartbeat_at
        float last_fps
        int outbox_pending
        boolean camera_ok
        timestamptz created_at
    }
    schedules {
        serial id PK
        int driver_id FK
        int vehicle_id FK
        varchar route_name
        timestamptz start_time
        timestamptz end_time
        varchar status "SCHEDULED | IN_PROGRESS | COMPLETED | CANCELLED"
        timestamptz created_at
    }
    driving_sessions {
        serial id PK
        int schedule_id FK
        int driver_id FK
        int vehicle_id FK
        timestamptz started_at
        timestamptz ended_at
        float calibrated_ear_base
        varchar status "ACTIVE | COMPLETED"
    }
    alert_events {
        serial id PK
        uuid event_id UK "Idempotent UUID from Edge"
        int session_id FK
        int driver_id FK
        int vehicle_id FK
        int device_id FK
        varchar alert_type "DROWSY | FATIGUED | DISTRACTED | FACE_LOST"
        varchar severity "LOW | MEDIUM | HIGH | CRITICAL"
        varchar status "NEW | ACKNOWLEDGED | RESOLVED | FALSE_ALARM"
        float ear_value
        float mar_value
        float perclos_value
        float head_pitch
        float head_yaw
        varchar snapshot_path
        text resolution_note
        int handled_by FK
        timestamptz occurred_at
        timestamptz created_at
    }
    incidents {
        serial id PK
        int driver_id FK
        int vehicle_id FK
        varchar title
        text description
        varchar status "OPEN | IN_PROGRESS | RESOLVED"
        text admin_response
        int resolved_by FK
        timestamptz created_at
        timestamptz updated_at
    }
    notifications {
        serial id PK
        int recipient_user_id FK
        int sender_user_id FK
        varchar title
        text message
        boolean is_read
        timestamptz created_at
    }
    audit_logs {
        serial id PK
        int actor_user_id FK
        varchar action
        varchar entity_type
        int entity_id
        text detail
        timestamptz created_at
    }
```

---

## 2. Đặc tả Chi tiết 10 Bảng & Ràng buộc (PK, FK, UNIQUE, CHECK, INDEX)

### 2.1 `users`
- **Mục đích:** Lưu tài khoản đăng nhập cho 2 vai trò `ADMIN` và `DRIVER`, quản lý `token_version` phục vụ thu hồi JWT fail-closed.
- **Ràng buộc:** `username UNIQUE NOT NULL`, `role CHECK (role IN ('ADMIN', 'DRIVER'))`, `token_version INTEGER NOT NULL DEFAULT 1`, `is_active BOOLEAN NOT NULL DEFAULT TRUE`.
- **Index:** `idx_users_username` (Unique).

### 2.2 `drivers`
- **Mục đích:** Hồ sơ chi tiết tài xế (nhập từ Quét QR CCCD hoặc nhập tay).
- **Ràng buộc:** `user_id FK -> users(id) ON DELETE CASCADE UNIQUE`, `cccd_number VARCHAR(20) UNIQUE NOT NULL`.
- **Index:** `idx_drivers_cccd`, `idx_drivers_user_id`.

### 2.3 `vehicles`
- **Mục đích:** Danh mục phương tiện trong đội xe.
- **Ràng buộc:** `license_plate VARCHAR(20) UNIQUE NOT NULL`, `status CHECK (status IN ('ACTIVE', 'MAINTENANCE', 'INACTIVE'))`, `default_driver_id FK -> drivers(id) ON DELETE SET NULL`.

### 2.4 `camera_devices`
- **Mục đích:** Quản lý thiết bị Edge gắn trên xe, khóa xác thực `X-Device-Key` (lưu dạng hash SHA-256) và thông số heartbeat mới nhất.
- **Ràng buộc:** `device_code VARCHAR(50) UNIQUE NOT NULL`, `vehicle_id FK -> vehicles(id) ON DELETE SET NULL UNIQUE`.
- **Index:** `idx_camera_devices_code`, `idx_camera_devices_heartbeat`.

### 2.5 `schedules`
- **Mục đích:** Lịch phân công ca lái cho tài xế và phương tiện.
- **Ràng buộc:** `driver_id FK -> drivers(id) ON DELETE RESTRICT`, `vehicle_id FK -> vehicles(id) ON DELETE RESTRICT`, `CHECK (end_time > start_time)`, `status CHECK (status IN ('SCHEDULED', 'IN_PROGRESS', 'COMPLETED', 'CANCELLED'))`.
- **Index chống trùng lịch:** `idx_schedules_driver_time (driver_id, start_time, end_time)`, `idx_schedules_vehicle_time (vehicle_id, start_time, end_time)`.

### 2.6 `driving_sessions`
- **Mục đích:** Ghi nhận phiên lái thực tế và giá trị hiệu chuẩn mắt `calibrated_ear_base`.
- **Ràng buộc:** `schedule_id FK -> schedules(id) ON DELETE SET NULL`, `driver_id FK -> drivers(id) ON DELETE RESTRICT`, `vehicle_id FK -> vehicles(id) ON DELETE RESTRICT`.

### 2.7 `alert_events`
- **Mục đích:** Lưu sự kiện cảnh báo từ Edge và quản lý vòng đời xử lý.
- **Ràng buộc:**
  - `event_id VARCHAR(36) UNIQUE NOT NULL` (**Idempotency key** chống ghi trùng từ SQLite Outbox).
  - `alert_type CHECK (alert_type IN ('DROWSY', 'FATIGUED', 'DISTRACTED', 'FACE_LOST'))`.
  - `status CHECK (status IN ('NEW', 'ACKNOWLEDGED', 'RESOLVED', 'FALSE_ALARM'))`.
  - `handled_by FK -> users(id) ON DELETE SET NULL`.
- **Index:** `idx_alert_events_event_id` (Unique), `idx_alert_events_status_time (status, occurred_at DESC)`, `idx_alert_events_driver (driver_id, occurred_at DESC)`.

### 2.8 `incidents`
- **Mục đích:** Báo cáo sự cố trên đường từ tài xế và phản hồi xử lý của Quản lý.
- **Ràng buộc:** `driver_id FK -> drivers(id) ON DELETE CASCADE`, `vehicle_id FK -> vehicles(id) ON DELETE SET NULL`, `resolved_by FK -> users(id) ON DELETE SET NULL`, `status CHECK (status IN ('OPEN', 'IN_PROGRESS', 'RESOLVED'))`.

### 2.9 `notifications`
- **Mục đích:** Thông báo từ Quản lý gửi tới Tài xế kèm cờ `is_read`.
- **Ràng buộc:** `recipient_user_id FK -> users(id) ON DELETE CASCADE`, `sender_user_id FK -> users(id) ON DELETE SET NULL`.
- **Index:** `idx_notifications_recipient_unread (recipient_user_id, is_read, created_at DESC)`.

### 2.10 `audit_logs`
- **Mục đích:** Nhật ký kiểm toán các thao tác nhạy cảm (đổi trạng thái cảnh báo, khóa tài khoản, tạo/xóa lịch).
- **Ràng buộc:** `actor_user_id FK -> users(id) ON DELETE SET NULL`.
- **Index:** `idx_audit_logs_entity (entity_type, entity_id, created_at DESC)`.
