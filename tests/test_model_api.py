import os
import tempfile
import unittest

from backend.config import AUTH_PASSWORD, AUTH_USERNAME, MODELS_DIR
from backend.server import server
from backend.services import alert_manager, prevention
from backend.routes.predict import prediction_model

MODEL_ARTIFACTS = (
    "ids_model.pkl",
    "ids_scaler.pkl",
    "malware_model.pkl",
    "malware_scaler.pkl",
)


@unittest.skipUnless(
    all(os.path.exists(os.path.join(MODELS_DIR, name)) for name in MODEL_ARTIFACTS),
    "Model artifacts are created automatically when the app is first launched",
)
class AuthenticatedModelApiTests(unittest.TestCase):
    def setUp(self):
        self.client = server.test_client()
        login = self.client.post(
            "/auth/login",
            json={"username": AUTH_USERNAME, "password": AUTH_PASSWORD},
        )
        self.assertEqual(login.status_code, 200)

        self.temp_directory = tempfile.TemporaryDirectory()
        self.original_alerts_file = alert_manager.alerts_file
        self.original_alerts = alert_manager.alerts
        self.original_stats = alert_manager.stats
        self.original_blocked_file = prevention.blocked_ips_file
        self.original_blocked_ips = prevention.blocked_ips
        self.original_action_log = prevention.action_log
        alert_manager.alerts_file = os.path.join(self.temp_directory.name, "alerts.json")
        alert_manager.alerts = []
        alert_manager.stats = {
            "total": 0, "critical": 0, "high": 0, "medium": 0,
            "low": 0, "resolved": 0,
        }
        prevention.blocked_ips_file = os.path.join(self.temp_directory.name, "blocked.json")
        prevention.blocked_ips = {}
        prevention.action_log = []
        prediction_model.reset_window()

    def tearDown(self):
        alert_manager.alerts_file = self.original_alerts_file
        alert_manager.alerts = self.original_alerts
        alert_manager.stats = self.original_stats
        prevention.blocked_ips_file = self.original_blocked_file
        prevention.blocked_ips = self.original_blocked_ips
        prevention.action_log = self.original_action_log
        prediction_model.reset_window()
        self.temp_directory.cleanup()

    def test_dashboard_and_feature_apis(self):
        dashboard = self.client.get("/")
        self.assertEqual(dashboard.status_code, 200)
        dashboard.close()
        asset = self.client.get("/dashboard/js/api.js")
        self.assertEqual(asset.status_code, 200)
        asset.close()

        detection = self.client.post("/detect", json={
            "ip_address": "192.168.1.10",
            "request_count": 24,
            "packet_size": 512,
            "login_attempts": 0,
            "file_entropy": 2.4,
            "duration_sec": 12,
            "protocol": "TCP",
        })
        self.assertEqual(detection.status_code, 200)
        self.assertIn("detection", detection.get_json())
        self.assertIn("explanation", detection.get_json())
        self.assertNotEqual(detection.get_json()["action"]["taken"], "BLOCK")

        prediction = self.client.post("/predict", json={
            "request_count": 24,
            "packet_size": 512,
            "login_attempts": 0,
            "file_entropy": 2.4,
            "is_alert": False,
        })
        self.assertEqual(prediction.status_code, 200)
        self.assertIn("risk_level", prediction.get_json())

        malware = self.client.post("/malware", json={
            "file_name": "sample.exe",
            "file_size_kb": 450,
            "entropy": 3.2,
            "has_base64": 0,
            "num_imports": 10,
            "num_sections": 4,
            "is_packed": 0,
            "has_suspicious_strings": 0,
        })
        self.assertEqual(malware.status_code, 200)
        self.assertIn("detection", malware.get_json())

        devices = self.client.get("/devices")
        self.assertEqual(devices.status_code, 200)
        self.assertGreater(devices.get_json()["total"], 0)

    def test_api_rejects_malformed_features_without_server_error(self):
        detection = self.client.post("/detect", json={
            "ip_address": "not-an-ip",
            "request_count": "not-a-number",
        })
        malware = self.client.post("/malware", json={
            "file_name": "sample.exe",
            "entropy": 90,
        })
        alerts = self.client.get("/alerts?limit=1000")
        self.assertEqual(detection.status_code, 400)
        self.assertEqual(malware.status_code, 400)
        self.assertEqual(alerts.status_code, 400)


if __name__ == "__main__":
    unittest.main()
