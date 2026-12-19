import os

from backend.config import BASE_DIR
from ips_engine.alert_manager import AlertManager
from ips_engine.prevention import PreventionEngine

IPS_DIR = os.path.join(BASE_DIR, "ips_engine")

alert_manager = AlertManager(os.path.join(IPS_DIR, "alerts.json"))
prevention = PreventionEngine(os.path.join(IPS_DIR, "blocked_ips.json"))
