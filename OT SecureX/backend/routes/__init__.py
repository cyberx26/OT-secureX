# backend/routes/__init__.py
# Registers all route blueprints for the Flask server

from .detect import detect_bp
from .predict import predict_bp
from .alerts import alerts_bp
from .malware import malware_bp
from .devices import devices_bp

# All blueprints in one list
# server.py imports this to register all routes
all_blueprints = [
    detect_bp,
    predict_bp,
    alerts_bp,
    malware_bp,
    devices_bp
]

__all__ = [
    "detect_bp",
    "predict_bp",
    "alerts_bp",
    "malware_bp",
    "devices_bp",
    "all_blueprints"
]

print("✅ All route blueprints loaded")