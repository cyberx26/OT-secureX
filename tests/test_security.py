import os
import tempfile
import unittest

from backend.config import AUTH_PASSWORD, AUTH_USERNAME, CORS_ORIGINS, DEBUG_MODE, SERVER_HOST
from backend.server import server
from ips_engine.prevention import PreventionEngine


class SecurityDefaultsTests(unittest.TestCase):
    def setUp(self):
        self.client = server.test_client()

    def test_server_uses_safe_local_defaults(self):
        self.assertFalse(DEBUG_MODE)
        self.assertEqual(SERVER_HOST, "127.0.0.1")
        self.assertEqual(CORS_ORIGINS, ["http://127.0.0.1:5000"])

    def test_health_is_public_but_api_requires_login(self):
        health = self.client.get("/health")
        self.assertEqual(health.status_code, 200)
        self.assertIn("Content-Security-Policy", health.headers)
        health.close()
        response = self.client.get("/alerts")
        self.assertEqual(response.status_code, 401)

    def test_login_sets_authenticated_session(self):
        rejected = self.client.post(
            "/auth/login",
            json={"username": AUTH_USERNAME, "password": "wrong"},
        )
        self.assertEqual(rejected.status_code, 401)

        accepted = self.client.post(
            "/auth/login",
            json={"username": AUTH_USERNAME, "password": AUTH_PASSWORD},
        )
        self.assertEqual(accepted.status_code, 200)
        self.assertIn("HttpOnly", accepted.headers["Set-Cookie"])
        self.assertIn("SameSite=Lax", accepted.headers["Set-Cookie"])
        self.assertEqual(self.client.get("/alerts").status_code, 200)

    def test_cross_origin_is_not_allowed(self):
        response = self.client.get(
            "/health", headers={"Origin": "https://attacker.example"}
        )
        self.assertNotIn("Access-Control-Allow-Origin", response.headers)

    def test_automatic_blocking_is_rejected(self):
        self.client.post(
            "/auth/login",
            json={"username": AUTH_USERNAME, "password": AUTH_PASSWORD},
        )
        rejected = self.client.post("/alerts/mode", json={"auto": True})
        accepted = self.client.post("/alerts/mode", json={"auto": False})
        self.assertEqual(rejected.status_code, 400)
        self.assertEqual(accepted.status_code, 200)

    def test_high_severity_action_only_raises_an_alert(self):
        with tempfile.TemporaryDirectory() as directory:
            engine = PreventionEngine(os.path.join(directory, "blocked.json"))
            action = engine.take_action(
                "192.0.2.10",
                {"is_anomaly": True, "risk_score": 90},
                {"severity": "critical", "attack_type": "test"},
            )
            self.assertEqual(action["action"], "ALERT")
            self.assertFalse(engine.is_blocked("192.0.2.10"))
            self.assertFalse(engine.auto_mode)


if __name__ == "__main__":
    unittest.main()
