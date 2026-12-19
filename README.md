# OT SecureX

OT SecureX is a local cybersecurity operations dashboard for reviewing industrial-network flow features, IDS results, model-based malware indicators, attack-prediction signals, alerts, and a sample device inventory.

## Important scope and safety notes

- The service binds to `127.0.0.1` and is intended for local evaluation. It is not configured for LAN, internet, or production OT deployment.
- The dashboard is authenticated. If `OT_SECUREX_PASSWORD` is not set, each launch generates and prints a temporary password to the server console.
- Monitoring is passive by default. Automatic IP blocking is disabled and cannot be enabled through the dashboard API. Existing block-list items are displayed as saved records only; SecureX does not modify firewall rules.
- The dashboard does not capture packets. The IDS and prediction models process flow-feature records explicitly submitted by an operator or a separately configured client.
- Malware assessment scores supplied file features. It does not upload, open, or scan a binary.
- Device status is read from the sample JSON inventory. It is not an active OT discovery or health-check service.
- The supplied training datasets are synthetic examples. Validate the models and thresholds on representative, approved data before relying on them.

## Windows quick start

Use Python 3.10 or later. Open PowerShell in this project folder:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python run.py
```

Open the printed local URL, normally `http://127.0.0.1:5000`, and sign in with username `admin` and the temporary password printed in the PowerShell window. Keep that password private. Press `Ctrl+C` to stop the service.

On first launch, missing sample datasets are generated from the scripts under `data`, and missing models are trained when no saved model exists. This can take a short while. If an existing malware classifier is present but its matching scaler/importance artifacts are missing, startup stops rather than silently replacing that classifier. Only if you intentionally want to retrain it from the bundled synthetic data, set `$env:OT_SECUREX_RETRAIN_MODELS = "1"` before running `python run.py`. If PowerShell blocks activation, use `.\.venv\Scripts\python.exe -m pip install -r requirements.txt` and `.\.venv\Scripts\python.exe run.py` without activating the environment.

To use a password you choose for a session, set it before starting:

```powershell
$env:OT_SECUREX_PASSWORD = "replace-with-a-long-unique-password"
python run.py
```

The app does not save that password. Avoid putting real secrets in scripts or source control. The default generated password and session-signing key change on restart, which signs out previous sessions.

## Dashboard functions

- **Traffic analysis:** submit an individual flow record to the saved Isolation Forest model; inspect the result and explainability rules.
- **Attack prediction:** the sliding-window predictor updates when submitted flow records are analyzed.
- **Alerts:** review, filter through the API, and resolve persisted alerts.
- **Malware feature assessment:** submit file metadata/features to the saved Random Forest model.
- **Devices:** view the local JSON inventory and inspect the configured status record.
- **Charts:** review submitted traffic volume and stored alert severity counts.

## Optional simulator

The IoT simulators explicitly submit synthetic normal/attack samples; they are not started by the dashboard. To run one, set the same password in a second PowerShell window:

```powershell
$env:OT_SECUREX_PASSWORD = "the-password-used-by-the-running-server"
python -m iot_simulation.device_simulator demo
```

Use the simulator only in this local demo environment. It creates sample telemetry and alerts, but does not block network traffic.

## Tests

Run the standard-library tests from the project root:

```powershell
python -m unittest discover -s tests -v
```

## API and deployment

API endpoints require the dashboard session cookie, except `/health` and the `/auth/*` login/session endpoints. See [docs/api_reference.md](docs/api_reference.md) for request examples.

The Flask development server is not used. The launcher serves the application with Waitress, with debug disabled, a loopback-only bind, same-origin dashboard requests, restricted CORS, and HTTP-only/Lax session cookies. Do not change the bind address or publish/forward the service port. This project still requires a separate security, reliability, and safety assessment before production use.
