"""Persistent SQLite Offline Outbox guaranteeing zero event loss during 4G/network outages."""
from dataclasses import dataclass
from datetime import datetime, timezone
import json
from pathlib import Path
import sqlite3
import threading
from typing import Any, Dict, List, Optional
import uuid


@dataclass
class OutboxItem:
    id: int
    event_id: str
    payload: Dict[str, Any]
    snapshot_path: Optional[str]
    status: str
    retry_count: int
    last_error: Optional[str]


class OfflineOutbox:
    """Thread-safe SQLite outbox with idempotent event_id, retries, and DEAD_LETTER state."""

    def __init__(self, db_path: str = "storage/edge_outbox.sqlite3", max_retries: int = 5) -> None:
        self.db_path = db_path
        self.max_retries = max_retries
        self._lock = threading.Lock()
        if db_path != ":memory:":
            Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        self._conn = sqlite3.connect(db_path, check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self._init_schema()

    def _init_schema(self) -> None:
        with self._lock:
            if self.db_path != ":memory:":
                self._conn.execute("PRAGMA journal_mode=WAL")
                self._conn.execute("PRAGMA busy_timeout=5000")
            self._conn.execute(
                """
                CREATE TABLE IF NOT EXISTS outbox_events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    event_id TEXT UNIQUE NOT NULL,
                    payload_json TEXT NOT NULL,
                    snapshot_path TEXT,
                    status TEXT NOT NULL DEFAULT 'PENDING',
                    retry_count INTEGER NOT NULL DEFAULT 0,
                    last_error TEXT,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
                """
            )
            self._conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_outbox_status ON outbox_events(status, id)"
            )
            self._conn.commit()

    def enqueue(
        self,
        payload: Dict[str, Any],
        snapshot_path: Optional[str] = None,
        event_id: Optional[str] = None,
    ) -> str:
        """Persist a new event idempotently. Duplicate event_id is ignored safely."""
        eid = (event_id or str(uuid.uuid4())).strip()
        now = datetime.now(timezone.utc).isoformat()
        payload_copy = dict(payload)
        payload_copy["event_id"] = eid
        with self._lock:
            self._conn.execute(
                """
                INSERT OR IGNORE INTO outbox_events
                    (event_id, payload_json, snapshot_path, status, retry_count, created_at, updated_at)
                VALUES (?, ?, ?, 'PENDING', 0, ?, ?)
                """,
                (eid, json.dumps(payload_copy, default=str), snapshot_path, now, now),
            )
            self._conn.commit()
        return eid

    def fetch_pending(self, limit: int = 20) -> List[OutboxItem]:
        with self._lock:
            rows = self._conn.execute(
                """
                SELECT id, event_id, payload_json, snapshot_path, status, retry_count, last_error
                FROM outbox_events
                WHERE status = 'PENDING'
                ORDER BY id ASC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()
        return [
            OutboxItem(
                id=row["id"],
                event_id=row["event_id"],
                payload=json.loads(row["payload_json"]),
                snapshot_path=row["snapshot_path"],
                status=row["status"],
                retry_count=row["retry_count"],
                last_error=row["last_error"],
            )
            for row in rows
        ]

    def mark_sent(self, event_id: str) -> None:
        now = datetime.now(timezone.utc).isoformat()
        with self._lock:
            self._conn.execute(
                "UPDATE outbox_events SET status = 'SENT', updated_at = ? WHERE event_id = ?",
                (now, event_id),
            )
            self._conn.commit()

    def mark_failed(self, event_id: str, error_message: str) -> str:
        """Increment retry_count; transition to DEAD_LETTER once max_retries is reached."""
        now = datetime.now(timezone.utc).isoformat()
        with self._lock:
            row = self._conn.execute(
                "SELECT retry_count FROM outbox_events WHERE event_id = ?", (event_id,)
            ).fetchone()
            if row is None:
                return "MISSING"
            new_retries = int(row["retry_count"]) + 1
            new_status = "DEAD_LETTER" if new_retries >= self.max_retries else "PENDING"
            self._conn.execute(
                """
                UPDATE outbox_events
                SET retry_count = ?, status = ?, last_error = ?, updated_at = ?
                WHERE event_id = ?
                """,
                (new_retries, new_status, error_message[:500], now, event_id),
            )
            self._conn.commit()
        return new_status

    def count_by_status(self, status: str = "PENDING") -> int:
        with self._lock:
            row = self._conn.execute(
                "SELECT COUNT(*) AS cnt FROM outbox_events WHERE status = ?", (status,)
            ).fetchone()
        return int(row["cnt"]) if row else 0

    def close(self) -> None:
        with self._lock:
            self._conn.close()
