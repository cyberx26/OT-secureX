// dashboard/js/devices.js
// Device Status Panel

// ─────────────────────────────────────────
// RENDER DEVICES LIST
// ─────────────────────────────────────────
function renderDevices(devices) {
  const list = document.getElementById("devicesList");
  const onlineEl = document.getElementById("onlineDevices");

  if (!list) return;

  if (!devices || devices.length === 0) {
    list.innerHTML =
      `<p class="no-data">No devices found</p>`;
    return;
  }

  // Update online count
  const onlineCount = devices.filter(
    d => d.status === "online"
  ).length;
  if (onlineEl) onlineEl.textContent = onlineCount;

  // Render each device
  list.innerHTML = devices.map(device => `
    <div class="device-item"
         onclick="pingDevice('${device.device_id}')">

      <div class="device-dot ${device.status}"></div>

      <div class="device-info">
        <div class="device-name">
          ${getDeviceIcon(device.type)}
          ${device.name}
        </div>
        <div class="device-meta">
          ${device.ip_address} •
          ${device.protocol} •
          ${device.location}
        </div>
      </div>

      <div class="device-risk ${device.risk_level}">
        ${device.risk_level}
      </div>

    </div>
  `).join("");
}

// ─────────────────────────────────────────
// REFRESH DEVICES
// ─────────────────────────────────────────
async function refreshDevices() {
  const data = await API.getDevices();
  if (data && data.devices) {
    renderDevices(data.devices);
  }
}

// ─────────────────────────────────────────
// PING DEVICE
// ─────────────────────────────────────────
async function pingDevice(deviceId) {
  try {
    const res = await fetch(
      `${API.BASE_URL}/devices/ping`,
      {
        method  : "POST",
        headers : { "Content-Type": "application/json" },
        body    : JSON.stringify({
          device_id: deviceId
        })
      }
    );
    const result = await res.json();

    if (result.success) {
      const status = result.ping === "success"
        ? "✅ Online" : "❌ Timeout";
      showToast(
        `📡 ${result.name}: ${status}`,
        result.ping === "success"
          ? "success" : "error"
      );
    }
  } catch (e) {
    showToast("❌ Ping failed", "error");
  }
}

// ─────────────────────────────────────────
// GET DEVICE ICON
// ─────────────────────────────────────────
function getDeviceIcon(type) {
  const icons = {
    "temp_sensor"    : "🌡️",
    "plc_controller" : "⚙️",
    "pressure_sensor": "🔵",
    "flow_meter"     : "💧",
    "scada"          : "🖥️",
    "hmi"            : "🎛️"
  };
  return icons[type] || "📡";
}

// ─────────────────────────────────────────
// UPDATE DEVICE STATUS
// ─────────────────────────────────────────
async function updateDeviceStatus(
  deviceId, status, riskLevel
) {
  try {
    const res = await fetch(
      `${API.BASE_URL}/devices/update`,
      {
        method  : "POST",
        headers : { "Content-Type": "application/json" },
        body    : JSON.stringify({
          device_id  : deviceId,
          status     : status,
          risk_level : riskLevel
        })
      }
    );
    const result = await res.json();
    if (result.success) {
      await refreshDevices();
    }
  } catch (e) {
    console.error("Update device error:", e);
  }
}

// ─────────────────────────────────────────
// GET DEVICE STATS SUMMARY
// ─────────────────────────────────────────
async function getDeviceSummary() {
  const data = await API.getDeviceStats();
  if (!data) return;

  return {
    total   : data.total_devices  || 0,
    online  : data.online         || 0,
    offline : data.offline        || 0,
    critical: data.by_risk?.critical || 0,
    high    : data.by_risk?.high     || 0
  };
}