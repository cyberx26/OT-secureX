# run.py
# OT SecureX - One click launcher
# Run this file to start everything!

import sys
import os
import subprocess
import time
import webbrowser
from datetime import datetime

# ─────────────────────────────────────────
# Add project root to path
# ─────────────────────────────────────────
ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.append(ROOT)

# ─────────────────────────────────────────
# CHECK models exist
# ─────────────────────────────────────────
def check_models():
    """Check if AI models are trained"""
    models = [
        "ai_engine/saved_models/ids_model.pkl",
        "ai_engine/saved_models/ids_scaler.pkl",
        "ai_engine/saved_models/malware_model.pkl",
        "ai_engine/saved_models/malware_scaler.pkl",
    ]
    missing = [m for m in models
               if not os.path.exists(m)]
    return missing

# ─────────────────────────────────────────
# TRAIN models if missing
# ─────────────────────────────────────────
def train_models():
    """Train models if not already trained"""
    print("🔄 Training AI models...")

    # Train IDS
    print("\n📊 Training IDS Model...")
    os.system("python ai_engine/train_ids.py")

    # Train Malware
    print("\n🦠 Training Malware Model...")
    os.system("python ai_engine/train_malware.py")

# ─────────────────────────────────────────
# CHECK data exists
# ─────────────────────────────────────────
def check_data():
    """Check if datasets exist"""
    data = [
        "data/network_traffic.csv",
        "data/malware_samples.csv"
    ]
    missing = [d for d in data
               if not os.path.exists(d)]
    return missing

# ─────────────────────────────────────────
# GENERATE data if missing
# ─────────────────────────────────────────
def generate_data():
    """Generate datasets if not exist"""
    print("📊 Generating datasets...")
    os.system("python data/simulate_traffic.py")
    os.system("python data/simulate_malware.py")

# ─────────────────────────────────────────
# MAIN LAUNCHER
# ─────────────────────────────────────────
def main():
    print("=" * 55)
    print("🛡️  OT SecureX — AI-Powered IDPS")
    print(f"⏰  {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 55)

    # ── Step 1: Check data ────────────────
    print("\n📂 Checking datasets...")
    missing_data = check_data()
    if missing_data:
        print(f"⚠️  Missing: {missing_data}")
        generate_data()
    else:
        print("✅ Datasets found!")

    # ── Step 2: Check models ──────────────
    print("\n🤖 Checking AI models...")
    missing_models = check_models()
    if missing_models:
        print(f"⚠️  Missing models — training now...")
        train_models()
    else:
        print("✅ AI Models found!")

    # ── Step 3: Start server ──────────────
    print("\n🚀 Starting OT SecureX server...")
    print("📡 Server  : http://localhost:5000")
    print("🌐 Dashboard: Open dashboard/index.html")
    print("\n" + "=" * 55)
    print("💡 HOW TO VIEW DASHBOARD:")
    print("   Open dashboard/index.html in browser")
    print("   OR install Live Server in VS Code")
    print("=" * 55)
    print("\n⚠️  Press Ctrl+C to stop server\n")

    # ── Step 4: Open dashboard ────────────
    time.sleep(1)
    dashboard = os.path.join(
        ROOT, "dashboard", "index.html"
    )
    if os.path.exists(dashboard):
        webbrowser.open(f"file:///{dashboard}")
        print("🌐 Dashboard opened in browser!")

    # ── Step 5: Run server ────────────────
    from backend.server import server
    from backend.config import (
        SERVER_HOST, SERVER_PORT, DEBUG_MODE
    )

    server.run(
        host  = SERVER_HOST,
        port  = SERVER_PORT,
        debug = DEBUG_MODE
    )

# ─────────────────────────────────────────
# ENTRY POINT
# ─────────────────────────────────────────
if __name__ == "__main__":
    main()