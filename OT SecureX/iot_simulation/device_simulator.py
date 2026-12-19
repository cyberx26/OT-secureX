# iot_simulation/device_simulator.py
# Master simulator - runs all devices together

import sys
import os
import time
import threading
from datetime import datetime

sys.path.append(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))

from iot_simulation.temp_sensor    import run as run_temp
from iot_simulation.plc_controller import run as run_plc

# ─────────────────────────────────────────
# Configuration
# ─────────────────────────────────────────
SIMULATOR_CONFIG = {
    "temp_cycles" : 10,
    "plc_cycles"  : 12,
    "delay"       : 1
}

# ─────────────────────────────────────────
# Run all devices simultaneously
# ─────────────────────────────────────────
def run_all_devices():
    """Run all IoT devices at the same time"""

    print("=" * 55)
    print("🏭 OT SecureX — IoT Device Simulator")
    print(f"⏰ Started : {datetime.now().strftime('%H:%M:%S')}")
    print("=" * 55)
    print("🌡️  Temperature Sensor → DEV_001")
    print("⚙️  PLC Controller     → DEV_003")
    print("=" * 55)
    print("▶️  Starting all devices...\n")

    # ── Run both devices in parallel ──────
    temp_thread = threading.Thread(
        target=run_temp,
        kwargs={
            "cycles"   : SIMULATOR_CONFIG["temp_cycles"],
            "attack_at": [4, 5, 6, 7]
        },
        name="TempSensor"
    )

    plc_thread = threading.Thread(
        target=run_plc,
        kwargs={
            "cycles": SIMULATOR_CONFIG["plc_cycles"]
        },
        name="PLCController"
    )

    # Start both threads
    temp_thread.start()
    time.sleep(SIMULATOR_CONFIG["delay"])
    plc_thread.start()

    # Wait for both to finish
    temp_thread.join()
    plc_thread.join()

    print("\n" + "=" * 55)
    print("🏁 All devices simulation complete!")
    print(f"⏰ Ended : {datetime.now().strftime('%H:%M:%S')}")
    print("=" * 55)


# ─────────────────────────────────────────
# Run single device
# ─────────────────────────────────────────
def run_single(device="temp"):
    """Run a single device simulation"""
    if device == "temp":
        print("🌡️  Running Temperature Sensor only...")
        run_temp(cycles=10, attack_at=[4, 5, 6, 7])
    elif device == "plc":
        print("⚙️  Running PLC Controller only...")
        run_plc(cycles=12)
    else:
        print(f"❌ Unknown device: {device}")
        print("👉 Use: temp or plc")


# ─────────────────────────────────────────
# Demo mode — quick 5 cycle demo
# ─────────────────────────────────────────
def run_demo():
    """
    Quick demo mode for judges
    5 cycles — shows normal then attack
    """
    print("=" * 55)
    print("🎬 OT SecureX — DEMO MODE")
    print("=" * 55)
    print("📌 Showing: Normal → Attack → Block")
    print("=" * 55)

    # Quick demo with temp sensor
    run_temp(
        cycles=6,
        attack_at=[3, 4, 5]
    )


# ─────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────
if __name__ == "__main__":

    # Check command line args
    if len(sys.argv) > 1:
        arg = sys.argv[1]

        if arg == "demo":
            run_demo()
        elif arg == "temp":
            run_single("temp")
        elif arg == "plc":
            run_single("plc")
        elif arg == "all":
            run_all_devices()
        else:
            print(f"❌ Unknown argument: {arg}")
            print("👉 Usage:")
            print("   python device_simulator.py demo")
            print("   python device_simulator.py temp")
            print("   python device_simulator.py plc")
            print("   python device_simulator.py all")
    else:
        # Default — run all devices
        run_all_devices()