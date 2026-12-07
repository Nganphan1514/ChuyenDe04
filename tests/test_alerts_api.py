"""Baseline health check test aligned with the Clean Modular Monolith backend.app.main."""
import unittest

from fastapi.testclient import TestClient

from backend.app.main import app


class BackendHealthSmokeTest(unittest.TestCase):
    def test_health_endpoint_returns_200(self):
        with TestClient(app) as client:
            response = client.get("/api/v1/health")
            self.assertEqual(response.status_code, 200)
            body = response.json()
            self.assertEqual(body["service"], "sleepalert-api")
            self.assertIn(body["status"], ("ok", "degraded"))


if __name__ == "__main__":
    unittest.main()
