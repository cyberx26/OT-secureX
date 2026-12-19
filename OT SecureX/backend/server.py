# backend/server.py
# OT SecureX - Main Flask Web Server

import sys
import os
import logging
from datetime import datetime

# Add project root to path
sys.path.append(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))

from flask import Flask, jsonify
from flask_cors import CORS

from backend.config import (
    SERVER_HOST, SERVER_PORT,
    DEBUG_MODE, CORS_ORIGINS,
    LOGGING, APP, LOGS_DIR
)

# ─────────────────────────────────────────
# Create Flask server
# ─────────────────────────────────────────
server = Flask(__name__)
CORS(server, origins="*", 
     allow_headers="*",
     methods=["GET", "POST", "OPTIONS"])

# ─────────────────────────────────────────
# Setup logging
# ─────────────────────────────────────────
os.makedirs(LOGS_DIR, exist_ok=True)

logging.basicConfig(
    filename=LOGGING["log_file"],
    level=logging.INFO,
    format="%(asctime)s — %(levelname)s — %(message)s"
)

# ─────────────────────────────────────────
# Register all blueprints
# ─────────────────────────────────────────
from backend.routes.detect  import detect_bp
from backend.routes.predict import predict_bp
from backend.routes.alerts  import alerts_bp
from backend.routes.malware import malware_bp
from backend.routes.devices import devices_bp

server.register_blueprint(detect_bp)
server.register_blueprint(predict_bp)
server.register_blueprint(alerts_bp)
server.register_blueprint(malware_bp)
server.register_blueprint(devices_bp)

# ─────────────────────────────────────────
# HOME route
# ─────────────────────────────────────────
@server.route("/", methods=["GET"])
def home():
    """Home endpoint — confirms server is running"""
    return jsonify({
        "app"        : APP["name"],
        "version"    : APP["version"],
        "description": APP["description"],
        "status"     : "online",
        "timestamp"  : datetime.now().isoformat(),
        "endpoints"  : {
            "detect"  : "/detect",
            "predict" : "/predict",
            "alerts"  : "/alerts",
            "malware" : "/malware",
            "devices" : "/devices"
        }
    }), 200


# ─────────────────────────────────────────
# HEALTH CHECK route
# ─────────────────────────────────────────
@server.route("/health", methods=["GET"])
def health():
    """Health check endpoint"""
    return jsonify({
        "status"   : "healthy",
        "app"      : APP["name"],
        "timestamp": datetime.now().isoformat()
    }), 200


# ─────────────────────────────────────────
# 404 Handler
# ─────────────────────────────────────────
@server.errorhandler(404)
def not_found(e):
    return jsonify({
        "error"  : "Route not found",
        "message": "Check /health to verify server is running"
    }), 404


# ─────────────────────────────────────────
# 500 Handler
# ─────────────────────────────────────────
@server.errorhandler(500)
def server_error(e):
    return jsonify({
        "error"  : "Internal server error",
        "message": str(e)
    }), 500


# ─────────────────────────────────────────
# RUN server
# ─────────────────────────────────────────
if __name__ == "__main__":
    print("=" * 50)
    print(f"🚀 Starting {APP['name']} v{APP['version']}")
    print(f"📡 Server  : http://localhost:{SERVER_PORT}")
    print(f"🔍 Detect  : http://localhost:{SERVER_PORT}/detect")
    print(f"🔮 Predict : http://localhost:{SERVER_PORT}/predict")
    print(f"🚨 Alerts  : http://localhost:{SERVER_PORT}/alerts")
    print(f"🦠 Malware : http://localhost:{SERVER_PORT}/malware")
    print(f"📡 Devices : http://localhost:{SERVER_PORT}/devices")
    print("=" * 50)

    server.run(
        host=SERVER_HOST,
        port=SERVER_PORT,
        debug=DEBUG_MODE
    )