"use strict";

const STORAGE_KEY = "ot-securex-static-demo-alerts-v1";
const seedAlerts = [
  {
    id: "SX-2048",
    title: "Repeated authentication failures",
    source: "10.24.8.19",
    severity: "high",
    detected: "4 min ago",
    status: "Investigating",
    glyph: "⌑"
  },
  {
    id: "SX-2047",
    title: "Unusual outbound traffic",
    source: "192.168.10.44",
    severity: "critical",
    detected: "18 min ago",
    status: "Open",
    glyph: "↗"
  },
  {
    id: "SX-2046",
    title: "PLC configuration changed",
    source: "10.24.3.12",
    severity: "medium",
    detected: "42 min ago",
    status: "Open",
    glyph: "⚙"
  },
  {
    id: "SX-2045",
    title: "New device on segment",
    source: "192.168.12.86",
    severity: "low",
    detected: "1 hr ago",
    status: "Resolved",
    glyph: "+"
  }
];

const chartRanges = {
  "24h": {
    labels: ["00", "02", "04", "06", "08", "10", "12", "14", "16", "18", "20", "22"],
    normal: [22, 30, 25, 38, 35, 44, 37, 52, 48, 62, 54, 68],
    flagged: [5, 9, 6, 12, 8, 15, 11, 19, 13, 23, 18, 27]
  },
  "7d": {
    labels: ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
    normal: [36, 44, 40, 58, 52, 62, 68],
    flagged: [8, 12, 10, 18, 14, 22, 27]
  },
  "30d": {
    labels: ["W1", "W2", "W3", "W4"],
    normal: [42, 48, 57, 68],
    flagged: [10, 13, 18, 27]
  }
};

let alerts = loadAlerts();
let activeRange = "24h";
let toastTimer;

function loadAlerts() {
  try {
    const saved = localStorage.getItem(STORAGE_KEY);
    if (!saved) return seedAlerts.map(alert => ({ ...alert }));
    const parsed = JSON.parse(saved);
    if (!Array.isArray(parsed)) return seedAlerts.map(alert => ({ ...alert }));
    return parsed.filter(alert =>
      alert && typeof alert.id === "string" &&
      typeof alert.title === "string" &&
      ["critical", "high", "medium", "low"].includes(alert.severity) &&
      ["Open", "Investigating", "Resolved"].includes(alert.status)
    );
  } catch (error) {
    return seedAlerts.map(alert => ({ ...alert }));
  }
}

function saveAlerts() {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(alerts));
    return true;
  } catch (error) {
    showToast("Browser storage is unavailable; changes will not persist after reload.");
    return false;
  }
}

function startClock() {
  const clock = document.getElementById("clock");
  const update = () => {
    clock.textContent = new Date().toLocaleTimeString([], {
      hour: "2-digit",
      minute: "2-digit",
      second: "2-digit"
    });
  };
  update();
  window.setInterval(update, 1000);
}

function renderAlerts() {
  const tableBody = document.getElementById("alertRows");
  const filter = document.getElementById("alertFilter").value;
  const filtered = alerts.filter(alert => filter === "all" || alert.severity === filter);
  tableBody.replaceChildren();

  if (!filtered.length) {
    const row = document.createElement("tr");
    const cell = document.createElement("td");
    cell.colSpan = 6;
    cell.className = "empty-state";
    cell.textContent = "No sample alerts match this filter.";
    row.appendChild(cell);
    tableBody.appendChild(row);
  }

  filtered.forEach(alert => {
    const row = document.createElement("tr");
    const titleCell = document.createElement("td");
    const title = document.createElement("span");
    title.className = "alert-title";
    const glyph = document.createElement("span");
    glyph.className = "alert-symbol";
    glyph.textContent = alert.glyph || "◇";
    const titleText = document.createElement("span");
    titleText.textContent = alert.title;
    title.append(glyph, titleText);
    titleCell.appendChild(title);

    const sourceCell = document.createElement("td");
    const source = document.createElement("span");
    source.className = "source-ip";
    source.textContent = alert.source;
    sourceCell.appendChild(source);

    const severityCell = document.createElement("td");
    const severity = document.createElement("span");
    severity.className = `severity-tag severity-${alert.severity}`;
    severity.textContent = alert.severity;
    severityCell.appendChild(severity);

    const detectedCell = document.createElement("td");
    detectedCell.textContent = alert.detected;

    const statusCell = document.createElement("td");
    const status = document.createElement("span");
    status.className = `status-tag status-${alert.status.toLowerCase()}`;
    status.textContent = alert.status;
    statusCell.appendChild(status);

    const actionCell = document.createElement("td");
    if (alert.status !== "Resolved") {
      const action = document.createElement("button");
      action.className = "row-action";
      action.type = "button";
      action.textContent = "···";
      action.setAttribute("aria-label", `Resolve demo alert ${alert.id}`);
      action.title = "Mark sample alert resolved";
      action.addEventListener("click", () => resolveAlert(alert.id));
      actionCell.appendChild(action);
    } else {
      actionCell.textContent = "—";
    }

    row.append(titleCell, sourceCell, severityCell, detectedCell, statusCell, actionCell);
    tableBody.appendChild(row);
  });

  const active = alerts.filter(alert => alert.status !== "Resolved").length;
  document.getElementById("visibleAlertCount").textContent =
    String(filtered.length).padStart(2, "0");
  document.getElementById("metricIncidents").textContent =
    String(active).padStart(2, "0");
  document.querySelectorAll(".alert-count").forEach(count => {
    count.textContent = String(active).padStart(2, "0");
  });
  document.getElementById("alertFooter").textContent =
    `Showing ${filtered.length} illustrative ${filtered.length === 1 ? "alert" : "alerts"}`;
}

function resolveAlert(id) {
  const target = alerts.find(alert => alert.id === id);
  if (!target || target.status === "Resolved") return;
  target.status = "Resolved";
  saveAlerts();
  renderAlerts();
  showToast(`${id} marked resolved in this browser demo.`);
}

function addDemoAlert() {
  const count = alerts.filter(alert => alert.id.startsWith("DEMO-")).length + 1;
  const samples = [
    { title: "Unusual protocol activity", severity: "medium", glyph: "⌁" },
    { title: "Sample login anomaly", severity: "high", glyph: "⌑" },
    { title: "Unrecognized device signal", severity: "low", glyph: "+" }
  ];
  const sample = samples[(count - 1) % samples.length];
  alerts.unshift({
    id: `DEMO-${String(count).padStart(3, "0")}`,
    title: sample.title,
    source: "10.24.0.18",
    severity: sample.severity,
    detected: "Just now",
    status: "Open",
    glyph: sample.glyph
  });
  saveAlerts();
  renderAlerts();
  showToast("Synthetic demo event added. No live system was contacted.");
}

function runFlowEstimate(event) {
  event.preventDefault();
  const form = event.currentTarget;
  if (!form.reportValidity()) return;

  const formData = new FormData(form);
  const requests = Number(formData.get("requests"));
  const logins = Number(formData.get("logins"));
  const packet = Number(formData.get("packet"));
  const entropy = Number(formData.get("entropy"));
  const signals = [
    requests > 200,
    logins > 5,
    packet > 0 && packet < 150,
    entropy > 5.5
  ].filter(Boolean).length;

  let level = "Low";
  let detail = "Few sample threshold indicators. This is not a detection verdict.";
  let resultClass = "";
  if (signals >= 3) {
    level = "High";
    detail = "Several sample thresholds were exceeded. Review the underlying telemetry.";
    resultClass = "result-high";
  } else if (signals >= 1) {
    level = "Moderate";
    detail = "At least one sample threshold was exceeded. Review context before acting.";
    resultClass = "result-warning";
  }

  const result = document.getElementById("flowResult");
  result.className = `tool-result ${resultClass}`;
  result.textContent = `Illustrative ${level} risk · ${signals} of 4 sample thresholds met. ${detail}`;
}

function drawTrafficChart() {
  const canvas = document.getElementById("trafficChart");
  if (!canvas) return;
  const bounds = canvas.getBoundingClientRect();
  if (!bounds.width) return;
  const ratio = window.devicePixelRatio || 1;
  const width = Math.round(bounds.width);
  const height = 190;
  canvas.width = width * ratio;
  canvas.height = height * ratio;
  const ctx = canvas.getContext("2d");
  ctx.setTransform(ratio, 0, 0, ratio, 0, 0);
  ctx.clearRect(0, 0, width, height);

  const range = chartRanges[activeRange];
  const left = 34;
  const right = width - 8;
  const top = 10;
  const bottom = height - 23;
  const gridColor = getComputedStyle(document.documentElement).getPropertyValue("--line-soft").trim();
  const mutedColor = getComputedStyle(document.documentElement).getPropertyValue("--faint").trim();
  const cyan = getComputedStyle(document.documentElement).getPropertyValue("--cyan").trim();
  const violet = getComputedStyle(document.documentElement).getPropertyValue("--violet").trim();

  ctx.font = "8px Segoe UI, sans-serif";
  ctx.textBaseline = "middle";
  ctx.lineWidth = 1;
  for (let tick = 0; tick <= 4; tick += 1) {
    const y = bottom - (bottom - top) * tick / 4;
    ctx.beginPath();
    ctx.moveTo(left, y);
    ctx.lineTo(right, y);
    ctx.strokeStyle = gridColor;
    ctx.stroke();
    ctx.fillStyle = mutedColor;
    ctx.textAlign = "right";
    ctx.fillText(String(tick * 25), left - 8, y);
  }

  const xAt = index => range.labels.length === 1
    ? (left + right) / 2
    : left + index * (right - left) / (range.labels.length - 1);
  const yAt = value => bottom - (value / 100) * (bottom - top);

  [
    { values: range.normal, color: cyan, fill: "rgba(75, 212, 200, .08)" },
    { values: range.flagged, color: violet, fill: "rgba(156, 141, 245, .06)" }
  ].forEach(series => {
    ctx.beginPath();
    series.values.forEach((value, index) => {
      const x = xAt(index);
      const y = yAt(value);
      if (index === 0) ctx.moveTo(x, y);
      else ctx.lineTo(x, y);
    });
    ctx.strokeStyle = series.color;
    ctx.lineWidth = 1.8;
    ctx.stroke();
    series.values.forEach((value, index) => {
      ctx.beginPath();
      ctx.arc(xAt(index), yAt(value), 2.3, 0, Math.PI * 2);
      ctx.fillStyle = series.color;
      ctx.fill();
    });
  });

  ctx.fillStyle = mutedColor;
  ctx.textAlign = "center";
  ctx.textBaseline = "alphabetic";
  range.labels.forEach((label, index) => {
    const skip = range.labels.length > 9 && index % 2 !== 0;
    if (!skip) ctx.fillText(label, xAt(index), height - 5);
  });
}

function drawSeverityChart() {
  const canvas = document.getElementById("severityChart");
  if (!canvas) return;
  const bounds = canvas.getBoundingClientRect();
  if (!bounds.width) return;
  const ratio = window.devicePixelRatio || 1;
  const width = Math.round(bounds.width);
  const height = Math.round(bounds.height);
  canvas.width = width * ratio;
  canvas.height = height * ratio;
  const ctx = canvas.getContext("2d");
  ctx.setTransform(ratio, 0, 0, ratio, 0, 0);
  ctx.clearRect(0, 0, width, height);

  const values = [4, 8, 12, 18];
  const colors = ["#f27687", "#ee9b6b", "#f0b858", "#5ecdb2"];
  const total = values.reduce((sum, value) => sum + value, 0);
  const centerX = width / 2;
  const centerY = height / 2;
  const radius = Math.min(width, height) * .39;
  const lineWidth = Math.max(12, Math.min(17, width * .11));
  let start = -Math.PI / 2;

  values.forEach((value, index) => {
    const end = start + (value / total) * Math.PI * 2;
    ctx.beginPath();
    ctx.arc(centerX, centerY, radius, start + .035, end - .035);
    ctx.strokeStyle = colors[index];
    ctx.lineWidth = lineWidth;
    ctx.lineCap = "round";
    ctx.stroke();
    start = end;
  });
}

function drawCharts() {
  drawTrafficChart();
  drawSeverityChart();
}

function showToast(message) {
  const region = document.getElementById("toastRegion");
  region.replaceChildren();
  const toast = document.createElement("div");
  toast.className = "toast";
  toast.setAttribute("role", "status");
  toast.textContent = message;
  region.appendChild(toast);
  window.clearTimeout(toastTimer);
  toastTimer = window.setTimeout(() => region.replaceChildren(), 3400);
}

function exportDemoReport() {
  const report = {
    title: "OT SecureX static dashboard demonstration",
    exportedAt: new Date().toISOString(),
    disclaimer: "Illustrative browser-local sample data; not live monitoring or incident evidence.",
    metrics: {
      threatsDetected: Number(document.getElementById("metricThreats").textContent),
      openIncidents: Number(document.getElementById("metricIncidents").textContent),
      sampleAssetsMonitored: 128,
      sampleAssetsOnline: 121,
      samplePostureScore: 84
    },
    alerts: alerts
  };
  const file = new Blob([JSON.stringify(report, null, 2)], { type: "application/json" });
  const url = URL.createObjectURL(file);
  const link = document.createElement("a");
  link.href = url;
  link.download = "ot-securex-demo-report.json";
  link.hidden = true;
  document.body.appendChild(link);
  link.click();
  link.remove();
  window.setTimeout(() => URL.revokeObjectURL(url), 1000);
  showToast("Browser-local demo report exported.");
}

function initNavigation() {
  const sidebar = document.getElementById("sidebar");
  const menuToggle = document.getElementById("menuToggle");
  menuToggle.addEventListener("click", () => {
    const open = sidebar.classList.toggle("open");
    menuToggle.setAttribute("aria-expanded", String(open));
    menuToggle.setAttribute("aria-label", open ? "Close navigation" : "Open navigation");
  });
  document.querySelectorAll(".nav-link").forEach(link => {
    link.addEventListener("click", () => {
      document.querySelectorAll(".nav-link").forEach(item => item.classList.remove("active"));
      link.classList.add("active");
      sidebar.classList.remove("open");
      menuToggle.setAttribute("aria-expanded", "false");
      menuToggle.setAttribute("aria-label", "Open navigation");
    });
  });
}

function init() {
  startClock();
  renderAlerts();
  drawCharts();
  initNavigation();

  document.getElementById("alertFilter").addEventListener("change", renderAlerts);
  document.getElementById("flowForm").addEventListener("submit", runFlowEstimate);
  document.getElementById("addDemoAlert").addEventListener("click", addDemoAlert);
  document.getElementById("exportButton").addEventListener("click", exportDemoReport);
  document.getElementById("severityInfo").addEventListener("click", () => {
    showToast("Severity counts are illustrative sample data.");
  });
  document.getElementById("refreshButton").addEventListener("click", () => {
    document.getElementById("updatedTime").textContent =
      `refreshed ${new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" })}`;
    renderAlerts();
    drawCharts();
    showToast("Demo dashboard refreshed. Sample data is unchanged.");
  });
  document.getElementById("dismissNotice").addEventListener("click", event => {
    event.currentTarget.closest(".notice-banner").remove();
  });
  document.querySelectorAll(".range-button").forEach(button => {
    button.addEventListener("click", () => {
      activeRange = button.dataset.range;
      document.querySelectorAll(".range-button").forEach(item => {
        const selected = item === button;
        item.classList.toggle("active", selected);
        item.setAttribute("aria-pressed", String(selected));
      });
      drawTrafficChart();
    });
  });

  if ("ResizeObserver" in window) {
    const observer = new ResizeObserver(drawCharts);
    observer.observe(document.querySelector(".chart-wrap"));
    observer.observe(document.querySelector(".severity-chart-area"));
  } else {
    window.addEventListener("resize", drawCharts);
  }
}

document.addEventListener("DOMContentLoaded", init);
