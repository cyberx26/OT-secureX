# Local demo walkthrough

This walkthrough uses the local authenticated dashboard. It does not capture packets or block traffic.

1. Follow the [Windows quick start](../README.md#windows-quick-start) and keep the server console open.
2. Open `http://127.0.0.1:5000` and sign in with the username and password printed by the launcher.
3. In **Traffic analysis**, submit a baseline flow record. The result is produced by the saved IDS model; the prediction window is updated with the same record.
4. Change traffic values (for example, requests, packet size, or login failures) and submit another record. Review any resulting explanation and alert. Model outcomes depend on the trained model and feature values.
5. In **Threat alerts**, inspect the alert details and use **Resolve** to mark a reviewed item resolved. This changes the local alert record only.
6. In **Malware feature assessment**, submit feature values for a hypothetical file. This is a feature-based model assessment, not an executable scan.
7. In **Device status**, select an inventory row to display its configured status. This does not send an active network ping.
8. If you want synthetic sensor traffic, run `python -m iot_simulation.device_simulator demo` from a second PowerShell session with `OT_SECUREX_PASSWORD` set to the same value as the server. This is an explicit simulation that submits sample traffic and may create alerts.

The dashboard operates in passive mode throughout. Its saved block-list entries are historical records and do not represent firewall state.
