import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from backend import app as alerts_api


class AlertsApiTests(unittest.TestCase):
    def setUp(self):
        self.enterContext(patch.object(alerts_api, "alert_store", alerts_api.InMemoryAlertStore()))
        self.client = self.enterContext(TestClient(alerts_api.app))
        self.payload = {
            "vehicle_id": "DEMO-01",
            "event_type": "DROWSINESS_CRITICAL",
            "ear_value": 0.14,
            "perclos_value": 0.25,
            "pitch_angle": -24.5,
            "timestamp": "2026-12-07T06:00:00Z",
        }

    def test_health_check(self):
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "healthy"})

    def test_post_alert_then_get_same_payload(self):
        response = self.client.post("/api/v1/alerts", json=self.payload)
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["event_id"], "EVT-00001")
        self.assertEqual(response.json()["status"], "success")

        response = self.client.get("/api/v1/alerts")
        self.assertEqual(response.status_code, 200)
        saved_alerts = response.json()
        self.assertEqual(len(saved_alerts), 1)
        for field, value in self.payload.items():
            self.assertEqual(saved_alerts[0][field], value)

    def test_missing_vehicle_id_is_rejected_without_saving(self):
        del self.payload["vehicle_id"]
        response = self.client.post("/api/v1/alerts", json=self.payload)
        self.assertEqual(response.status_code, 422)
        self.assertTrue(
            any(error["loc"] == ["body", "vehicle_id"] for error in response.json()["detail"])
        )
        self.assertEqual(self.client.get("/api/v1/alerts").json(), [])

    def test_limit_returns_the_most_recent_alerts_in_insertion_order(self):
        for vehicle_id in ("DEMO-01", "DEMO-02", "DEMO-03"):
            response = self.client.post("/api/v1/alerts", json={**self.payload, "vehicle_id": vehicle_id})
            self.assertEqual(response.status_code, 201)

        response = self.client.get("/api/v1/alerts", params={"limit": 2})
        self.assertEqual(response.status_code, 200)
        self.assertEqual([event["vehicle_id"] for event in response.json()], ["DEMO-02", "DEMO-03"])

    def test_nonpositive_limits_are_rejected(self):
        response = self.client.post("/api/v1/alerts", json=self.payload)
        self.assertEqual(response.status_code, 201)
        for limit in (0, -1):
            with self.subTest(limit=limit):
                response = self.client.get("/api/v1/alerts", params={"limit": limit})
                self.assertEqual(response.status_code, 422)
