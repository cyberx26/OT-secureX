# OT SecureX

OT SecureX is a local cybersecurity operations dashboard for reviewing industrial-network flow features, IDS results, model-based malware indicators, attack-prediction signals, alerts, and a sample device inventory.

## Important scope and safety notes

- Monitoring is passive by default. Automatic IP blocking is disabled and cannot be enabled through the dashboard API. Existing block-list items are displayed as saved records only; SecureX does not modify firewall rules.
- The dashboard does not capture packets. The IDS and prediction models process flow-feature records explicitly submitted by an operator or a separately configured client.
- Malware assessment scores supplied file features. It does not upload, open, or scan a binary.
- Device status is read from the sample JSON inventory. It is not an active OT discovery or health-check service.
- The supplied training datasets are synthetic examples. Validate the models and thresholds on representative, approved data before relying on them.

## Dashboard functions

- **Traffic analysis:** submit an individual flow record to the saved Isolation Forest model; inspect the result and explainability rules.
- **Attack prediction:** the sliding-window predictor updates when submitted flow records are analyzed.
- **Alerts:** review, filter through the API, and resolve persisted alerts.
- **Malware feature assessment:** submit file metadata/features to the saved Random Forest model.
- **Devices:** view the local JSON inventory and inspect the configured status record.
- **Charts:** review submitted traffic volume and stored alert severity counts.


Use the simulator only in this local demo environment. It creates sample telemetry and alerts, but does not block network traffic.


