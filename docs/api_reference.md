# API reference

The local API is served from `http://127.0.0.1:5000`. The service binds to loopback only. Except for `/health` and the authentication endpoints, routes require a successful login and the resulting session cookie.

## Authentication

Sign in to receive a session cookie:

```powershell
Invoke-RestMethod -Method Post `
  -Uri http://127.0.0.1:5000/auth/login `
  -ContentType application/json `
  -Body '{"username":"admin","password":"<password printed by run.py>"}' `
  -SessionVariable securex
```

Use the session for authenticated calls:

```powershell
Invoke-RestMethod -Uri http://127.0.0.1:5000/alerts -WebSession $securex
```

`POST /auth/logout` clears the session. `GET /auth/status` reports whether the current session is authenticated. Do not expose or forward this local service.

## Endpoints

| Method | Path | Purpose |
|---|---|---|
| GET | `/health` | Unauthenticated service health status |
| POST | `/detect` | Analyze one traffic-feature record and create an alert for an anomaly |
| GET | `/detect/status` | IDS status |
| GET | `/detect/test` | Run an explicit sample IDS evaluation |
| POST | `/predict` | Update the sliding window and calculate attack risk |
| GET | `/predict/status` | Predictor status |
| GET | `/predict/test` | Add explicit samples to the prediction window |
| GET | `/predict/history` | Recent prediction history |
| POST | `/predict/reset` | Clear the prediction window |
| GET | `/alerts` | Read alerts; optional `severity`, `status`, and `limit` query parameters |
| GET | `/alerts/stats` | Alert and passive-prevention statistics |
| POST | `/alerts/resolve/<alert_id>` | Resolve one alert |
| POST | `/alerts/clear` | Clear saved alert history |
| GET | `/alerts/blocked` | Read saved legacy blocked-IP records |
| POST | `/alerts/unblock/<ip_address>` | Remove a saved record; this does not change firewall state |
| POST | `/alerts/mode` | Accepts only `{"auto": false}`; active blocking cannot be enabled |
| POST | `/malware` | Assess submitted file features with the malware model |
| GET | `/malware/status` | Malware model status |
| GET | `/malware/test` | Run fixed sample feature assessments |
| GET | `/malware/features` | Return the model's feature importance |
| GET | `/devices` | Read the configured device inventory |
| GET | `/devices/<device_id>` | Read one inventory record |
| GET | `/devices/stats` | Summarize inventory records |
| POST | `/devices/ping` | Return the inventory's configured online/offline value; this is not a network ping |
| POST | `/devices/update` | Update an inventory record |

### Detection request

```json
{
  "ip_address": "192.168.1.10",
  "request_count": 24,
  "packet_size": 512,
  "login_attempts": 0,
  "file_entropy": 2.4,
  "duration_sec": 12,
  "protocol": "TCP"
}
```

`POST /predict` accepts the traffic fields and an optional boolean `is_alert`. `POST /malware` accepts `file_name`, `file_size_kb`, `entropy`, `has_base64`, `num_imports`, `num_sections`, `is_packed`, and `has_suspicious_strings`.

All prediction outputs are model/heuristic results and should be treated as triage signals, not as confirmation of an incident or a malware verdict.
