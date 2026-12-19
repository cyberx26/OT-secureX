# ips_engine/prevention.py
# Prevention Engine - Blocks IPs and takes automatic action

import json
import os
from datetime import datetime

BLOCKED_IPS_FILE = "ips_engine/blocked_ips.json"

class PreventionEngine:
    def __init__(self):
        self.blocked_ips = {}
        self.action_log = []
        self.auto_mode = True   # True = auto block, False = manual
        self._load_blocked_ips()

    # ─────────────────────────────────────────
    # LOAD blocked IPs from file
    # ─────────────────────────────────────────
    def _load_blocked_ips(self):
        """Load previously blocked IPs from disk"""
        if os.path.exists(BLOCKED_IPS_FILE):
            with open(BLOCKED_IPS_FILE, "r") as f:
                data = json.load(f)
                self.blocked_ips = data.get("blocked_ips", {})
            print(f"📂 Loaded {len(self.blocked_ips)} blocked IPs")
        else:
            self.blocked_ips = {}
            self._save_blocked_ips()

    # ─────────────────────────────────────────
    # SAVE blocked IPs to file
    # ─────────────────────────────────────────
    def _save_blocked_ips(self):
        """Save blocked IPs to disk"""
        os.makedirs("ips_engine", exist_ok=True)
        with open(BLOCKED_IPS_FILE, "w") as f:
            json.dump({
                "blocked_ips": self.blocked_ips,
                "last_updated": datetime.now().isoformat()
            }, f, indent=2)

    # ─────────────────────────────────────────
    # MAIN: Take action based on threat
    # ─────────────────────────────────────────
    def take_action(self, ip_address: str,
                    threat_result: dict,
                    explanation: dict) -> dict:
        """
        Main prevention function
        Decides what action to take based on threat level
        """
        severity = explanation.get("severity", "low")
        risk_score = threat_result.get("risk_score", 0)
        attack_type = explanation.get("attack_type", "Unknown")
        is_anomaly = threat_result.get("is_anomaly", False)

        # Check if already blocked
        if self.is_blocked(ip_address):
            return {
                "action": "ALREADY_BLOCKED",
                "ip_address": ip_address,
                "message": f"IP {ip_address} is already blocked",
                "timestamp": datetime.now().isoformat()
            }

        # ── Decide action based on severity ──
        if not is_anomaly:
            action = "ALLOW"
            message = f"✅ Traffic allowed — no threat detected"

        elif severity == "critical" and self.auto_mode:
            action = "BLOCK"
            self._block_ip(ip_address, attack_type, risk_score)
            message = f"🛑 IP {ip_address} AUTO-BLOCKED — {attack_type}"

        elif severity == "high" and self.auto_mode:
            action = "BLOCK"
            self._block_ip(ip_address, attack_type, risk_score)
            message = f"🛑 IP {ip_address} AUTO-BLOCKED — {attack_type}"

        elif severity == "medium":
            action = "ALERT"
            message = f"⚠️ Alert raised for {ip_address} — monitoring"

        else:
            action = "MONITOR"
            message = f"👀 Low risk traffic from {ip_address} — monitoring"

        # ── Build action result ───────────────
        result = {
            "action": action,
            "ip_address": ip_address,
            "attack_type": attack_type,
            "severity": severity,
            "risk_score": risk_score,
            "message": message,
            "auto_mode": self.auto_mode,
            "timestamp": datetime.now().isoformat()
        }

        # ── Log the action ────────────────────
        self.action_log.append(result)

        return result

    # ─────────────────────────────────────────
    # BLOCK an IP
    # ─────────────────────────────────────────
    def _block_ip(self, ip_address: str,
                  reason: str, risk_score: int):
        """Add IP to blocked list"""
        self.blocked_ips[ip_address] = {
            "ip_address": ip_address,
            "reason": reason,
            "risk_score": risk_score,
            "blocked_at": datetime.now().isoformat(),
            "status": "blocked"
        }
        self._save_blocked_ips()
        print(f"🛑 BLOCKED: {ip_address} | Reason: {reason}")

    # ─────────────────────────────────────────
    # UNBLOCK an IP
    # ─────────────────────────────────────────
    def unblock_ip(self, ip_address: str) -> dict:
        """Remove IP from blocked list"""
        if ip_address in self.blocked_ips:
            del self.blocked_ips[ip_address]
            self._save_blocked_ips()
            return {
                "success": True,
                "message": f"✅ IP {ip_address} unblocked successfully"
            }
        return {
            "success": False,
            "message": f"❌ IP {ip_address} was not in blocked list"
        }

    # ─────────────────────────────────────────
    # CHECK if IP is blocked
    # ─────────────────────────────────────────
    def is_blocked(self, ip_address: str) -> bool:
        """Check if an IP is currently blocked"""
        return ip_address in self.blocked_ips

    # ─────────────────────────────────────────
    # GET all blocked IPs
    # ─────────────────────────────────────────
    def get_blocked_ips(self) -> list:
        """Return list of all blocked IPs"""
        return list(self.blocked_ips.values())

    # ─────────────────────────────────────────
    # GET action log
    # ─────────────────────────────────────────
    def get_action_log(self, last_n=20) -> list:
        """Return last N actions taken"""
        return self.action_log[-last_n:]

    # ─────────────────────────────────────────
    # TOGGLE auto/manual mode
    # ─────────────────────────────────────────
    def set_mode(self, auto: bool) -> dict:
        """Switch between auto and manual prevention mode"""
        self.auto_mode = auto
        mode = "AUTO" if auto else "MANUAL"
        print(f"🔄 Prevention mode set to: {mode}")
        return {
            "success": True,
            "mode": mode,
            "message": f"Prevention engine set to {mode} mode"
        }

    # ─────────────────────────────────────────
    # GET stats
    # ─────────────────────────────────────────
    def get_stats(self) -> dict:
        """Return prevention engine statistics"""
        actions = self.action_log
        return {
            "total_actions": len(actions),
            "total_blocked": len(self.blocked_ips),
            "auto_blocks": len([
                a for a in actions if a["action"] == "BLOCK"
            ]),
            "alerts_raised": len([
                a for a in actions if a["action"] == "ALERT"
            ]),
            "allowed": len([
                a for a in actions if a["action"] == "ALLOW"
            ]),
            "mode": "AUTO" if self.auto_mode else "MANUAL"
        }