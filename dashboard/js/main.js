const STATE = {
  authenticated: false,
  refreshInterval: null
};

window.addEventListener("load", init);
window.addEventListener("auth-required", requireLogin);

async function init() {
  startClock();
  initCharts();
  document.getElementById("loginForm").addEventListener("submit", submitLogin);
  document.getElementById("logoutButton").addEventListener("click", logout);
  document.getElementById("trafficForm").addEventListener("submit", analyzeTraffic);
  document.getElementById("malwareForm").addEventListener("submit", scanFile);

  await checkServer();
  try {
    const auth = await API.authStatus();
    if (auth.authenticated) {
      activateDashboard();
    } else {
      showLogin();
    }
  } catch (error) {
    console.error("Could not check authentication status:", error);
    showLogin();
  }
}

function startClock() {
  const update = () => {
    const now = new Date();
    document.getElementById("headerTime").textContent =
      now.toLocaleString([], { dateStyle: "medium", timeStyle: "medium" });
    document.getElementById("footerTime").textContent =
      now.toLocaleTimeString();
  };
  update();
  setInterval(update, 1000);
}

async function checkServer() {
  const status = document.getElementById("serverStatus");
  const dot = status.querySelector(".status-dot");
  const text = status.querySelector("span:last-child");
  try {
    const result = await API.checkHealth();
    const online = result.status === "healthy";
    dot.className = `status-dot${online ? "" : " offline"}`;
    text.textContent = online ? "Service online" : "Service unavailable";
  } catch (error) {
    dot.className = "status-dot offline";
    text.textContent = "Service unavailable";
  }
}

async function submitLogin(event) {
  event.preventDefault();
  const errorEl = document.getElementById("loginError");
  const username = document.getElementById("username").value;
  const password = document.getElementById("password").value;
  errorEl.textContent = "";
  try {
    const result = await API.login(username, password);
    if (!result.success) {
      errorEl.textContent = result.error || "Sign-in failed.";
      return;
    }
    document.getElementById("password").value = "";
    activateDashboard();
  } catch (error) {
    errorEl.textContent = "Could not reach the local service.";
  }
}

async function logout() {
  try {
    await API.logout();
  } finally {
    requireLogin();
  }
}

function activateDashboard() {
  STATE.authenticated = true;
  document.getElementById("authGate").hidden = true;
  document.getElementById("logoutButton").hidden = false;
  loadAllData();
  clearInterval(STATE.refreshInterval);
  STATE.refreshInterval = setInterval(loadAllData, 5000);
}

function requireLogin() {
  if (!STATE.authenticated) return;
  STATE.authenticated = false;
  clearInterval(STATE.refreshInterval);
  showLogin();
}

function showLogin() {
  document.getElementById("authGate").hidden = false;
  document.getElementById("logoutButton").hidden = true;
  document.getElementById("username").focus();
}

async function loadAllData() {
  if (!STATE.authenticated) return;
  try {
    await Promise.all([
      refreshAlerts(),
      updateStatsCards(),
      refreshDevices()
    ]);
  } catch (error) {
    console.error("Dashboard refresh failed:", error);
  }
}

async function analyzeTraffic(event) {
  event.preventDefault();
  const form = event.currentTarget;
  if (!form.reportValidity()) return;

  const traffic = {
    ip_address: document.getElementById("trafficIp").value.trim(),
    request_count: Number(document.getElementById("requestCount").value),
    packet_size: Number(document.getElementById("packetSize").value),
    login_attempts: Number(document.getElementById("loginAttempts").value),
    file_entropy: Number(document.getElementById("trafficEntropy").value),
    duration_sec: Number(document.getElementById("durationSec").value),
    protocol: document.getElementById("protocol").value
  };
  const resultBox = document.getElementById("analysisResult");
  resultBox.textContent = "Analyzing flow with the IDS model…";

  try {
    const result = await API.detect(traffic);
    if (!result.success) {
      resultBox.textContent = result.message || result.error || "Analysis failed.";
      return;
    }
    const detection = result.detection;
    const explanation = result.explanation;
    resultBox.textContent =
      `${detection.status.toUpperCase()} · Risk ${detection.risk_score}/100 · ` +
      `${explanation.attack_type} · ${result.action.message}`;
    resultBox.classList.toggle("threat-result", detection.is_anomaly);
    updateTrafficChart(detection.is_anomaly, traffic.request_count);

    const prediction = await API.getPrediction({
      ...traffic,
      is_alert: detection.is_anomaly
    });
    if (prediction.success) updatePrediction(prediction);
    showToast(
      detection.is_anomaly ? "Threat indicators found; review the alert queue." : "Flow analyzed.",
      detection.is_anomaly ? "warning" : "success"
    );
    await loadAllData();
  } catch (error) {
    console.error("Traffic analysis failed:", error);
    resultBox.textContent = "Analysis request failed. Check the service status and try again.";
  }
}
