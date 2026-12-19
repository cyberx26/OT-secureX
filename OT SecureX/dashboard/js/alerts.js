// dashboard/js/alerts.js
// Live Alert Feed & Notification System

// ─────────────────────────────────────────
// RENDER ALERTS FEED
// ─────────────────────────────────────────
function renderAlerts(alerts) {
  const feed = document.getElementById("alertsFeed");
  const countBadge = document.getElementById(
    "activeAlertCount"
  );

  if (!alerts || alerts.length === 0) {
    feed.innerHTML = `
      <div class="no-alerts">
        ✅ No alerts yet — system monitoring...
      </div>`;
    countBadge.textContent = "0";
    return;
  }

  // Update count badge
  const activeCount = alerts.filter(
    a => a.status === "active"
  ).length;
  countBadge.textContent = activeCount;

  // Render each alert
  feed.innerHTML = alerts.map(alert => `
    <div class="alert-item ${alert.severity}"
         onclick="resolveAlert('${alert.alert_id}')">

      <div class="alert-header">
        <span class="alert-type">
          ${getAttackIcon(alert.attack_type)}
          ${alert.attack_type}
        </span>
        <span class="alert-time">
          ${formatTime(alert.timestamp)}
        </span>
      </div>

      <div class="alert-body">
        <span class="alert-ip">
          ${alert.ip_address}
        </span>
        <span class="alert-severity ${alert.severity}">
          ${alert.severity}
        </span>
        <span class="alert-action ${
          alert.action_taken.toLowerCase()
        }">
          ${alert.action_taken}
        </span>
        <span class="alert-risk">
          Risk: ${alert.risk_score}/100
        </span>
      </div>

      <div class="alert-summary">
        ${alert.summary}
      </div>

      <div class="alert-id">
        ID: ${alert.alert_id} •
        ${alert.status === "active"
          ? "🔴 Active — click to resolve"
          : "✅ Resolved"}
      </div>

    </div>
  `).join("");
}

// ─────────────────────────────────────────
// RESOLVE ALERT
// ─────────────────────────────────────────
async function resolveAlert(alertId) {
  const result = await API.resolveAlert(alertId);
  if (result && result.success) {
    showToast("✅ Alert resolved!", "success");
    await refreshAlerts();
  }
}

// ─────────────────────────────────────────
// REFRESH ALERTS
// ─────────────────────────────────────────
async function refreshAlerts() {
  const data = await API.getAlerts(20);
  if (data && data.alerts) {
    renderAlerts(data.alerts);
  }
}

// ─────────────────────────────────────────
// UPDATE STATS CARDS
// ─────────────────────────────────────────
async function updateStatsCards() {
  const stats = await API.getAlertStats();
  if (!stats) return;

  // Total alerts
  const totalEl = document.getElementById("totalAlerts");
  if (totalEl) {
    totalEl.textContent =
      stats.alerts?.total_alerts || 0;
  }

  // Blocked IPs
  const blockedEl = document.getElementById("blockedIPs");
  if (blockedEl) {
    blockedEl.textContent =
      stats.prevention?.total_blocked || 0;
  }

  // Update threat chart
  updateThreatChart(stats);

  // Update blocked list
  renderBlockedIPs(stats.blocked_ips || []);

  return stats;
}

// ─────────────────────────────────────────
// RENDER BLOCKED IPs
// ─────────────────────────────────────────
function renderBlockedIPs(blockedIPs) {
  const list  = document.getElementById("blockedList");
  const count = document.getElementById("blockedCount");

  if (!list) return;

  count.textContent = blockedIPs.length;

  if (blockedIPs.length === 0) {
    list.innerHTML =
      `<p class="no-data">No IPs blocked yet</p>`;
    return;
  }

  list.innerHTML = blockedIPs.map(item => `
    <div class="blocked-item">
      <div>
        <div class="blocked-ip">
          🛑 ${item.ip_address}
        </div>
        <div class="blocked-reason">
          ${item.reason} •
          Risk: ${item.risk_score}/100
        </div>
      </div>
      <button
        onclick="unblockIP('${item.ip_address}')"
        style="
          background : rgba(0,255,136,0.1);
          border     : 1px solid #00ff88;
          color      : #00ff88;
          padding    : 3px 8px;
          border-radius: 4px;
          cursor     : pointer;
          font-size  : 10px;
        ">
        Unblock
      </button>
    </div>
  `).join("");
}

// ─────────────────────────────────────────
// UNBLOCK IP
// ─────────────────────────────────────────
async function unblockIP(ip) {
  const result = await API.unblockIP(ip);
  if (result && result.success) {
    showToast(`✅ ${ip} unblocked!`, "success");
    await updateStatsCards();
  } else {
    showToast(`❌ Failed to unblock ${ip}`, "error");
  }
}

// ─────────────────────────────────────────
// TOGGLE PREVENTION MODE
// ─────────────────────────────────────────
async function toggleMode() {
  const toggle    = document.getElementById("modeToggle");
  const label     = document.getElementById("modeLabel");
  const desc      = document.getElementById("modeDesc");
  const isAuto    = toggle.checked;

  const result = await API.setMode(isAuto);

  if (result && result.success) {
    if (isAuto) {
      label.textContent = "AUTO MODE";
      label.style.color = "#00ff88";
      desc.textContent  =
        "System blocks threats automatically";
      showToast("🤖 Auto mode enabled!", "success");
    } else {
      label.textContent = "MANUAL MODE";
      label.style.color = "#ffd700";
      desc.textContent  =
        "Manual review required for each threat";
      showToast("👤 Manual mode enabled!", "warning");
    }
  }
}

// ─────────────────────────────────────────
// UPDATE PREDICTION PANEL
// ─────────────────────────────────────────
async function updatePrediction(trafficData) {
  const result = await API.getPrediction(trafficData);
  if (!result) return;

  const panel  = document.getElementById(
    "predictionStatus"
  );
  const score  = document.getElementById("predScore");
  const reasons = document.getElementById("predReasons");
  const riskEl = document.getElementById("riskLevel");

  if (!panel) return;

  const risk       = result.risk_level || "low";
  const confidence = result.confidence || 0;
  const predicted  = result.attack_predicted;

  // Update status panel
  panel.className = `prediction-status ${risk}`;
  score.textContent = `${confidence}%`;

  // Update icon and text
  panel.innerHTML = `
    <div class="pred-icon">
      ${predicted ? "🚨" : "✅"}
    </div>
    <div class="pred-text">
      <strong>
        ${predicted
          ? "⚠️ Attack Predicted!"
          : "✅ System Stable"}
      </strong>
      <span>
        Risk Level: ${risk.toUpperCase()}
      </span>
    </div>
    <div class="pred-score">${confidence}%</div>
  `;

  // Update reasons
  if (result.reasons && result.reasons.length > 0) {
    reasons.innerHTML = result.reasons
      .map(r => `<p>${r}</p>`)
      .join("");
  }

  // Update risk card
  if (riskEl) {
    riskEl.textContent = risk.toUpperCase();
    riskEl.style.color = getRiskColor(risk);
  }
}

// ─────────────────────────────────────────
// SCAN FILE (Malware Scanner)
// ─────────────────────────────────────────
async function scanFile() {
  const resultBox = document.getElementById(
    "scannerResult"
  );
  resultBox.innerHTML =
    `<div class="scan-placeholder">🔄 Scanning...</div>`;

  const fileData = {
    file_name : document.getElementById(
      "fileName").value || "unknown.exe",
    file_size_kb: parseInt(
      document.getElementById("fileSize").value) || 100,
    entropy     : parseFloat(
      document.getElementById(
        "fileEntropy").value) || 2.0,
    is_packed   : parseInt(
      document.getElementById("isPacked").value),
    has_base64  : parseInt(
      document.getElementById("hasBase64").value),
    has_suspicious_strings: parseInt(
      document.getElementById("hasSuspicious").value),
    num_imports  : 10,
    num_sections : 4
  };

  const result = await API.scanMalware(fileData);

  if (!result) {
    resultBox.innerHTML = `
      <div class="scan-placeholder">
        ❌ Scan failed — check server connection
      </div>`;
    return;
  }

  const isMalware = result.detection?.is_malware;
  const confidence = result.detection?.confidence;
  const reasons   = result.explanation?.reasons || [];

  resultBox.innerHTML = `
    <div class="scan-result-box">
      <div class="result-status ${
        isMalware ? "malware" : "benign"
      }">
        ${isMalware
          ? "🦠 MALWARE DETECTED!"
          : "✅ FILE IS CLEAN"}
      </div>
      <div style="
        font-size  : 13px;
        color      : #94a3b8;
        margin-bottom: 12px;
      ">
        Confidence: <strong
          style="color:#e2e8f0">
          ${confidence}%
        </strong>
        &nbsp;|&nbsp;
        File: <strong
          style="color:#00d4ff">
          ${fileData.file_name}
        </strong>
      </div>
      ${reasons.map(r => `
        <div class="result-reason">${r}</div>
      `).join("")}
    </div>
  `;

  showToast(
    isMalware
      ? "🦠 Malware detected!"
      : "✅ File is clean!",
    isMalware ? "error" : "success"
  );
}

// ─────────────────────────────────────────
// HELPER: Get attack icon
// ─────────────────────────────────────────
function getAttackIcon(attackType) {
  const icons = {
    "DDoS Attack"               : "⚡",
    "Brute Force Attack"        : "🔐",
    "Malware / Ransomware"      : "🦠",
    "Data Exfiltration"         : "📤",
    "Unauthorized Access Attempt": "🚷",
    "Normal Traffic"            : "✅"
  };
  return icons[attackType] || "🚨";
}

// ─────────────────────────────────────────
// HELPER: Format timestamp
// ─────────────────────────────────────────
function formatTime(timestamp) {
  if (!timestamp) return "";
  const d = new Date(timestamp);
  return d.toLocaleTimeString(
    [], { hour: "2-digit",
          minute: "2-digit",
          second: "2-digit" }
  );
}

// ─────────────────────────────────────────
// HELPER: Get risk color
// ─────────────────────────────────────────
function getRiskColor(risk) {
  const colors = {
    critical : "#ff3366",
    high     : "#ff8c00",
    medium   : "#ffd700",
    low      : "#00ff88"
  };
  return colors[risk] || "#00ff88";
}

// ─────────────────────────────────────────
// SHOW TOAST NOTIFICATION
// ─────────────────────────────────────────
function showToast(message, type = "success") {
  // Remove existing toast
  const existing = document.querySelector(".toast");
  if (existing) existing.remove();

  const toast = document.createElement("div");
  toast.className = `toast ${type}`;
  toast.textContent = message;
  document.body.appendChild(toast);

  // Auto remove after 3 seconds
  setTimeout(() => toast.remove(), 3000);
}