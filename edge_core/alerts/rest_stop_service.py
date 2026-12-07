"""Asynchronous location-aware rest-stop recommendation with 10-minute cache & offline fallback."""
from dataclasses import dataclass
import math
import threading
import time
from typing import Callable, List, Optional, Tuple

import requests


@dataclass(frozen=True)
class RestStop:
    name: str
    distance_km: float
    highway: str = "QL1A"


# Offline fallback Vietnamese highway rest stops (used when 4G/GPS is unavailable)
OFFLINE_FALLBACK_STOPS: List[Tuple[str, float, float, str]] = [
    ("Trạm dừng chân Hải Vân", 16.1860, 108.1330, "QL1A - Đà Nẵng"),
    ("Trạm dừng chân Cao tốc Đà Nẵng - Quảng Ngãi", 15.8800, 108.2300, "CT01"),
    ("Trạm dừng chân Mai Linh", 16.0544, 108.2022, "QL1A"),
    ("Trạm dừng chân Phú Bài", 16.4015, 107.7026, "QL1A - Huế"),
]


def _haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6371.0
    d_lat = math.radians(lat2 - lat1)
    d_lon = math.radians(lon2 - lon1)
    a = (
        math.sin(d_lat / 2.0) ** 2
        + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(d_lon / 2.0) ** 2
    )
    return 2.0 * r * math.asin(min(1.0, math.sqrt(a)))


class RestStopService:
    """Query nearest rest stop asynchronously with 10-minute TTL cache and offline fallback."""

    def __init__(self, cache_ttl_seconds: float = 600.0) -> None:
        self._cache_ttl = cache_ttl_seconds
        self._cached_stop: Optional[RestStop] = None
        self._cached_at: float = 0.0
        self._lock = threading.Lock()

    def find_nearest_offline(self, lat: float = 16.0544, lon: float = 108.2022) -> RestStop:
        best_name, best_dist, best_hw = OFFLINE_FALLBACK_STOPS[0][0], 9999.0, OFFLINE_FALLBACK_STOPS[0][3]
        for name, slat, slon, hw in OFFLINE_FALLBACK_STOPS:
            dist = _haversine_km(lat, lon, slat, slon)
            if dist < best_dist:
                best_name, best_dist, best_hw = name, dist, hw
        return RestStop(name=best_name, distance_km=round(max(0.5, best_dist), 1), highway=best_hw)

    def find_nearest(self, lat: float = 16.0544, lon: float = 108.2022, allow_network: bool = True) -> RestStop:
        now = time.monotonic()
        with self._lock:
            if self._cached_stop is not None and (now - self._cached_at) < self._cache_ttl:
                return self._cached_stop

        stop: Optional[RestStop] = None
        if allow_network:
            try:
                resp = requests.get(
                    "https://nominatim.openstreetmap.org/search",
                    params={"q": "trạm dừng nghỉ", "format": "json", "limit": 1},
                    headers={"User-Agent": "SleepAlertEdge/1.0"},
                    timeout=3.0,
                )
                if resp.status_code == 200 and resp.json():
                    item = resp.json()[0]
                    dist = _haversine_km(lat, lon, float(item["lat"]), float(item["lon"]))
                    if dist <= 50.0:
                        stop = RestStop(name=item.get("display_name", "Trạm dừng nghỉ gần nhất").split(",")[0], distance_km=round(max(0.5, dist), 1))
            except Exception:
                stop = None

        if stop is None:
            stop = self.find_nearest_offline(lat, lon)

        with self._lock:
            self._cached_stop = stop
            self._cached_at = now
        return stop

    def find_nearest_async(
        self,
        callback: Callable[[RestStop], None],
        lat: float = 16.0544,
        lon: float = 108.2022,
    ) -> None:
        """Run lookup on a daemon thread so the camera loop never blocks."""

        def _worker() -> None:
            stop = self.find_nearest(lat=lat, lon=lon, allow_network=True)
            callback(stop)

        threading.Thread(target=_worker, name="RestStopLookup", daemon=True).start()
