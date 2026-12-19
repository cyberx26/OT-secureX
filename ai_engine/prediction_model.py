# ai_engine/prediction_model.py
# Attack Prediction Engine - Predicts future attacks

import pandas as pd
import numpy as np
from collections import deque
from datetime import datetime

class PredictionModel:
    def __init__(self, window_size=10):
        # Sliding window to track recent traffic
        self.window_size = window_size
        self.traffic_window = deque(maxlen=window_size)
        self.alert_window = deque(maxlen=window_size)
        self.prediction_history = []

        # Thresholds for prediction
        self.THRESHOLDS = {
            "avg_request_count": 200,    # avg requests in window
            "avg_login_attempts": 5,     # avg login fails in window
            "alert_rate": 0.5,           # 50% of window = alerts
            "entropy_spike": 6.0,        # high entropy = malware
            "packet_size_drop": 150,     # small packets = DDoS
        }

    def add_traffic(self, traffic_data: dict, is_alert: bool):
        """
        Add new traffic reading to sliding window
        Call this every time new traffic comes in
        """
        self.traffic_window.append({
            "timestamp": datetime.now().isoformat(),
            "request_count": traffic_data.get("request_count", 0),
            "login_attempts": traffic_data.get("login_attempts", 0),
            "packet_size": traffic_data.get("packet_size", 500),
            "file_entropy": traffic_data.get("file_entropy", 2.0),
        })
        self.alert_window.append(1 if is_alert else 0)

    def predict(self, traffic_data: dict = None):
        """
        Predict if an attack is likely soon
        Returns prediction with reason
        """
        if traffic_data:
            is_alert = False
            self.add_traffic(traffic_data, is_alert)

        # Need enough data in window
        if len(self.traffic_window) < 3:
            return {
                "attack_predicted": False,
                "confidence": 0,
                "risk_level": "low",
                "reasons": ["Not enough data yet"],
                "recommendation": "Keep monitoring",
                "metrics": {
                    "avg_requests": 0,
                    "avg_login_attempts": 0,
                    "avg_packet_size": 0,
                    "avg_entropy": 0,
                    "alert_rate_percent": 0
                },
                "timestamp": datetime.now().isoformat()
            }

        # Convert window to DataFrame
        df = pd.DataFrame(list(self.traffic_window))

        # Calculate metrics
        avg_requests = df["request_count"].mean()
        avg_logins = df["login_attempts"].mean()
        avg_packet = df["packet_size"].mean()
        avg_entropy = df["file_entropy"].mean()
        alert_rate = sum(self.alert_window) / len(self.alert_window)

        # Check each threat indicator
        reasons = []
        score = 0

        if avg_requests > self.THRESHOLDS["avg_request_count"]:
            reasons.append(
                f"🔴 High traffic spike detected "
                f"(avg: {avg_requests:.0f} requests)"
            )
            score += 30

        if avg_logins > self.THRESHOLDS["avg_login_attempts"]:
            reasons.append(
                f"🔴 Multiple login failures "
                f"(avg: {avg_logins:.1f} attempts)"
            )
            score += 25

        if alert_rate > self.THRESHOLDS["alert_rate"]:
            reasons.append(
                f"🔴 High alert rate in recent traffic "
                f"({alert_rate*100:.0f}% flagged)"
            )
            score += 25

        if avg_entropy > self.THRESHOLDS["entropy_spike"]:
            reasons.append(
                f"🔴 Suspicious file entropy spike "
                f"(avg: {avg_entropy:.2f})"
            )
            score += 10

        if avg_packet < self.THRESHOLDS["packet_size_drop"]:
            reasons.append(
                f"🔴 Unusually small packet sizes "
                f"(avg: {avg_packet:.0f} bytes)"
            )
            score += 10

        # Determine risk level
        if score >= 60:
            risk_level = "critical"
            recommendation = "🚨 Immediate action required! Isolate affected devices."
        elif score >= 40:
            risk_level = "high"
            recommendation = "⚠️ Block suspicious IPs and increase monitoring."
        elif score >= 20:
            risk_level = "medium"
            recommendation = "👀 Monitor closely, prepare for incident response."
        else:
            risk_level = "low"
            recommendation = "✅ System looks normal. Continue monitoring."
            reasons = ["✅ No significant threat indicators detected"]

        attack_predicted = score >= 40

        result = {
            "attack_predicted": attack_predicted,
            "confidence": min(score, 100),
            "risk_level": risk_level,
            "reasons": reasons,
            "recommendation": recommendation,
            "metrics": {
                "avg_requests": round(avg_requests, 2),
                "avg_login_attempts": round(avg_logins, 2),
                "avg_packet_size": round(avg_packet, 2),
                "avg_entropy": round(avg_entropy, 2),
                "alert_rate_percent": round(alert_rate * 100, 2)
            },
            "timestamp": datetime.now().isoformat()
        }

        # Store in history
        self.prediction_history.append(result)

        return result

    def get_history(self, last_n=5):
        """Return last N predictions"""
        return self.prediction_history[-last_n:]

    def reset_window(self):
        """Clear the sliding window"""
        self.traffic_window.clear()
        self.alert_window.clear()
        print("🔄 Prediction window reset")