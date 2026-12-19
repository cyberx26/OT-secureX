const API = {
  BASE_URL: window.location.origin,

  async request(path, options = {}) {
    const response = await fetch(`${this.BASE_URL}${path}`, {
      credentials: "same-origin",
      ...options,
      headers: {
        ...(options.body ? { "Content-Type": "application/json" } : {}),
        ...options.headers
      }
    });

    const result = await response.json().catch(() => ({
      success: false,
      error: `Unexpected server response (${response.status})`
    }));

    if (response.status === 401) {
      window.dispatchEvent(new Event("auth-required"));
    }
    return result;
  },

  authStatus() {
    return this.request("/auth/status");
  },

  login(username, password) {
    return this.request("/auth/login", {
      method: "POST",
      body: JSON.stringify({ username, password })
    });
  },

  logout() {
    return this.request("/auth/logout", { method: "POST" });
  },

  checkHealth() {
    return this.request("/health");
  },

  detect(data) {
    return this.request("/detect", {
      method: "POST",
      body: JSON.stringify(data)
    });
  },

  getAlerts(limit = 20) {
    return this.request(`/alerts?limit=${encodeURIComponent(limit)}`);
  },

  getAlertStats() {
    return this.request("/alerts/stats");
  },

  resolveAlert(alertId) {
    return this.request(`/alerts/resolve/${encodeURIComponent(alertId)}`, {
      method: "POST"
    });
  },

  getBlockedIPs() {
    return this.request("/alerts/blocked");
  },

  unblockIP(ip) {
    return this.request(`/alerts/unblock/${encodeURIComponent(ip)}`, {
      method: "POST"
    });
  },

  getPrediction(data) {
    return this.request("/predict", {
      method: "POST",
      body: JSON.stringify(data)
    });
  },

  scanMalware(data) {
    return this.request("/malware", {
      method: "POST",
      body: JSON.stringify(data)
    });
  },

  getDevices() {
    return this.request("/devices");
  },

  getDeviceStats() {
    return this.request("/devices/stats");
  },

  pingDevice(deviceId) {
    return this.request("/devices/ping", {
      method: "POST",
      body: JSON.stringify({ device_id: deviceId })
    });
  },

  updateDevice(data) {
    return this.request("/devices/update", {
      method: "POST",
      body: JSON.stringify(data)
    });
  }
};

function escapeHTML(value) {
  return String(value ?? "").replace(/[&<>"']/g, character => ({
    "&": "&amp;",
    "<": "&lt;",
    ">": "&gt;",
    '"': "&quot;",
    "'": "&#39;"
  })[character]);
}
