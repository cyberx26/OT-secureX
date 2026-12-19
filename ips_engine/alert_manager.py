# ips_engine/alert_manager.py
# Alert Manager - Creates, stores and retrieves all alerts

import json
import os
import uuid
from datetime import datetime

PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ALERTS_FILE = os.path.join(PROJECT_DIR, "ips_engine", "alerts.json")

class AlertManager:
    def __init__(self, alerts_file=ALERTS_FILE):
        self.alerts_file = alerts_file
        self.alerts = []
        self.stats = {
            "total": 0,
            "critical": 0,
            "high": 0,
            "medium": 0,
            "low": 0,
            "resolved": 0
        }
        self._load_alerts()

    # ─────────────────────────────────────────
    # LOAD alerts from file
    # ─────────────────────────────────────────
    def _load_alerts(self):
        """Load existing alerts from disk"""
        if os.path.exists(self.alerts_file):
            with open(self.alerts_file, "r") as f:
                data = json.load(f)
                self.alerts = data.get("alerts", [])
                self.stats = data.get("stats", self.stats)
            print(f"📂 Loaded {len(self.alerts)} existing alerts")
        else:
            self.alerts = []
            self._save_alerts()

    # ─────────────────────────────────────────
    # SAVE alerts to file
    # ─────────────────────────────────────────
    def _save_alerts(self):
        """Save all alerts to disk"""
        os.makedirs(os.path.dirname(self.alerts_file), exist_ok=True)
        with open(self.alerts_file, "w") as f:
            json.dump({
                "alerts": self.alerts,
                "stats": self.stats,
                "last_updated": datetime.now().isoformat()
            }, f, indent=2)

    # ─────────────────────────────────────────
    # CREATE a new alert
    # ─────────────────────────────────────────
    def create_alert(self,
                     ip_address: str,
                     attack_type: str,
                     severity: str,
                     risk_score: int,
                     reasons: list,
                     action_taken: str,
                     summary: str) -> dict:
        """Create and store a new alert"""

        alert = {
            "alert_id": str(uuid.uuid4())[:8].upper(),
            "ip_address": ip_address,
            "attack_type": attack_type,
            "severity": severity,
            "risk_score": risk_score,
            "reasons": reasons,
            "action_taken": action_taken,
            "summary": summary,
            "status": "active",
            "timestamp": datetime.now().isoformat(),
            "resolved_at": None
        }

        # Add to list
        self.alerts.insert(0, alert)   # newest first

        # Update stats
        self.stats["total"] += 1
        if severity in self.stats:
            self.stats[severity] += 1

        # Keep only last 100 alerts in memory
        if len(self.alerts) > 100:
            self.alerts = self.alerts[:100]

        # Save to disk
        self._save_alerts()

        print(f"🚨 Alert created: [{alert['alert_id']}] "
              f"{attack_type} from {ip_address} "
              f"— {severity.upper()}")

        return alert

    # ─────────────────────────────────────────
    # GET all alerts
    # ─────────────────────────────────────────
    def get_alerts(self,
                   severity=None,
                   status=None,
                   last_n=20) -> list:
        """
        Return alerts with optional filters
        severity: critical/high/medium/low
        status: active/resolved
        """
        filtered = self.alerts

        if severity:
            filtered = [
                a for a in filtered
                if a["severity"] == severity
            ]

        if status:
            filtered = [
                a for a in filtered
                if a["status"] == status
            ]

        return filtered[:last_n]

    # ─────────────────────────────────────────
    # RESOLVE an alert
    # ─────────────────────────────────────────
    def resolve_alert(self, alert_id: str) -> dict:
        """Mark an alert as resolved"""
        for alert in self.alerts:
            if alert["alert_id"] == alert_id:
                alert["status"] = "resolved"
                alert["resolved_at"] = datetime.now().isoformat()
                self.stats["resolved"] += 1
                self._save_alerts()
                return {
                    "success": True,
                    "message": f"✅ Alert {alert_id} resolved"
                }
        return {
            "success": False,
            "message": f"❌ Alert {alert_id} not found"
        }

    # ─────────────────────────────────────────
    # GET stats
    # ─────────────────────────────────────────
    def get_stats(self) -> dict:
        """Return alert statistics"""
        active = len([
            a for a in self.alerts
            if a["status"] == "active"
        ])
        return {
            "total_alerts": self.stats["total"],
            "active_alerts": active,
            "resolved_alerts": self.stats["resolved"],
            "by_severity": {
                "critical": self.stats["critical"],
                "high": self.stats["high"],
                "medium": self.stats["medium"],
                "low": self.stats["low"]
            }
        }

    # ─────────────────────────────────────────
    # GET recent alerts for dashboard
    # ─────────────────────────────────────────
    def get_recent(self, last_n=5) -> list:
        """Return last N alerts for dashboard feed"""
        return self.alerts[:last_n]

    # ─────────────────────────────────────────
    # CLEAR all alerts
    # ─────────────────────────────────────────
    def clear_all(self) -> dict:
        """Clear all alerts — use carefully!"""
        self.alerts = []
        self.stats = {
            "total": 0,
            "critical": 0,
            "high": 0,
            "medium": 0,
            "low": 0,
            "resolved": 0
        }
        self._save_alerts()
        return {
            "success": True,
            "message": "🗑️ All alerts cleared"
        }