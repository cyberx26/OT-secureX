# backend/routes/alerts.py
# GET /alerts - Alert management endpoint

from flask import Blueprint, request, jsonify
import logging
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.abspath(__file__)))))

from backend.services import alert_manager, prevention

# ─────────────────────────────────────────
# Blueprint setup
# ─────────────────────────────────────────
alerts_bp = Blueprint("alerts", __name__)

# ─────────────────────────────────────────
# GET /alerts
# ─────────────────────────────────────────
@alerts_bp.route("/alerts", methods=["GET"])
def get_alerts():
    """
    Get all alerts with optional filters
    Query params:
      ?severity=critical/high/medium/low
      ?status=active/resolved
      ?limit=20
    """
    try:
        severity = request.args.get("severity", None)
        status   = request.args.get("status", None)
        try:
            limit = int(request.args.get("limit", 20))
        except (TypeError, ValueError):
            return jsonify({"success": False, "error": "limit must be an integer"}), 400
        if not 1 <= limit <= 100:
            return jsonify({"success": False, "error": "limit must be between 1 and 100"}), 400
        if severity and severity not in ("critical", "high", "medium", "low"):
            return jsonify({"success": False, "error": "severity is invalid"}), 400
        if status and status not in ("active", "resolved"):
            return jsonify({"success": False, "error": "status is invalid"}), 400

        alerts = alert_manager.get_alerts(
            severity=severity,
            status=status,
            last_n=limit
        )

        return jsonify({
            "success" : True,
            "count"   : len(alerts),
            "alerts"  : alerts
        }), 200

    except Exception:
        logging.exception("Alert query failed")
        return jsonify({
            "success": False,
            "error"  : "Alert query failed"
        }), 500


# ─────────────────────────────────────────
# GET /alerts/recent
# ─────────────────────────────────────────
@alerts_bp.route("/alerts/recent", methods=["GET"])
def get_recent_alerts():
    """
    Get last 5 alerts for dashboard live feed
    """
    try:
        alerts = alert_manager.get_recent(last_n=5)
        return jsonify({
            "success": True,
            "count"  : len(alerts),
            "alerts" : alerts
        }), 200

    except Exception:
        logging.exception("Recent alert query failed")
        return jsonify({
            "success": False,
            "error"  : "Recent alert query failed"
        }), 500


# ─────────────────────────────────────────
# GET /alerts/stats
# ─────────────────────────────────────────
@alerts_bp.route("/alerts/stats", methods=["GET"])
def get_alert_stats():
    """
    Get alert statistics for dashboard
    Returns counts by severity
    """
    try:
        alert_stats      = alert_manager.get_stats()
        prevention_stats = prevention.get_stats()

        return jsonify({
            "success"         : True,
            "alerts"          : alert_stats,
            "prevention"      : prevention_stats,
            "blocked_ips"     : prevention.get_blocked_ips(),
            "total_blocked"   : len(prevention.get_blocked_ips())
        }), 200

    except Exception:
        logging.exception("Alert statistics lookup failed")
        return jsonify({
            "success": False,
            "error"  : "Alert statistics are unavailable"
        }), 500


# ─────────────────────────────────────────
# POST /alerts/resolve/<alert_id>
# ─────────────────────────────────────────
@alerts_bp.route("/alerts/resolve/<alert_id>",
                 methods=["POST"])
def resolve_alert(alert_id):
    """
    Mark an alert as resolved
    """
    try:
        result = alert_manager.resolve_alert(alert_id)
        return jsonify({
            "success": result["success"],
            "message": result["message"]
        }), 200

    except Exception:
        logging.exception("Resolving alert failed")
        return jsonify({
            "success": False,
            "error"  : "Could not resolve alert"
        }), 500


# ─────────────────────────────────────────
# GET /alerts/blocked
# ─────────────────────────────────────────
@alerts_bp.route("/alerts/blocked", methods=["GET"])
def get_blocked_ips():
    """
    Get all currently blocked IPs
    """
    try:
        blocked = prevention.get_blocked_ips()
        return jsonify({
            "success"      : True,
            "total_blocked": len(blocked),
            "blocked_ips"  : blocked
        }), 200

    except Exception:
        logging.exception("Saved block-record lookup failed")
        return jsonify({
            "success": False,
            "error"  : "Saved block records are unavailable"
        }), 500


# ─────────────────────────────────────────
# POST /alerts/unblock/<ip>
# ─────────────────────────────────────────
@alerts_bp.route("/alerts/unblock/<ip_address>",
                 methods=["POST"])
def unblock_ip(ip_address):
    """
    Unblock a previously blocked IP
    """
    try:
        result = prevention.unblock_ip(ip_address)
        return jsonify({
            "success": result["success"],
            "message": result["message"]
        }), 200

    except Exception:
        logging.exception("Removing saved block record failed")
        return jsonify({
            "success": False,
            "error"  : "Could not remove saved block record"
        }), 500


# ─────────────────────────────────────────
# POST /alerts/mode
# ─────────────────────────────────────────
@alerts_bp.route("/alerts/mode", methods=["POST"])
def set_prevention_mode():
    """
    Toggle auto/manual prevention mode
    Input: { "auto": true/false }
    """
    try:
        data = request.get_json()
        if not isinstance(data, dict) or data.get("auto") is not False:
            return jsonify({
                "success": False,
                "error": "Automatic blocking is disabled"
            }), 400
        auto = False
        result = prevention.set_mode(auto)
        return jsonify({
            "success": result["success"],
            "mode"   : result["mode"],
            "message": result["message"]
        }), 200 if result["success"] else 400

    except Exception:
        logging.exception("Prevention mode request failed")
        return jsonify({
            "success": False,
            "error"  : "Prevention mode request failed"
        }), 500


# ─────────────────────────────────────────
# POST /alerts/clear
# ─────────────────────────────────────────
@alerts_bp.route("/alerts/clear", methods=["POST"])
def clear_alerts():
    """Clear all alerts — use carefully!"""
    try:
        result = alert_manager.clear_all()
        return jsonify({
            "success": result["success"],
            "message": result["message"]
        }), 200

    except Exception:
        logging.exception("Clearing alerts failed")
        return jsonify({
            "success": False,
            "error"  : "Could not clear alerts"
        }), 500