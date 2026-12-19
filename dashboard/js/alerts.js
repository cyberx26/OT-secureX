function renderAlerts(alerts) {
  const feed = document.getElementById("alertsFeed");
  const active = alerts.filter(alert => alert.status === "active").length;
  document.getElementById("activeAlertCount").textContent = String(active);
  document.getElementById("alertQueueCount").textContent = `${active} active`;

  if (!alerts.length) {
    feed.innerHTML = '<p class="no-alerts">No alerts recorded. Submit flow records to begin analysis.</p>';
    return;
  }

  feed.innerHTML = alerts.map(alert => {
    const severity = escapeHTML(alert.severity);
    const action = escapeHTML(alert.action_taken);
    const alertId = escapeHTML(alert.alert_id);
    return `<article class="alert-item ${severity} ${alert.status === "resolved" ? "resolved" : ""}">
      <div class="alert-header">
        <span class="alert-type">${escapeHTML(alert.attack_type)}</span>
        <time class="alert-time">${escapeHTML(formatTime(alert.timestamp))}</time>
      </div>
      <div class="alert-body">
        <span class="alert-ip">${escapeHTML(alert.ip_address)}</span>
        <span class="alert-severity ${severity}">${severity}</span>
        <span class="alert-action ${action.toLowerCase()}">${action}</span>
        <span class="alert-risk">Risk ${escapeHTML(alert.risk_score)}/100</span>
      </div>
      <p class="alert-summary">${escapeHTML(alert.summary)}</p>
      <div class="alert-controls">
        <span class="alert-id">${alertId} · ${escapeHTML(alert.status)}</span>
        ${alert.status === "active" ? `<button class="button quiet resolve-alert" data-alert-id="${alertId}" type="button">Resolve</button>` : ""}
      </div>
    </article>`;
  }).join("");

  feed.querySelectorAll(".resolve-alert").forEach(button => {
    button.addEventListener("click", () => resolveAlert(button.dataset.alertId));
  });
}

async function resolveAlert(alertId) {
  try {
    const result = await API.resolveAlert(alertId);
    if (result.success) {
      showToast("Alert marked as resolved.", "success");
      await refreshAlerts();
      await updateStatsCards();
    } else {
      showToast(result.message || "Could not resolve alert.", "error");
    }
  } catch (error) {
    console.error("Resolve alert request failed:", error);
    showToast("Could not reach the service.", "error");
  }
}

async function refreshAlerts() {
  const data = await API.getAlerts(100);
  if (data.success && Array.isArray(data.alerts)) renderAlerts(data.alerts);
}

async function updateStatsCards() {
  const stats = await API.getAlertStats();
  if (!stats.success) return;

  document.getElementById("totalAlerts").textContent =
    String(stats.alerts?.total_alerts || 0);
  updateThreatChart(stats);
  renderBlockedIPs(stats.blocked_ips || []);
}

function renderBlockedIPs(entries) {
  const list = document.getElementById("blockedList");
  document.getElementById("blockedCount").textContent = String(entries.length);
  if (!entries.length) {
    list.innerHTML = '<p class="no-data">No saved entries.</p>';
    return;
  }

  list.innerHTML = entries.map(entry => `
    <div class="blocked-item">
      <div><div class="blocked-ip">${escapeHTML(entry.ip_address)}</div>
      <div class="blocked-reason">${escapeHTML(entry.reason)} · risk ${escapeHTML(entry.risk_score)}</div></div>
      <button class="button quiet remove-block-record" data-ip="${escapeHTML(entry.ip_address)}" type="button">Remove record</button>
    </div>`).join("");
  list.querySelectorAll(".remove-block-record").forEach(button => {
    button.addEventListener("click", () => removeBlockRecord(button.dataset.ip));
  });
}

async function removeBlockRecord(ip) {
  try {
    const result = await API.unblockIP(ip);
    if (result.success) {
      showToast("Saved record removed; no firewall action was taken.", "success");
      await updateStatsCards();
    } else {
      showToast(result.message || "Could not remove record.", "error");
    }
  } catch (error) {
    console.error("Removing saved block record failed:", error);
  }
}

function updatePrediction(result) {
  const risk = ["low", "medium", "high", "critical"].includes(result.risk_level)
    ? result.risk_level
    : "low";
  const panel = document.getElementById("predictionStatus");
  panel.className = `prediction-status ${risk}`;
  panel.querySelector(".pred-icon").textContent = result.attack_predicted ? "!" : "✓";
  panel.querySelector(".pred-text strong").textContent =
    result.attack_predicted ? "Elevated activity predicted" : "No near-term attack predicted";
  panel.querySelector(".pred-text span").textContent = `Risk level: ${risk.toUpperCase()}`;
  panel.querySelector(".pred-score").textContent = `${result.confidence || 0}%`;
  document.getElementById("predScore").textContent = `${result.confidence || 0}%`;

  const reasons = document.getElementById("predReasons");
  reasons.replaceChildren();
  (result.reasons || []).forEach(reason => {
    const item = document.createElement("p");
    item.textContent = reason;
    reasons.appendChild(item);
  });

  const riskCard = document.getElementById("riskLevel");
  riskCard.textContent = risk.toUpperCase();
  riskCard.className = `stat-number risk-${risk}`;
}

async function scanFile(event) {
  event.preventDefault();
  const form = event.currentTarget;
  if (!form.reportValidity()) return;
  const resultBox = document.getElementById("scannerResult");
  resultBox.textContent = "Assessing supplied feature values…";

  const fileData = {
    file_name: document.getElementById("fileName").value.trim() || "unnamed",
    file_size_kb: Number(document.getElementById("fileSize").value),
    entropy: Number(document.getElementById("fileEntropy").value),
    num_imports: Number(document.getElementById("numImports").value),
    num_sections: Number(document.getElementById("numSections").value),
    is_packed: Number(document.getElementById("isPacked").value),
    has_base64: Number(document.getElementById("hasBase64").value),
    has_suspicious_strings: Number(document.getElementById("hasSuspicious").value)
  };

  try {
    const result = await API.scanMalware(fileData);
    if (!result.success) {
      resultBox.textContent = result.message || result.error || "Feature assessment failed.";
      return;
    }
    resultBox.replaceChildren();
    const status = document.createElement("strong");
    status.className = result.detection.is_malware ? "result-status malware" : "result-status benign";
    status.textContent = result.detection.is_malware ? "Model flags suspicious features" : "No malware pattern predicted";
    const detail = document.createElement("p");
    detail.textContent = `${fileData.file_name} · confidence ${result.detection.confidence}% · malware probability ${result.detection.malware_probability}%`;
    resultBox.append(status, detail);
    (result.explanation.reasons || []).forEach(reason => {
      const item = document.createElement("p");
      item.className = "result-reason";
      item.textContent = reason;
      resultBox.appendChild(item);
    });
  } catch (error) {
    console.error("File feature assessment failed:", error);
    resultBox.textContent = "Assessment request failed. Check service status and retry.";
  }
}

function formatTime(timestamp) {
  const date = new Date(timestamp);
  return Number.isNaN(date.getTime()) ? "" : date.toLocaleTimeString();
}

function showToast(message, type = "success") {
  document.querySelector(".toast")?.remove();
  const toast = document.createElement("div");
  toast.className = `toast ${type}`;
  toast.setAttribute("role", "status");
  toast.textContent = message;
  document.body.appendChild(toast);
  setTimeout(() => toast.remove(), 3500);
}
