# backend/config.py
# All settings, thresholds and constants for OT SecureX

import os

# ─────────────────────────────────────────
# SERVER SETTINGS
# ─────────────────────────────────────────
SERVER_HOST = "0.0.0.0"
SERVER_PORT = 5000
DEBUG_MODE = True

# ─────────────────────────────────────────
# PROJECT PATHS
# ─────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
MODELS_DIR = os.path.join(BASE_DIR, "ai_engine", "saved_models")
LOGS_DIR = os.path.join(BASE_DIR, "backend", "logs")
IPS_DIR = os.path.join(BASE_DIR, "ips_engine")

# ─────────────────────────────────────────
# DETECTION THRESHOLDS
# ─────────────────────────────────────────
THRESHOLDS = {
    # Network traffic
    "request_count"    : 200,    # requests per session
    "login_attempts"   : 5,      # failed logins
    "packet_size"      : 150,    # bytes (below = suspicious)
    "duration_sec"     : 60,     # seconds (above = suspicious)
    "file_entropy"     : 5.5,    # entropy (above = suspicious)

    # Risk scores
    "risk_low"         : 30,     # 0  - 29  = low
    "risk_medium"      : 50,     # 30 - 49  = medium
    "risk_high"        : 70,     # 50 - 69  = high
    "risk_critical"    : 70,     # 70 - 100 = critical

    # Prediction
    "alert_rate"       : 0.5,    # 50% alerts in window
    "window_size"      : 10,     # sliding window size
}

# ─────────────────────────────────────────
# PREVENTION SETTINGS
# ─────────────────────────────────────────
PREVENTION = {
    "auto_mode"        : True,   # auto block on critical/high
    "block_on"         : ["critical", "high"],
    "alert_on"         : ["medium"],
    "monitor_on"       : ["low"],
    "max_blocked_ips"  : 500,    # max IPs to keep blocked
}

# ─────────────────────────────────────────
# ALERT SETTINGS
# ─────────────────────────────────────────
ALERTS = {
    "max_alerts"       : 100,    # keep last 100 alerts
    "auto_resolve_hrs" : 24,     # auto resolve after 24hrs
}

# ─────────────────────────────────────────
# IOT DEVICE SETTINGS
# ─────────────────────────────────────────
IOT = {
    "devices_file"     : os.path.join(DATA_DIR, "iot_devices.json"),
    "ping_interval"    : 30,     # seconds between device pings
    "offline_timeout"  : 120,    # seconds before marking offline
}

# ─────────────────────────────────────────
# CORS SETTINGS
# ─────────────────────────────────────────
CORS_ORIGINS = ["*"]

# ─────────────────────────────────────────
# LOGGING SETTINGS
# ─────────────────────────────────────────
LOGGING = {
    "log_file"         : os.path.join(LOGS_DIR, "events.log"),
    "max_size_mb"      : 10,
    "backup_count"     : 3,
    "level"            : "INFO",
}

# ─────────────────────────────────────────
# APP INFO
# ─────────────────────────────────────────
APP = {
    "name"             : "OT SecureX",
    "version"          : "1.0.0",
    "description"      : "AI-Powered IDPS for Industrial IT-OT Networks",
    "author"           : "OT SecureX Team"
}

print("✅ Config loaded successfully")