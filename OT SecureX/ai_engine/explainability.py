# ai_engine/explainability.py
# XAI - Explainable AI Module
# Explains WHY a threat was detected in simple human language

from datetime import datetime

# ─────────────────────────────────────────
# THRESHOLDS (same as config)
# ─────────────────────────────────────────
THRESHOLDS = {
    "request_count": 200,
    "login_attempts": 5,
    "file_entropy": 5.5,
    "packet_size": 150,
    "duration_sec": 60,
}

# ─────────────────────────────────────────
# MAIN EXPLAIN FUNCTION
# ─────────────────────────────────────────
def explain_prediction(traffic_data: dict, prediction_result: dict) -> dict:
    """
    Generate human-readable explanation for a prediction
    Input:  traffic_data      → raw input features
            prediction_result → output from IDSModel.predict()
    Output: explanation dict with reasons + severity
    """
    reasons = []
    triggered_rules = []
    severity = "low"

    status = prediction_result.get("status", "normal")
    risk_score = prediction_result.get("risk_score", 0)

    # ── Check each feature ──────────────────
    req = traffic_data.get("request_count", 0)
    if req > THRESHOLDS["request_count"]:
        reasons.append(
            f"⚡ Abnormally high request count ({req} requests) "
            f"— possible DDoS attack"
        )
        triggered_rules.append("HIGH_REQUEST_COUNT")

    login = traffic_data.get("login_attempts", 0)
    if login > THRESHOLDS["login_attempts"]:
        reasons.append(
            f"🔐 Multiple failed login attempts ({login} tries) "
            f"— possible brute force attack"
        )
        triggered_rules.append("BRUTE_FORCE_DETECTED")

    entropy = traffic_data.get("file_entropy", 0)
    if entropy > THRESHOLDS["file_entropy"]:
        reasons.append(
            f"🧬 High file entropy detected ({entropy}) "
            f"— file may be encrypted or packed malware"
        )
        triggered_rules.append("HIGH_ENTROPY_FILE")

    packet = traffic_data.get("packet_size", 500)
    if packet < THRESHOLDS["packet_size"]:
        reasons.append(
            f"📦 Unusually small packet size ({packet} bytes) "
            f"— possible network flooding or scan"
        )
        triggered_rules.append("SMALL_PACKET_SIZE")

    duration = traffic_data.get("duration_sec", 0)
    if duration > THRESHOLDS["duration_sec"]:
        reasons.append(
            f"⏱️ Long connection duration ({duration}s) "
            f"— possible persistent threat or data exfiltration"
        )
        triggered_rules.append("LONG_DURATION")

    ip = traffic_data.get("ip_address", "")
    suspicious_ranges = ["10.0.0.", "172.16.0.", "10.10.0."]
    if any(ip.startswith(r) for r in suspicious_ranges):
        reasons.append(
            f"🌐 Traffic from suspicious IP range ({ip}) "
            f"— unknown or external source"
        )
        triggered_rules.append("SUSPICIOUS_IP_RANGE")

    # ── If normal but no reasons ─────────────
    if status == "normal" and not reasons:
        reasons.append("✅ All traffic parameters within normal range")
        reasons.append("✅ No suspicious patterns detected")
        reasons.append("✅ IP address is from trusted range")

    # ── Determine severity ───────────────────
    rule_count = len(triggered_rules)
    if risk_score >= 70 or rule_count >= 3:
        severity = "critical"
    elif risk_score >= 50 or rule_count == 2:
        severity = "high"
    elif risk_score >= 30 or rule_count == 1:
        severity = "medium"
    else:
        severity = "low"

    # ── Attack type guess ────────────────────
    attack_type = _guess_attack_type(triggered_rules)

    # ── Build final explanation ──────────────
    explanation = {
        "status": status,
        "severity": severity,
        "risk_score": risk_score,
        "attack_type": attack_type,
        "reasons": reasons,
        "triggered_rules": triggered_rules,
        "rule_count": rule_count,
        "summary": _build_summary(status, attack_type, severity),
        "timestamp": datetime.now().isoformat()
    }

    return explanation


# ─────────────────────────────────────────
# HELPER: Guess attack type from rules
# ─────────────────────────────────────────
def _guess_attack_type(triggered_rules: list) -> str:
    if "HIGH_REQUEST_COUNT" in triggered_rules and \
       "SMALL_PACKET_SIZE" in triggered_rules:
        return "DDoS Attack"
    elif "BRUTE_FORCE_DETECTED" in triggered_rules:
        return "Brute Force Attack"
    elif "HIGH_ENTROPY_FILE" in triggered_rules:
        return "Malware / Ransomware"
    elif "LONG_DURATION" in triggered_rules:
        return "Data Exfiltration"
    elif "SUSPICIOUS_IP_RANGE" in triggered_rules:
        return "Unauthorized Access Attempt"
    elif "HIGH_REQUEST_COUNT" in triggered_rules:
        return "DDoS / Flood Attack"
    else:
        return "Normal Traffic"


# ─────────────────────────────────────────
# HELPER: Build one-line summary
# ─────────────────────────────────────────
def _build_summary(status: str, attack_type: str, severity: str) -> str:
    if status == "normal":
        return "✅ Traffic is normal. No threats detected."
    else:
        return (
            f"🚨 {attack_type} detected! "
            f"Severity: {severity.upper()}. "
            f"Immediate review recommended."
        )


# ─────────────────────────────────────────
# MALWARE EXPLAINABILITY
# ─────────────────────────────────────────
def explain_malware(file_data: dict, malware_result: dict) -> dict:
    """
    Explain why a file was flagged as malware
    """
    reasons = []

    entropy = file_data.get("entropy", 0)
    if entropy > 5.5:
        reasons.append(
            f"🧬 Very high entropy ({entropy}) "
            f"— file appears encrypted or obfuscated"
        )

    if file_data.get("has_base64", 0) == 1:
        reasons.append(
            "📝 Base64 encoded content found "
            "— common in malware to hide payloads"
        )

    if file_data.get("is_packed", 0) == 1:
        reasons.append(
            "📦 File is packed/compressed "
            "— malware often packs itself to avoid detection"
        )

    if file_data.get("has_suspicious_strings", 0) == 1:
        reasons.append(
            "⚠️ Suspicious strings detected "
            "— contains keywords like cmd.exe, regedit, etc."
        )

    imports = file_data.get("num_imports", 0)
    if imports < 5:
        reasons.append(
            f"🔗 Very few imports ({imports}) "
            f"— malware often minimizes imports to stay hidden"
        )

    if not reasons:
        reasons.append("✅ File appears clean and safe")

    return {
        "status": malware_result.get("status", "benign"),
        "confidence": malware_result.get("confidence", 0),
        "reasons": reasons,
        "summary": (
            f"🦠 File flagged as malware with "
            f"{malware_result.get('malware_probability', 0)}% probability"
            if malware_result.get("is_malware")
            else "✅ File is clean. No malware indicators found."
        ),
        "timestamp": datetime.now().isoformat()
    }