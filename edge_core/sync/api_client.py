"""Decoupled REST API client for Edge Camera Unit (authenticates via X-Device-Key)."""
from pathlib import Path
from typing import Any, Dict, Optional, Tuple

import requests


class EdgeApiClient:
    """Strictly communicates with FastAPI Backend over HTTP/HTTPS REST API."""

    def __init__(self, base_url: str, device_code: str, device_key: str, timeout: float = 5.0) -> None:
        self.base_url = base_url.rstrip("/")
        self.device_code = device_code
        self.device_key = device_key
        self.timeout = timeout

    def _headers(self) -> Dict[str, str]:
        return {
            "X-Device-Key": self.device_key,
            "X-Device-Code": self.device_code,
        }

    def send_alert(self, payload: Dict[str, Any], snapshot_path: Optional[str] = None) -> Tuple[bool, str]:
        """POST /internal/alerts with multipart form + optional JPEG snapshot."""
        url = f"{self.base_url}/internal/alerts"
        form_data = {k: str(v) for k, v in payload.items() if v is not None}
        files = None
        file_handle = None
        try:
            if snapshot_path and Path(snapshot_path).is_file():
                file_handle = open(snapshot_path, "rb")
                files = {"snapshot": (Path(snapshot_path).name, file_handle, "image/jpeg")}
            resp = requests.post(
                url,
                headers=self._headers(),
                data=form_data,
                files=files,
                timeout=self.timeout,
            )
            if resp.status_code in (200, 201):
                return True, f"HTTP {resp.status_code}"
            return False, f"HTTP {resp.status_code}: {resp.text[:200]}"
        except Exception as exc:
            return False, str(exc)
        finally:
            if file_handle is not None:
                file_handle.close()

    def send_heartbeat(self, fps: float, outbox_pending: int, camera_ok: bool = True) -> bool:
        """POST /internal/heartbeat every 20 seconds."""
        url = f"{self.base_url}/internal/heartbeat"
        body = {
            "device_code": self.device_code,
            "fps": round(float(fps), 2),
            "outbox_pending": int(outbox_pending),
            "camera_ok": bool(camera_ok),
        }
        try:
            resp = requests.post(url, headers=self._headers(), json=body, timeout=self.timeout)
            return resp.status_code == 200
        except Exception:
            return False
