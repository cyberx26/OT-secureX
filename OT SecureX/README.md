# 🛡️ OT SecureX
## AI-Powered Intrusion Detection & Prevention System
### For Industrial IT-OT Networks

---

## 🎯 Problem Statement
Industrial networks face increasing cyber threats
including AI-based malware, DDoS attacks, and
brute force attempts. Traditional security systems
lack real-time AI detection and explainability.

## ✅ Our Solution
An AI-powered IDPS that detects, analyzes, and
automatically blocks cyber threats with explainable
insights through a real-time SOC dashboard.

---

## 🚀 Quick Start

### Step 1 — Install dependencies
pip install -r requirements.txt
### Step 2 — Run the project
python run.py
### Step 3 — View dashboard
Open dashboard/index.html in browser
---

## 🧱 Architecture
IoT Devices → Network Traffic → AI Engine
↓               ↓              ↓
IPS Engine ← Decision Engine ← Detection
↓
SOC Dashboard
---

## 🤖 AI Models

| Model | Algorithm | Purpose |
|---|---|---|
| IDS | Isolation Forest | Anomaly Detection |
| Malware | Random Forest | Malware Detection |
| Prediction | Sliding Window | Attack Prediction |

---

## 📡 API Endpoints

| Endpoint | Method | Purpose |
|---|---|---|
| `/detect` | POST | Detect threats |
| `/predict` | POST | Predict attacks |
| `/alerts` | GET | Get all alerts |
| `/malware` | POST | Scan files |
| `/devices` | GET | Device status |

---

## 🏗️ Project Structure
OT SecureX/
├── ai_engine/      → AI/ML models
├── ips_engine/     → Prevention system
├── backend/        → Flask web server
├── dashboard/      → SOC web interface
├── data/           → Datasets
├── iot_simulation/ → IoT device simulator
└── run.py          → One-click launcher
---

## ⚙️ Tech Stack

| Component | Technology |
|---|---|
| Backend | Python + Flask |
| AI/ML | Scikit-learn |
| Frontend | HTML + CSS + JS |
| Charts | Chart.js |
| Data | Pandas + NumPy |

---

## 🎬 Demo Flow
Normal traffic  → ✅ Allowed
Attack starts   → 🚨 Alert raised
AI detects      → 🧠 Explains why
IPS blocks      → 🛑 IP blocked
Dashboard shows → 📊 Live update
---

## 👥 Team
**OT SecureX Team**
AI-Powered IDPS for Industrial IT-OT Networks

---

## 🏆 Hackathon
Built for industrial cybersecurity hackathon
One-line pitch:
> "Our system monitors network traffic, uses AI
> to detect and predict threats, and automatically
> prevents attacks while providing clear
> explanations through a live dashboard."