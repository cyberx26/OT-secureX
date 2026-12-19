# backend/routes/predict.py
# GET /predict - Attack prediction endpoint

from flask import Blueprint, request, jsonify
import logging
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.abspath(__file__)))))

from ai_engine.prediction_model import PredictionModel

# ─────────────────────────────────────────
# Blueprint setup
# ─────────────────────────────────────────
predict_bp = Blueprint("predict", __name__)

# ─────────────────────────────────────────
# Initialize prediction model
# ─────────────────────────────────────────
prediction_model = PredictionModel(window_size=10)

# ─────────────────────────────────────────
# POST /predict
# ─────────────────────────────────────────
@predict_bp.route("/predict", methods=["POST"])
def predict():
    """
    Predict if an attack is coming soon
    Input:  JSON with traffic data + is_alert flag
    Output: prediction with risk level + reasons
    """
    try:
        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return jsonify({
                "error": "No data provided"
            }), 400

        # ── Get traffic data ──────────────────
        try:
            traffic = {
                "request_count": int(data.get("request_count", 0)),
                "login_attempts": int(data.get("login_attempts", 0)),
                "packet_size": int(data.get("packet_size", 500)),
                "file_entropy": float(data.get("file_entropy", 2.0)),
            }
        except (TypeError, ValueError, OverflowError):
            return jsonify({
                "success": False,
                "error": "Traffic features must be numeric"
            }), 400

        if (
            min(traffic["request_count"], traffic["login_attempts"],
                traffic["packet_size"]) < 0
            or not 0 <= traffic["file_entropy"] <= 8
        ):
            return jsonify({
                "success": False,
                "error": "Traffic feature values are outside accepted ranges"
            }), 400

        is_alert = data.get("is_alert", False)
        if not isinstance(is_alert, bool):
            return jsonify({
                "success": False,
                "error": "is_alert must be a boolean"
            }), 400

        # ── Add to sliding window + predict ───
        prediction_model.add_traffic(traffic, is_alert)
        result = prediction_model.predict()

        return jsonify({
            "success"          : True,
            "attack_predicted" : result["attack_predicted"],
            "confidence"       : result["confidence"],
            "risk_level"       : result["risk_level"],
            "reasons"          : result["reasons"],
            "recommendation"   : result["recommendation"],
            "metrics"          : result["metrics"],
            "timestamp"        : result["timestamp"]
        }), 200

    except Exception as e:
        logging.exception("Attack prediction failed")
        return jsonify({
            "success": False,
            "error"  : "Attack prediction failed"
        }), 500


# ─────────────────────────────────────────
# GET /predict/status
# ─────────────────────────────────────────
@predict_bp.route("/predict/status", methods=["GET"])
def predict_status():
    """Check prediction engine status"""
    return jsonify({
        "status"       : "online",
        "engine"       : "Sliding Window Predictor",
        "window_size"  : prediction_model.window_size,
        "data_points"  : len(prediction_model.traffic_window),
        "message"      : "✅ Prediction engine is running"
    }), 200


# ─────────────────────────────────────────
# GET /predict/test
# ─────────────────────────────────────────
@predict_bp.route("/predict/test", methods=["GET"])
def test_predict():
    """
    Test prediction with sample attack pattern
    Visit in browser to verify prediction works
    """
    # Simulate attack pattern data
    test_samples = [
        {"request_count": 800,  "login_attempts": 15,
         "packet_size": 80,  "file_entropy": 3.0},
        {"request_count": 1200, "login_attempts": 20,
         "packet_size": 60,  "file_entropy": 3.5},
        {"request_count": 1500, "login_attempts": 30,
         "packet_size": 50,  "file_entropy": 4.0},
        {"request_count": 1800, "login_attempts": 35,
         "packet_size": 45,  "file_entropy": 6.5},
        {"request_count": 2000, "login_attempts": 40,
         "packet_size": 40,  "file_entropy": 7.0},
    ]

    # Feed samples into window
    for sample in test_samples:
        prediction_model.add_traffic(sample, is_alert=True)

    result = prediction_model.predict()

    return jsonify({
        "message"          : "🧪 Test prediction run successfully",
        "attack_predicted" : result["attack_predicted"],
        "confidence"       : result["confidence"],
        "risk_level"       : result["risk_level"],
        "reasons"          : result["reasons"],
        "recommendation"   : result["recommendation"]
    }), 200


# ─────────────────────────────────────────
# GET /predict/history
# ─────────────────────────────────────────
@predict_bp.route("/predict/history", methods=["GET"])
def predict_history():
    """Return last 5 predictions"""
    history = prediction_model.get_history(last_n=5)
    return jsonify({
        "success": True,
        "count"  : len(history),
        "history": history
    }), 200


# ─────────────────────────────────────────
# POST /predict/reset
# ─────────────────────────────────────────
@predict_bp.route("/predict/reset", methods=["POST"])
def reset_predict():
    """Reset the prediction sliding window"""
    prediction_model.reset_window()
    return jsonify({
        "success": True,
        "message": "🔄 Prediction window reset successfully"
    }), 200