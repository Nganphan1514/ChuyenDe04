"""Send one synthetic alert to a seeded demo backend and verify idempotency."""

import argparse
import os
from uuid import uuid4

import requests


def run_demo(base_url: str, device_code: str, device_key: str) -> str:
    endpoint = f"{base_url.rstrip('/')}/api/v1/internal/alerts"
    event_id = str(uuid4())
    data = {
        "event_id": event_id,
        "alert_type": "DROWSY",
        "severity": "CRITICAL",
        "ear_value": 0.13,
        "perclos_value": 0.35,
    }
    headers = {"X-Device-Code": device_code, "X-Device-Key": device_key}
    first_response = requests.post(endpoint, data=data, headers=headers, timeout=5)
    first_response.raise_for_status()
    first = first_response.json()
    retry_response = requests.post(endpoint, data=data, headers=headers, timeout=5)
    retry_response.raise_for_status()
    retry = retry_response.json()

    alert = first.get("alert") or {}
    replayed_alert = retry.get("alert") or {}
    if (
        first_response.status_code != 201 or first.get("idempotent_hit") is not False
        or alert.get("event_id") != event_id or alert.get("id") is None
        or retry_response.status_code != 200 or retry.get("idempotent_hit") is not True
        or replayed_alert.get("id") != alert["id"]
    ):
        raise RuntimeError(f"Unexpected ingest/retry result (HTTP {first_response.status_code}/{retry_response.status_code})")
    return f"Simulated alert {event_id}: HTTP 201 created, HTTP 200 on retry, one alert ID"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-url", default="http://127.0.0.1:8000", help="Demo backend root URL, without /api/v1")
    parser.add_argument("--device-code", default=os.environ.get("EDGE_DEVICE_CODE", "CAM-01"))
    args = parser.parse_args()
    key = os.environ.get("EDGE_DEVICE_KEY", "sa_dev_demo_key_cam01")
    try:
        print(run_demo(args.base_url, args.device_code, key))
    except (requests.RequestException, RuntimeError) as error:
        parser.exit(1, f"Demo failed: {error}\n")
