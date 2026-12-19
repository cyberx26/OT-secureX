# backend/config.py
# All settings, thresholds and constants for OT SecureX

import os
import secrets
import sys

for stream in (sys.stdout, sys.stderr):
    if hasattr(stream, "reconfigure"):
        stream.reconfigure(
            encoding="utf-8", errors="replace", line_buffering=True
        )

# ─────────────────────────────────────────
# SERVER SETTINGS
# ─────────────────────────────────────────
SERVER_HOST = "127.0.0.1"
SERVER_PORT = 5000
DEBUG_MODE = False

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
    "auto_mode"        : False,
    "block_on"         : [],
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
CORS_ORIGINS = ["http://127.0.0.1:5000"]

# Local dashboard credentials. A random password is generated for each run
# when one is not supplied through the environment.
AUTH_USERNAME = os.environ.get("OT_SECUREX_USERNAME", "admin")
AUTH_PASSWORD = os.environ.get("OT_SECUREX_PASSWORD")
AUTH_PASSWORD_GENERATED = not bool(AUTH_PASSWORD)
if AUTH_PASSWORD_GENERATED:
    AUTH_PASSWORD = secrets.token_urlsafe(18)
SECRET_KEY = os.environ.get("OT_SECUREX_SECRET_KEY") or secrets.token_urlsafe(32)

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
