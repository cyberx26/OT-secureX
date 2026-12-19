# data/simulate_traffic.py
# Generates normal + attack network traffic dataset

import pandas as pd
import numpy as np
import random

# Set seed for reproducibility
np.random.seed(42)
random.seed(42)

NUM_SAMPLES = 1000  # Total rows to generate

data = []

for i in range(NUM_SAMPLES):
    attack_type = random.choices(
        ["normal", "ddos", "brute_force", "port_scan"],
        weights=[0.6, 0.15, 0.15, 0.10]
    )[0]

    if attack_type == "normal":
        row = {
            "ip_address": f"192.168.1.{random.randint(1, 50)}",
            "request_count": random.randint(1, 50),
            "packet_size": random.randint(200, 1000),
            "login_attempts": random.randint(0, 2),
            "file_entropy": round(random.uniform(1.0, 4.0), 3),
            "duration_sec": random.randint(1, 30),
            "protocol": random.choice(["TCP", "UDP", "HTTP"]),
            "label": "normal"
        }

    elif attack_type == "ddos":
        row = {
            "ip_address": f"10.0.0.{random.randint(1, 255)}",
            "request_count": random.randint(500, 2000),
            "packet_size": random.randint(50, 200),
            "login_attempts": 0,
            "file_entropy": round(random.uniform(1.0, 3.0), 3),
            "duration_sec": random.randint(1, 5),
            "protocol": random.choice(["UDP", "ICMP"]),
            "label": "attack"
        }

    elif attack_type == "brute_force":
        row = {
            "ip_address": f"172.16.0.{random.randint(1, 255)}",
            "request_count": random.randint(50, 200),
            "packet_size": random.randint(100, 400),
            "login_attempts": random.randint(10, 50),
            "file_entropy": round(random.uniform(1.0, 3.5), 3),
            "duration_sec": random.randint(5, 60),
            "protocol": "TCP",
            "label": "attack"
        }

    elif attack_type == "port_scan":
        row = {
            "ip_address": f"10.10.0.{random.randint(1, 255)}",
            "request_count": random.randint(100, 500),
            "packet_size": random.randint(40, 100),
            "login_attempts": random.randint(0, 3),
            "file_entropy": round(random.uniform(1.0, 2.5), 3),
            "duration_sec": random.randint(1, 10),
            "protocol": random.choice(["TCP", "UDP"]),
            "label": "attack"
        }

    data.append(row)

# Create DataFrame
df = pd.DataFrame(data)

# Save to CSV
df.to_csv("data/network_traffic.csv", index=False)

print(f"✅ Dataset created: {NUM_SAMPLES} rows")
print(f"📊 Label distribution:\n{df['label'].value_counts()}")
print("📁 Saved to: data/network_traffic.csv")