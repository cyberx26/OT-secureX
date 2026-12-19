# iot_simulation/plc_controller.py
# Simulates a PLC Controller device sending data to backend

import requests
import random
import time
import os
from datetime import datetime

# ─────────────────────────────────────────
# PLC Configuration
# ─────────────────────────────────────────
PLC_CONFIG = {
    "device_id"  : "DEV_003",
    "name"       : "PLC Controller - Line 1",
    "ip_address" : "192.168.1.20",
    "protocol"   : "Modbus",
    "location"   : "Control Room - Line 1"
}

SERVER_URL = "http://127.0.0.1:5000"
_SESSION = None


def get_authenticated_session():
    global _SESSION
    if _SESSION is not None:
        return _SESSION

    password = os.environ.get("OT_SECUREX_PASSWORD")
    if not password:
        raise RuntimeError(
            "Set OT_SECUREX_PASSWORD to the dashboard password before running a simulator."
        )
    client = requests.Session()
    response = client.post(
        f"{SERVER_URL}/auth/login",
        json={
            "username": os.environ.get("OT_SECUREX_USERNAME", "admin"),
            "password": password
        },
        timeout=5
    )
    response.raise_for_status()
    _SESSION = client
    return _SESSION

# ─────────────────────────────────────────
# Attack scenarios for PLC
# ─────────────────────────────────────────
ATTACK_SCENARIOS = {
    "ddos": {
        "request_count" : random.randint(1000, 3000),
        "packet_size"   : random.randint(40, 80),
        "login_attempts": 0,
        "file_entropy"  : round(random.uniform(1.0, 3.0), 3),
        "duration_sec"  : random.randint(1, 3)
    },
    "brute_force": {
        "request_count" : random.randint(100, 300),
        "packet_size"   : random.randint(100, 300),
        "login_attempts": random.randint(20, 60),
        "file_entropy"  : round(random.uniform(2.0, 4.0), 3),
        "duration_sec"  : random.randint(30, 90)
    },
    "malware_upload": {
        "request_count" : random.randint(50, 150),
        "packet_size"   : random.randint(800, 1500),
        "login_attempts": random.randint(5, 15),
        "file_entropy"  : round(random.uniform(6.5, 8.0), 3),
        "duration_sec"  : random.randint(10, 30)
    }
}

# ─────────────────────────────────────────
# Generate PLC reading
# ─────────────────────────────────────────
def generate_reading(attack_type=None):
    """
    Generate a PLC network reading
    attack_type: None / ddos / brute_force / malware_upload
    """
    if attack_type is None:
        # Normal PLC traffic
        return {
            "ip_address"    : PLC_CONFIG["ip_address"],
            "request_count" : random.randint(5, 40),
            "packet_size"   : random.randint(300, 900),
            "login_attempts": random.randint(0, 1),
            "file_entropy"  : round(random.uniform(1.0, 3.5), 3),
            "duration_sec"  : random.randint(1, 20),
            "protocol"      : PLC_CONFIG["protocol"],
            "device_id"     : PLC_CONFIG["device_id"],
            "plc_status"    : "running"
        }
    else:
        # Attack traffic
        scenario = ATTACK_SCENARIOS.get(
            attack_type,
            ATTACK_SCENARIOS["ddos"]
        )
        return {
            "ip_address"    : PLC_CONFIG["ip_address"],
            "request_count" : scenario["request_count"],
            "packet_size"   : scenario["packet_size"],
            "login_attempts": scenario["login_attempts"],
            "file_entropy"  : scenario["file_entropy"],
            "duration_sec"  : scenario["duration_sec"],
            "protocol"      : PLC_CONFIG["protocol"],
            "device_id"     : PLC_CONFIG["device_id"],
            "plc_status"    : "compromised"
        }

# ─────────────────────────────────────────
# Send reading to backend
# ─────────────────────────────────────────
def send_reading(reading):
    """Send PLC reading to /detect endpoint"""
    try:
        response = get_authenticated_session().post(
            f"{SERVER_URL}/detect",
            json=reading,
            timeout=5
        )
        result = response.json()

        status  = result.get("detection", {}).get("status", "unknown")
        risk    = result.get("detection", {}).get("risk_score", 0)
        action  = result.get("action", {}).get("taken", "unknown")
        attack  = result.get("explanation", {}).get("attack_type", "unknown")
        summary = result.get("explanation", {}).get("summary", "No summary")

        icon = "✅" if status == "normal" else "🚨"

        print(f"{icon} [{datetime.now().strftime('%H:%M:%S')}] "
              f"PLC | "
              f"Status: {status.upper()} | "
              f"Risk: {risk}/100 | "
              f"Action: {action}")
        print(f"   💬 {summary}")

        return result

    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to server!")
        print("👉 Make sure backend/server.py is running")
        return None
    except Exception as e:
        print(f"❌ Error: {e}")
        return None

# ─────────────────────────────────────────
# Run PLC simulation
# ─────────────────────────────────────────
def run(cycles=12):
    """
    Run PLC controller simulation
    Simulates realistic attack progression
    """
    print("=" * 55)
    print(f"⚙️  PLC Controller Simulation Started")
    print(f"📍 Device  : {PLC_CONFIG['name']}")
    print(f"📡 IP      : {PLC_CONFIG['ip_address']}")
    print(f"🔄 Cycles  : {cycles}")
    print("=" * 55)

    # Attack schedule
    attack_schedule = {
        1 : None,
        2 : None,
        3 : None,
        4 : "brute_force",
        5 : "brute_force",
        6 : "ddos",
        7 : "ddos",
        8 : "ddos",
        9 : "malware_upload",
        10: "malware_upload",
        11: None,
        12: None
    }

    for i in range(1, cycles + 1):
        attack = attack_schedule.get(i, None)
        mode   = f"💥 {attack.upper()}" \
                 if attack else "📡 Normal"

        print(f"\n--- Cycle {i}/{cycles} | {mode} ---")

        reading = generate_reading(attack_type=attack)
        send_reading(reading)

        time.sleep(2)

    print("\n" + "=" * 55)
    print("✅ PLC Controller Simulation Complete!")
    print("=" * 55)

# ─────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────
if __name__ == "__main__":
    run(cycles=12)