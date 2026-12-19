# backend/routes/alerts.py
# GET /alerts - Alert management endpoint

from flask import Blueprint, request, jsonify
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.abspath(__file__)))))

from ips_engine.alert_manager import AlertManager
from ips_engine.prevention import PreventionEngine

# ─────────────────────────────────────────
# Blueprint setup
# ─────────────────────────────────────────
alerts_bp = Blueprint("alerts", __name__)

# ─────────────────────────────────────────
# Initialize managers
# ─────────────────────────────────────────
alert_manager = AlertManager()
prevention    = PreventionEngine()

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
        limit    = int(request.args.get("limit", 20))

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

    except Exception as e:
        return jsonify({
            "success": False,
            "error"  : str(e)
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

    except Exception as e:
        return jsonify({
            "success": False,
            "error"  : str(e)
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

    except Exception as e:
        return jsonify({
            "success": False,
            "error"  : str(e)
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

    except Exception as e:
        return jsonify({
            "success": False,
            "error"  : str(e)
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

    except Exception as e:
        return jsonify({
            "success": False,
            "error"  : str(e)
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

    except Exception as e:
        return jsonify({
            "success": False,
            "error"  : str(e)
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
        auto = bool(data.get("auto", True))
        result = prevention.set_mode(auto)
        return jsonify({
            "success": result["success"],
            "mode"   : result["mode"],
            "message": result["message"]
        }), 200

    except Exception as e:
        return jsonify({
            "success": False,
            "error"  : str(e)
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

    except Exception as e:
        return jsonify({
            "success": False,
            "error"  : str(e)
        }), 500