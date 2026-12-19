// dashboard/js/main.js
// Main controller - ties everything together

// ─────────────────────────────────────────
// GLOBAL STATE
// ─────────────────────────────────────────
const STATE = {
  isServerOnline  : false,
  refreshInterval : null,
  trafficInterval : null,
  clockInterval   : null,
  refreshRate     : 3000,   // 3 seconds
  trafficRate     : 2000,   // 2 seconds
  cycleCount      : 0
};

// ─────────────────────────────────────────
// INIT — runs when page loads
// ─────────────────────────────────────────
async function init() {
  console.log("🚀 OT SecureX Dashboard starting...");

  // Start clock
  startClock();

  // Init charts
  initCharts();

  // Check server
  await checkServer();

  // Load initial data
  await loadAllData();

  // Start auto refresh
  startAutoRefresh();

  console.log("✅ Dashboard ready!");
}

// ─────────────────────────────────────────
// CLOCK
// ─────────────────────────────────────────
function startClock() {
  function updateClock() {
    const now  = new Date();
    const time = now.toLocaleTimeString();
    const date = now.toLocaleDateString(
      [], {
        weekday: "short",
        month  : "short",
        day    : "numeric"
      }
    );

    const headerTime = document.getElementById(
      "headerTime"
    );
    const footerTime = document.getElementById(
      "footerTime"
    );

    if (headerTime) {
      headerTime.textContent = `${date} ${time}`;
    }
    if (footerTime) {
      footerTime.textContent = time;
    }
  }

  updateClock();
  STATE.clockInterval = setInterval(updateClock, 1000);
}

// ─────────────────────────────────────────
// CHECK SERVER STATUS
// ─────────────────────────────────────────
async function checkServer() {
  const statusEl = document.getElementById(
    "serverStatus"
  );
  const dot  = statusEl?.querySelector(".status-dot");
  const text = statusEl?.querySelector("span:last-child");

  const result = await API.checkHealth();

  if (result && result.status === "healthy") {
    STATE.isServerOnline = true;
    if (dot)  dot.className  = "status-dot";
    if (text) text.textContent = "🟢 Server Online";
    console.log("✅ Server is online");
  } else {
    STATE.isServerOnline = false;
    if (dot)  dot.className  = "status-dot offline";
    if (text) text.textContent = "🔴 Server Offline";
    console.warn("❌ Server is offline");
    showToast(
      "❌ Server offline! Start backend/server.py",
      "error"
    );
  }
}

// ─────────────────────────────────────────
// LOAD ALL DATA
// ─────────────────────────────────────────
async function loadAllData() {
  if (!STATE.isServerOnline) return;

  try {
    // Load in parallel
    await Promise.all([
      refreshAlerts(),
      updateStatsCards(),
      refreshDevices()
    ]);

    console.log("✅ All data loaded");
  } catch (e) {
    console.error("Load data error:", e);
  }
}

// ─────────────────────────────────────────
// AUTO REFRESH
// ─────────────────────────────────────────
function startAutoRefresh() {
  // Refresh data every 3 seconds
  STATE.refreshInterval = setInterval(async () => {
    await checkServer();
    if (STATE.isServerOnline) {
      await loadAllData();
    }
  }, STATE.refreshRate);

  // Simulate live traffic every 2 seconds
  STATE.trafficInterval = setInterval(async () => {
    if (!STATE.isServerOnline) return;

    STATE.cycleCount++;

    // Every 5th cycle simulate attack
    const isAttack = STATE.cycleCount % 5 === 0;
    const traffic  = isAttack
      ? API.generateAttackTraffic()
      : API.generateNormalTraffic();

    // Send to backend
    const result = await API.detect(traffic);

    if (result && result.detection) {
      // Update traffic chart
      updateTrafficChart(
        result.detection.is_anomaly,
        traffic.request_count
      );

      // Update prediction
      await updatePrediction(traffic);

      // Show toast for attacks
      if (result.detection.is_anomaly) {
        const attack =
          result.explanation?.attack_type ||
          "Unknown Attack";
        const risk =
          result.detection.risk_score || 0;

        if (risk > 60) {
          showToast(
            `🚨 ${attack} detected! Risk: ${risk}/100`,
            "error"
          );
        }
      }

      // Simulate on chart too
      simulateTrafficOnChart();
    }

  }, STATE.trafficRate);

  console.log("✅ Auto refresh started");
}

// ─────────────────────────────────────────
// STOP AUTO REFRESH
// ─────────────────────────────────────────
function stopAutoRefresh() {
  clearInterval(STATE.refreshInterval);
  clearInterval(STATE.trafficInterval);
  clearInterval(STATE.clockInterval);
  console.log("⏹️ Auto refresh stopped");
}

// ─────────────────────────────────────────
// START PAGE
// ─────────────────────────────────────────
window.addEventListener("load", init);

// ─────────────────────────────────────────
// CLEANUP on page close
// ─────────────────────────────────────────
window.addEventListener("beforeunload", stopAutoRefresh);