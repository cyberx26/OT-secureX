# backend/routes/devices.py
# GET /devices - IoT Device monitoring endpoint

from flask import Blueprint, request, jsonify
import logging
import sys
import os
import json
from datetime import datetime
from backend.config import DATA_DIR

sys.path.append(os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.abspath(__file__)))))

# ─────────────────────────────────────────
# Blueprint setup
# ─────────────────────────────────────────
devices_bp = Blueprint("devices", __name__)

# ─────────────────────────────────────────
# Path to devices file
# ─────────────────────────────────────────
DEVICES_FILE = os.path.join(DATA_DIR, "iot_devices.json")

# ─────────────────────────────────────────
# Helper: Load devices
# ─────────────────────────────────────────
def load_devices():
    """Load devices from JSON file"""
    try:
        with open(DEVICES_FILE, "r") as f:
            data = json.load(f)
            return data.get("devices", [])
    except FileNotFoundError:
        return []

# ─────────────────────────────────────────
# Helper: Save devices
# ─────────────────────────────────────────
def save_devices(devices):
    """Save updated devices to JSON file"""
    with open(DEVICES_FILE, "w") as f:
        json.dump({"devices": devices}, f, indent=2)

# ─────────────────────────────────────────
# GET /devices
# ─────────────────────────────────────────
@devices_bp.route("/devices", methods=["GET"])
def get_devices():
    """
    Get all IoT devices and their status
    """
    try:
        devices = load_devices()

        # Count by status
        online  = len([d for d in devices
                       if d["status"] == "online"])
        offline = len([d for d in devices
                       if d["status"] == "offline"])

        # Count by risk
        critical = len([d for d in devices
                        if d["risk_level"] == "critical"])
        high     = len([d for d in devices
                        if d["risk_level"] == "high"])

        return jsonify({
            "success"    : True,
            "total"      : len(devices),
            "online"     : online,
            "offline"    : offline,
            "critical"   : critical,
            "high_risk"  : high,
            "devices"    : devices,
            "timestamp"  : datetime.now().isoformat()
        }), 200

    except Exception as e:
        logging.exception("Device inventory lookup failed")
        return jsonify({
            "success": False,
            "error"  : "Device inventory is unavailable"
        }), 500


# ─────────────────────────────────────────
# GET /devices/<device_id>
# ─────────────────────────────────────────
@devices_bp.route("/devices/<device_id>",
                  methods=["GET"])
def get_device(device_id):
    """Get a single device by ID"""
    try:
        devices = load_devices()
        device  = next(
            (d for d in devices
             if d["device_id"] == device_id), None
        )

        if not device:
            return jsonify({
                "success": False,
                "message": f"Device {device_id} not found"
            }), 404

        return jsonify({
            "success": True,
            "device" : device
        }), 200

    except Exception as e:
        logging.exception("Device lookup failed")
        return jsonify({
            "success": False,
            "error"  : "Device lookup failed"
        }), 500


# ─────────────────────────────────────────
# POST /devices/update
# ─────────────────────────────────────────
@devices_bp.route("/devices/update", methods=["POST"])
def update_device():
    """
    Update device status
    Input: { "device_id": "DEV_001", "status": "offline" }
    """
    try:
        data      = request.get_json(silent=True)
        if not isinstance(data, dict):
            return jsonify({
                "success": False,
                "message": "Send device fields as JSON"
            }), 400
        device_id = data.get("device_id")
        status    = data.get("status")
        risk      = data.get("risk_level")

        if not device_id:
            return jsonify({
                "success": False,
                "message": "device_id is required"
            }), 400
        if status is not None and status not in ("online", "offline"):
            return jsonify({
                "success": False,
                "message": "status must be online or offline"
            }), 400
        if risk is not None and risk not in ("low", "medium", "high", "critical"):
            return jsonify({
                "success": False,
                "message": "risk_level is invalid"
            }), 400

        devices = load_devices()
        updated = False

        for device in devices:
            if device["device_id"] == device_id:
                if status:
                    device["status"] = status
                if risk:
                    device["risk_level"] = risk
                device["last_updated"] = \
                    datetime.now().isoformat()
                updated = True
                break

        if not updated:
            return jsonify({
                "success": False,
                "message": f"Device {device_id} not found"
            }), 404

        save_devices(devices)

        return jsonify({
            "success": True,
            "message": f"✅ Device {device_id} updated"
        }), 200

    except Exception as e:
        logging.exception("Device update failed")
        return jsonify({
            "success": False,
            "error"  : "Device update failed"
        }), 500


# ─────────────────────────────────────────
# POST /devices/ping
# ─────────────────────────────────────────
@devices_bp.route("/devices/ping", methods=["POST"])
def ping_device():
    """
    Simulate pinging a device
    Input: { "device_id": "DEV_001" }
    """
    try:
        data      = request.get_json(silent=True)
        if not isinstance(data, dict):
            return jsonify({
                "success": False,
                "message": "Send device_id as JSON"
            }), 400
        device_id = data.get("device_id")
        devices   = load_devices()

        device = next(
            (d for d in devices
             if d["device_id"] == device_id), None
        )

        if not device:
            return jsonify({
                "success": False,
                "message": f"Device {device_id} not found"
            }), 404

        # Simulate ping response
        is_online = device["status"] == "online"

        return jsonify({
            "success"    : True,
            "device_id"  : device_id,
            "name"       : device["name"],
            "ping"       : "success" if is_online else "timeout",
            "status"     : device["status"],
            "risk_level" : device["risk_level"],
            "ip_address" : device["ip_address"],
            "timestamp"  : datetime.now().isoformat()
        }), 200

    except Exception as e:
        logging.exception("Device status lookup failed")
        return jsonify({
            "success": False,
            "error"  : "Device status lookup failed"
        }), 500


# ─────────────────────────────────────────
# GET /devices/stats
# ─────────────────────────────────────────
@devices_bp.route("/devices/stats", methods=["GET"])
def device_stats():
    """Device statistics for dashboard"""
    try:
        devices = load_devices()

        # Group by type
        types = {}
        for d in devices:
            t = d["type"]
            types[t] = types.get(t, 0) + 1

        # Group by protocol
        protocols = {}
        for d in devices:
            p = d["protocol"]
            protocols[p] = protocols.get(p, 0) + 1

        return jsonify({
            "success"        : True,
            "total_devices"  : len(devices),
            "online"         : len([d for d in devices
                if d["status"] == "online"]),
            "offline"        : len([d for d in devices
                if d["status"] == "offline"]),
            "by_risk"        : {
                "critical" : len([d for d in devices
                    if d["risk_level"] == "critical"]),
                "high"     : len([d for d in devices
                    if d["risk_level"] == "high"]),
                "medium"   : len([d for d in devices
                    if d["risk_level"] == "medium"]),
                "low"      : len([d for d in devices
                    if d["risk_level"] == "low"]),
            },
            "by_type"        : types,
            "by_protocol"    : protocols
        }), 200

    except Exception as e:
        logging.exception("Device statistics lookup failed")
        return jsonify({
            "success": False,
            "error"  : "Device statistics are unavailable"
        }), 500