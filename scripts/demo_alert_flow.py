import argparse
import json
from urllib.error import URLError
from urllib.request import Request, urlopen
from uuid import uuid4

from edge_core.detection import calculate_ear, calculate_perclos


def run_demo(base_url: str) -> str:
    endpoint = f"{base_url.rstrip('/')}/api/v1/alerts"
    eye = [(0, 0), (1, 0.28), (3, 0.28), (4, 0), (3, -0.28), (1, -0.28)]
    event = {
        "vehicle_id": f"DEMO-{uuid4().hex[:12]}",
        "event_type": "DROWSINESS_CRITICAL",
        "ear_value": calculate_ear(eye),
        "perclos_value": calculate_perclos([True] * 75 + [False] * 225),
        "pitch_angle": -24.5,
    }
    request = Request(
        endpoint,
        data=json.dumps(event).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urlopen(request, timeout=5) as response:
        if response.status != 201:
            raise RuntimeError(f"Expected HTTP 201, received {response.status}")
        created = json.load(response)

    with urlopen(endpoint, timeout=5) as response:
        alerts = json.load(response)

    saved = next((alert for alert in alerts if alert["vehicle_id"] == event["vehicle_id"]), None)
    if saved is None or any(saved.get(key) != value for key, value in event.items()):
        raise RuntimeError(f"Could not read back the alert for {event['vehicle_id']}")
    return f"POST 201 and GET verified {created['event_id']} for {event['vehicle_id']}"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Send one simulated SleepAlert event and read it back.")
    parser.add_argument("--base-url", default="http://127.0.0.1:8000")
    args = parser.parse_args()
    try:
        print(run_demo(args.base_url))
    except (URLError, RuntimeError) as error:
        parser.exit(1, f"Demo failed: {error}\n")
