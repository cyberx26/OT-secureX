# ai_engine/train_ids.py
# Script to train and save the IDS (Isolation Forest) model

import pandas as pd
import numpy as np
import sys
import os

# Add project root to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ai_engine.ids_model import IDSModel

PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def train():
    print("=" * 50)
    print("🚀 OT SecureX — IDS Model Training")
    print("=" * 50)

    # ── Step 1: Load dataset ─────────────────
    print("\n📂 Loading network traffic dataset...")
    try:
        df = pd.read_csv(os.path.join(PROJECT_DIR, "data", "network_traffic.csv"))
        print(f"✅ Loaded {len(df)} rows")
        print(f"📊 Columns: {list(df.columns)}")
    except FileNotFoundError:
        print("❌ ERROR: data/network_traffic.csv not found!")
        print("👉 Run: python data/simulate_traffic.py first")
        sys.exit(1)

    # ── Step 2: Show data summary ────────────
    print("\n📊 Dataset Summary:")
    print(f"   Total rows     : {len(df)}")
    print(f"   Normal traffic : {len(df[df['label'] == 'normal'])}")
    print(f"   Attack traffic : {len(df[df['label'] == 'attack'])}")
    print(f"   Features used  : request_count, packet_size,")
    print(f"                    login_attempts, file_entropy,")
    print(f"                    duration_sec")

    # ── Step 3: Train model ──────────────────
    print("\n🔄 Training Isolation Forest model...")
    model = IDSModel()
    model.train(df)

    # ── Step 4: Quick test ───────────────────
    print("\n🧪 Running quick test predictions...")

    # Test 1 - Normal traffic
    normal_traffic = {
        "request_count": 20,
        "packet_size": 800,
        "login_attempts": 1,
        "file_entropy": 2.5,
        "duration_sec": 10
    }
    result1 = model.predict(normal_traffic)
    print(f"\n   Test 1 - Normal Traffic:")
    print(f"   Status     : {result1['status']}")
    print(f"   Risk Score : {result1['risk_score']}/100")

    # Test 2 - DDoS attack
    ddos_traffic = {
        "request_count": 1500,
        "packet_size": 60,
        "login_attempts": 0,
        "file_entropy": 2.0,
        "duration_sec": 3
    }
    result2 = model.predict(ddos_traffic)
    print(f"\n   Test 2 - DDoS Attack:")
    print(f"   Status     : {result2['status']}")
    print(f"   Risk Score : {result2['risk_score']}/100")

    # Test 3 - Brute force
    brute_traffic = {
        "request_count": 100,
        "packet_size": 300,
        "login_attempts": 35,
        "file_entropy": 2.8,
        "duration_sec": 45
    }
    result3 = model.predict(brute_traffic)
    print(f"\n   Test 3 - Brute Force:")
    print(f"   Status     : {result3['status']}")
    print(f"   Risk Score : {result3['risk_score']}/100")

    # ── Step 5: Save model ───────────────────
    print("\n💾 Saving trained model...")
    model.save()

    print("\n" + "=" * 50)
    print("✅ IDS Model Training Complete!")
    print("📁 Model saved to: ai_engine/saved_models/")
    print("=" * 50)

if __name__ == "__main__":
    train()