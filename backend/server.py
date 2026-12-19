import hmac
import logging
import os
from datetime import datetime, timedelta

from flask import Flask, jsonify, request, send_from_directory, session
from flask_cors import CORS

from backend.config import (
    APP,
    AUTH_PASSWORD,
    AUTH_PASSWORD_GENERATED,
    AUTH_USERNAME,
    BASE_DIR,
    CORS_ORIGINS,
    LOGGING,
    LOGS_DIR,
    SECRET_KEY,
    SERVER_HOST,
    SERVER_PORT,
)

DASHBOARD_DIR = os.path.join(BASE_DIR, "dashboard")

server = Flask(__name__)
server.config.update(
    SECRET_KEY=SECRET_KEY,
    MAX_CONTENT_LENGTH=1024 * 1024,
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=False,
    PERMANENT_SESSION_LIFETIME=timedelta(hours=8),
)
CORS(
    server,
    origins=CORS_ORIGINS,
    supports_credentials=True,
    methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type"],
)

os.makedirs(LOGS_DIR, exist_ok=True)
logging.basicConfig(
    filename=LOGGING["log_file"],
    level=logging.INFO,
    format="%(asctime)s — %(levelname)s — %(message)s",
)

from backend.routes.alerts import alerts_bp
from backend.routes.detect import detect_bp
from backend.routes.devices import devices_bp
from backend.routes.malware import malware_bp
from backend.routes.predict import predict_bp

server.register_blueprint(detect_bp)
server.register_blueprint(predict_bp)
server.register_blueprint(alerts_bp)
server.register_blueprint(malware_bp)
server.register_blueprint(devices_bp)


@server.before_request
def require_login():
    public_endpoints = {
        "home",
        "dashboard_asset",
        "health",
        "auth_status",
        "auth_login",
        "auth_logout",
    }
    if request.endpoint in public_endpoints or request.endpoint is None:
        return None
    if not session.get("authenticated"):
        return jsonify({"success": False, "error": "Authentication required"}), 401
    return None


@server.after_request
def add_security_headers(response):
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; base-uri 'self'; form-action 'self'; "
        "frame-ancestors 'none'; script-src 'self'; style-src 'self'; "
        "img-src 'self' data:; connect-src 'self'; object-src 'none'"
    )
    response.headers["Permissions-Policy"] = (
        "camera=(), microphone=(), geolocation=()"
    )
    response.headers["Cache-Control"] = "no-store"
    return response


@server.route("/", methods=["GET"])
def home():
    return send_from_directory(DASHBOARD_DIR, "index.html")


@server.route("/dashboard/<path:filename>", methods=["GET"])
def dashboard_asset(filename):
    return send_from_directory(DASHBOARD_DIR, filename)


@server.route("/health", methods=["GET"])
def health():
    return jsonify({
        "status": "healthy",
        "app": APP["name"],
        "timestamp": datetime.now().isoformat(),
    }), 200


@server.route("/auth/status", methods=["GET"])
def auth_status():
    return jsonify({"authenticated": bool(session.get("authenticated"))}), 200


@server.route("/auth/login", methods=["POST"])
def auth_login():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"success": False, "error": "Send username and password as JSON"}), 400

    username = data.get("username", "")
    password = data.get("password", "")
    if not isinstance(username, str) or not isinstance(password, str):
        return jsonify({"success": False, "error": "Invalid credentials"}), 400

    valid_username = hmac.compare_digest(username, AUTH_USERNAME)
    valid_password = hmac.compare_digest(password, AUTH_PASSWORD)
    if not (valid_username and valid_password):
        logging.warning("Rejected dashboard login attempt")
        return jsonify({"success": False, "error": "Invalid username or password"}), 401

    session.clear()
    session["authenticated"] = True
    session.permanent = True
    return jsonify({"success": True}), 200


@server.route("/auth/logout", methods=["POST"])
def auth_logout():
    session.clear()
    return jsonify({"success": True}), 200


@server.errorhandler(404)
def not_found(error):
    return jsonify({
        "error": "Route not found",
        "message": "Check /health to verify the service is running",
    }), 404


@server.errorhandler(500)
def server_error(error):
    logging.exception("Unhandled server error")
    return jsonify({"error": "Internal server error"}), 500


def print_login_instructions():
    print("Dashboard login username: {}".format(AUTH_USERNAME))
    if AUTH_PASSWORD_GENERATED:
        print("Temporary dashboard password: {}".format(AUTH_PASSWORD))
        print("Set OT_SECUREX_PASSWORD in your environment to use a persistent password.")


if __name__ == "__main__":
    from waitress import serve

    print_login_instructions()
    print("Starting {} on http://{}:{}".format(APP["name"], SERVER_HOST, SERVER_PORT))
    serve(server, host=SERVER_HOST, port=SERVER_PORT)
