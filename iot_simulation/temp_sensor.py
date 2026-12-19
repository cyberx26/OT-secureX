# iot_simulation/temp_sensor.py
# Simulates a Temperature Sensor device sending data to backend

import requests
import random
import time
import os
from datetime import datetime

# ─────────────────────────────────────────
# Sensor Configuration
# ─────────────────────────────────────────
SENSOR_CONFIG = {
    "device_id"  : "DEV_001",
    "name"       : "Temperature Sensor - Zone A",
    "ip_address" : "192.168.1.10",
    "protocol"   : "MQTT",
    "location"   : "Factory Floor - Zone A"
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
# Generate sensor reading
# ─────────────────────────────────────────
def generate_reading(is_attack=False):
    """Generate a temperature sensor network reading"""

    if not is_attack:
        # Normal sensor traffic
        return {
            "ip_address"    : SENSOR_CONFIG["ip_address"],
            "request_count" : random.randint(1, 30),
            "packet_size"   : random.randint(200, 800),
            "login_attempts": random.randint(0, 1),
            "file_entropy"  : round(random.uniform(1.0, 3.5), 3),
            "duration_sec"  : random.randint(1, 15),
            "protocol"      : SENSOR_CONFIG["protocol"],
            "device_id"     : SENSOR_CONFIG["device_id"],
            "temperature"   : round(random.uniform(20.0, 45.0), 1)
        }
    else:
        # Simulated attack from sensor IP
        return {
            "ip_address"    : SENSOR_CONFIG["ip_address"],
            "request_count" : random.randint(500, 2000),
            "packet_size"   : random.randint(40, 100),
            "login_attempts": random.randint(10, 40),
            "file_entropy"  : round(random.uniform(5.5, 8.0), 3),
            "duration_sec"  : random.randint(1, 5),
            "protocol"      : SENSOR_CONFIG["protocol"],
            "device_id"     : SENSOR_CONFIG["device_id"],
            "temperature"   : round(random.uniform(20.0, 45.0), 1)
        }

# ─────────────────────────────────────────
# Send reading to backend
# ─────────────────────────────────────────
def send_reading(reading):
    """Send sensor reading to /detect endpoint"""
    try:
        response = get_authenticated_session().post(
            f"{SERVER_URL}/detect",
            json=reading,
            timeout=5
        )
        result = response.json()

        status     = result.get("detection", {}).get("status", "unknown")
        risk       = result.get("detection", {}).get("risk_score", 0)
        action     = result.get("action", {}).get("taken", "unknown")
        attack     = result.get("explanation", {}).get("attack_type", "unknown")

        # Color indicators
        icon = "✅" if status == "normal" else "🚨"

        print(f"{icon} [{datetime.now().strftime('%H:%M:%S')}] "
              f"TempSensor | "
              f"Status: {status.upper()} | "
              f"Risk: {risk}/100 | "
              f"Action: {action} | "
              f"Type: {attack}")

        return result

    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to server!")
        print("👉 Make sure backend/server.py is running")
        return None
    except Exception as e:
        print(f"❌ Error: {e}")
        return None

# ─────────────────────────────────────────
# Run sensor simulation
# ─────────────────────────────────────────
def run(cycles=10, attack_at=[6, 7, 8]):
    """
    Run temperature sensor simulation
    cycles    = total readings to send
    attack_at = which cycles simulate attack
    """
    print("=" * 55)
    print(f"🌡️  Temperature Sensor Simulation Started")
    print(f"📍 Device  : {SENSOR_CONFIG['name']}")
    print(f"📡 IP      : {SENSOR_CONFIG['ip_address']}")
    print(f"🔄 Cycles  : {cycles}")
    print(f"💥 Attacks : cycles {attack_at}")
    print("=" * 55)

    for i in range(1, cycles + 1):
        is_attack = i in attack_at
        mode      = "💥 ATTACK" if is_attack else "📡 Normal"

        print(f"\n--- Cycle {i}/{cycles} | {mode} ---")

        reading = generate_reading(is_attack=is_attack)
        send_reading(reading)

        # Wait between readings
        time.sleep(2)

    print("\n" + "=" * 55)
    print("✅ Temperature Sensor Simulation Complete!")
    print("=" * 55)

# ─────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────
if __name__ == "__main__":
    run(cycles=10, attack_at=[4, 5, 6, 7])