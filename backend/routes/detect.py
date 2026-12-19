# backend/routes/detect.py
# POST /detect - Main detection endpoint

from flask import Blueprint, request, jsonify
import ipaddress
import logging
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.abspath(__file__)))))

from ai_engine.ids_model import IDSModel
from ai_engine.explainability import explain_prediction
from backend.services import alert_manager, prevention

# ─────────────────────────────────────────
# Blueprint setup
# ─────────────────────────────────────────
detect_bp = Blueprint("detect", __name__)

# ─────────────────────────────────────────
# Initialize engines (shared instances)
# ─────────────────────────────────────────
ids_model = IDSModel()

# ─────────────────────────────────────────
# POST /detect
# ─────────────────────────────────────────
@detect_bp.route("/detect", methods=["POST"])
def detect():
    """
    Main detection endpoint
    Input:  JSON with traffic features
    Output: detection + explanation + action
    """
    try:
        # ── Get input data ────────────────────
        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return jsonify({
                "error": "No data provided",
                "message": "Send traffic features as JSON"
            }), 400

        # ── Required fields with defaults ─────
        try:
            traffic = {
                "ip_address": str(data.get("ip_address", "127.0.0.1")),
                "request_count": int(data.get("request_count", 0)),
                "packet_size": int(data.get("packet_size", 500)),
                "login_attempts": int(data.get("login_attempts", 0)),
                "file_entropy": float(data.get("file_entropy", 2.0)),
                "duration_sec": int(data.get("duration_sec", 10)),
                "protocol": str(data.get("protocol", "TCP"))
            }
            ipaddress.ip_address(traffic["ip_address"])
        except (TypeError, ValueError, OverflowError):
            return jsonify({
                "success": False,
                "error": "Traffic features or IP address are invalid"
            }), 400

        if (
            min(traffic["request_count"], traffic["packet_size"],
                traffic["login_attempts"], traffic["duration_sec"]) < 0
            or not 0 <= traffic["file_entropy"] <= 8
            or len(traffic["protocol"]) > 32
        ):
            return jsonify({
                "success": False,
                "error": "Traffic feature values are outside accepted ranges"
            }), 400

        # ── Step 1: AI Detection ──────────────
        prediction = ids_model.predict(traffic)

        # ── Step 2: Explainability ────────────
        explanation = explain_prediction(traffic, prediction)

        # ── Step 3: Prevention ────────────────
        action = prevention.take_action(
            ip_address=traffic["ip_address"],
            threat_result=prediction,
            explanation=explanation
        )

        # ── Step 4: Create alert if threat ────
        alert = None
        if prediction["is_anomaly"]:
            alert = alert_manager.create_alert(
                ip_address=traffic["ip_address"],
                attack_type=explanation["attack_type"],
                severity=explanation["severity"],
                risk_score=prediction["risk_score"],
                reasons=explanation["reasons"],
                action_taken=action["action"],
                summary=explanation["summary"]
            )

        # ── Step 5: Build response ────────────
        response = {
            "success"    : True,
            "traffic"    : traffic,
            "detection"  : {
                "status"      : prediction["status"],
                "is_anomaly"  : prediction["is_anomaly"],
                "risk_score"  : prediction["risk_score"],
            },
            "explanation": {
                "attack_type" : explanation["attack_type"],
                "severity"    : explanation["severity"],
                "reasons"     : explanation["reasons"],
                "summary"     : explanation["summary"],
            },
            "action"     : {
                "taken"       : action["action"],
                "message"     : action["message"],
            },
            "alert_id"   : alert["alert_id"] if alert else None,
            "timestamp"  : prediction.get(
                "timestamp", explanation["timestamp"]
            )
        }

        return jsonify(response), 200

    except Exception as e:
        logging.exception("Traffic detection failed")
        return jsonify({
            "success": False,
            "error": "Detection failed",
            "message": "The detection service could not process this flow"
        }), 500


# ─────────────────────────────────────────
# GET /detect/status
# ─────────────────────────────────────────
@detect_bp.route("/detect/status", methods=["GET"])
def detection_status():
    """Check if detection engine is running"""
    return jsonify({
        "status"  : "online",
        "engine"  : "Isolation Forest",
        "model"   : "IDS v1.0",
        "message" : "✅ Detection engine is running"
    }), 200


# ─────────────────────────────────────────
# GET /detect/test
# ─────────────────────────────────────────
@detect_bp.route("/detect/test", methods=["GET"])
def test_detection():
    """
    Test endpoint — runs a sample detection
    Visit in browser to verify detection works
    """
    test_traffic = {
        "ip_address"    : "10.0.0.55",
        "request_count" : 1500,
        "packet_size"   : 60,
        "login_attempts": 0,
        "file_entropy"  : 2.5,
        "duration_sec"  : 3,
        "protocol"      : "UDP"
    }

    prediction  = ids_model.predict(test_traffic)
    explanation = explain_prediction(test_traffic, prediction)

    return jsonify({
        "message"     : "🧪 Test detection run successfully",
        "test_input"  : test_traffic,
        "result"      : prediction["status"],
        "risk_score"  : prediction["risk_score"],
        "attack_type" : explanation["attack_type"],
        "severity"    : explanation["severity"],
        "reasons"     : explanation["reasons"],
        "summary"     : explanation["summary"]
    }), 200