function renderDevices(devices) {
  const list = document.getElementById("devicesList");
  document.getElementById("deviceCount").textContent = `${devices.length} devices`;
  document.getElementById("onlineDevices").textContent =
    String(devices.filter(device => device.status === "online").length);

  if (!devices.length) {
    list.innerHTML = '<p class="no-data">No devices in the inventory.</p>';
    return;
  }

  list.innerHTML = devices.map(device => `
    <button class="device-item" type="button" data-device-id="${escapeHTML(device.device_id)}">
      <span class="device-dot ${device.status === "online" ? "online" : "offline"}"></span>
      <span class="device-info">
        <span class="device-name">${escapeHTML(getDeviceIcon(device.type))} ${escapeHTML(device.name)}</span>
        <span class="device-meta">${escapeHTML(device.ip_address)} · ${escapeHTML(device.protocol)} · ${escapeHTML(device.location)}</span>
      </span>
      <span class="device-risk ${escapeHTML(device.risk_level)}">${escapeHTML(device.risk_level)}</span>
    </button>`).join("");

  list.querySelectorAll(".device-item").forEach(button => {
    button.addEventListener("click", () => pingDevice(button.dataset.deviceId));
  });
}

async function refreshDevices() {
  const result = await API.getDevices();
  if (result.success && Array.isArray(result.devices)) renderDevices(result.devices);
}

async function pingDevice(deviceId) {
  try {
    const result = await API.pingDevice(deviceId);
    if (result.success) {
      const online = result.ping === "success";
      showToast(`${result.name}: ${online ? "device marked online" : "device marked offline"}`,
        online ? "success" : "warning");
    } else {
      showToast(result.message || "Device status unavailable.", "error");
    }
  } catch (error) {
    console.error("Device status request failed:", error);
    showToast("Could not reach the service.", "error");
  }
}

function getDeviceIcon(type) {
  const icons = {
    temp_sensor: "TEMP",
    plc_controller: "PLC",
    pressure_sensor: "PRESS",
    flow_meter: "FLOW",
    scada: "SCADA",
    hmi: "HMI"
  };
  return icons[type] || "DEVICE";
}

async function updateDeviceStatus(deviceId, status, riskLevel) {
  try {
    const result = await API.updateDevice({
      device_id: deviceId,
      status,
      risk_level: riskLevel
    });
    if (result.success) await refreshDevices();
  } catch (error) {
    console.error("Device update failed:", error);
  }
}

async function getDeviceSummary() {
  const result = await API.getDeviceStats();
  if (!result.success) return null;
  return {
    total: result.total_devices || 0,
    online: result.online || 0,
    offline: result.offline || 0,
    critical: result.by_risk?.critical || 0,
    high: result.by_risk?.high || 0
  };
}
