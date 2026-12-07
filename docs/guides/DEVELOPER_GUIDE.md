# DEVELOPER GUIDE — SLEEPALERT

> **Phụ trách:** `MEMBER_01` (Chương 9 — `P9.1`)

---

## 1. Cấu trúc Thư mục Dự án

```text
ChuyenDe04/
├── backend/
│   ├── alembic/                    # Alembic migrations (0001_initial_schema.py)
│   ├── alembic.ini
│   └── app/
│       ├── main.py                 # FastAPI entrypoint, CORS whitelist, /api/v1/health
│       ├── core/                   # config.py, database.py, security.py, logging.py, exceptions.py
│       ├── models/                 # 10 SQLAlchemy 2.0 ORM models (user, fleet, operations)
│       ├── schemas/                # Pydantic v2 request/response schemas
│       ├── services/               # Business logic (auth, cccd_parser, driver, fleet, alert, sse_manager)
│       ├── api/
│       │   ├── deps.py             # Fail-closed JWT, RBAC, anti-IDOR, X-Device-Key dependencies
│       │   └── v1/                 # auth, drivers, vehicles, schedules, alerts, devices, snapshots, incidents, notifications
│       └── scripts/seed.py         # Seed tài khoản & thiết bị mẫu
├── edge_core/
│   ├── config/settings.py          # Biến môi trường Edge (không chứa thông tin DB)
│   ├── detection/                  # metrics, calibration, head_pose, mediapipe_tracker, analyzer
│   ├── alerts/                     # voice_engine (non-blocking), rest_stop_service, snapshot
│   ├── sync/                       # offline_outbox (SQLite WAL), api_client (REST-only)
│   ├── hud/renderer.py             # Night-mode HUD
│   └── main.py                     # EdgeRunner (< 215 dòng)
├── frontend/src/                   # React 18 + Vite + Tailwind CSS (Admin Desktop + Driver Mobile-first)
├── tests/
│   ├── unit/                       # Edge metrics, calibration, analyzer, SQLite Outbox
│   └── integration/                # FastAPI TestClient: Auth/RBAC/IDOR, QR CCCD/Schedules, Alerts/Devices
└── docs/                           # Tài liệu đầy đủ 10 Phase & AI Evidence
```

---

## 2. Quy tắc Phát triển Bắt buộc
1. **Không commit vào `main`:** Mọi task tách nhánh từ `develop`, tạo PR merge vào `develop`.
2. **Backend 3 lớp:** Router không chứa logic nghiệp vụ hay SQL phức tạp; Service dùng `joinedload` cho các truy vấn danh sách.
3. **Edge Decoupling:** `edge_core/` tuyệt đối không import `sqlalchemy` hay `backend/`; mọi giao tiếp đi qua `EdgeApiClient` + `X-Device-Key`.
4. **Fail-closed & Anti-IDOR:** Mọi endpoint `DRIVER` chỉ dùng `Depends(get_current_driver)`; mọi truy vấn ảnh đi qua `GET /api/v1/snapshots/{filename}`.
5. **Migration:** Khi sửa `backend/app/models/*.py`, bắt buộc tạo migration mới:
   ```powershell
   alembic -c backend/alembic.ini revision --autogenerate -m "describe_change"
   alembic -c backend/alembic.ini upgrade head
   ```
