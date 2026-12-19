import os
import subprocess
import sys
import threading
import time
import webbrowser
from datetime import datetime

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)

DATA_FILES = (
    os.path.join("data", "network_traffic.csv"),
    os.path.join("data", "malware_samples.csv"),
)
MODEL_FILES = (
    os.path.join("ai_engine", "saved_models", "ids_model.pkl"),
    os.path.join("ai_engine", "saved_models", "ids_scaler.pkl"),
    os.path.join("ai_engine", "saved_models", "malware_model.pkl"),
    os.path.join("ai_engine", "saved_models", "malware_scaler.pkl"),
    os.path.join("ai_engine", "saved_models", "malware_importance.pkl"),
)


def run_script(relative_path):
    environment = os.environ.copy()
    environment.setdefault("PYTHONIOENCODING", "utf-8")
    subprocess.run(
        cwd=ROOT,
        env=environment,
        check=True,
    )


def prepare_data():
    missing = [path for path in DATA_FILES
               if not os.path.exists(os.path.join(ROOT, path))]
    if not missing:
        return
    print("Generating missing training data: {}".format(", ".join(missing)))
    if not os.path.exists(os.path.join(ROOT, DATA_FILES[0])):
        run_script(os.path.join("data", "simulate_traffic.py"))
    if not os.path.exists(os.path.join(ROOT, DATA_FILES[1])):
        run_script(os.path.join("data", "simulate_malware.py"))


def prepare_models():
    missing = [path for path in MODEL_FILES
               if not os.path.exists(os.path.join(ROOT, path))]
    if not missing:
        return
    print("Training missing model artifacts: {}".format(", ".join(missing)))
    malware_model = os.path.join(
        ROOT, "ai_engine", "saved_models", "malware_model.pkl"
    )
    malware_artifacts_missing = any(
        "malware_" in os.path.basename(path) for path in missing
    )
    if (
        malware_artifacts_missing
        and os.path.exists(malware_model)
        and os.environ.get("OT_SECUREX_RETRAIN_MODELS") != "1"
    ):
        raise RuntimeError(
            "The saved malware model is missing matching artifacts. "
            "To deliberately retrain it from the bundled synthetic data, "
            "set OT_SECUREX_RETRAIN_MODELS=1 and restart."
        )
    if any("ids_" in os.path.basename(path) for path in missing):
        run_script(os.path.join("ai_engine", "train_ids.py"))
    if malware_artifacts_missing:
        run_script(os.path.join("ai_engine", "train_malware.py"))


def main():
    from backend.config import (
        APP,
        AUTH_PASSWORD,
        AUTH_PASSWORD_GENERATED,
        AUTH_USERNAME,
        SERVER_HOST,
        SERVER_PORT,
    )
    from backend.server import server
    from waitress import serve

    print("=" * 56)
    print("{} — local SOC dashboard".format(APP["name"]))
    print("Started: {}".format(datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
    print("=" * 56)

    prepare_data()
    prepare_models()

    dashboard_url = "http://{}:{}".format(SERVER_HOST, SERVER_PORT)
    print("Dashboard: {}".format(dashboard_url))
    print("Network binding: loopback only ({})".format(SERVER_HOST))
    print("Monitoring: passive; automatic IP blocking is disabled")
    print("Username: {}".format(AUTH_USERNAME))
    if AUTH_PASSWORD_GENERATED:
        print("Temporary password: {}".format(AUTH_PASSWORD))
        print("Set OT_SECUREX_PASSWORD in the environment to keep your password across runs.")
    print("Press Ctrl+C to stop the server.")

    threading.Timer(1.0, lambda: webbrowser.open(dashboard_url)).start()
    serve(server, host=SERVER_HOST, port=SERVER_PORT)


if __name__ == "__main__":
    main()
