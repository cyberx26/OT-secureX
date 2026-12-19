// dashboard/js/api.js
// All API calls to Flask backend

const API = {
  BASE_URL: "http://localhost:5000",

  // ─────────────────────────────────────
  // HEALTH CHECK
  // ─────────────────────────────────────
  async checkHealth() {
    try {
      const res = await fetch(`${this.BASE_URL}/health`);
      return await res.json();
    } catch {
      return null;
    }
  },

  // ─────────────────────────────────────
  // DETECTION
  // ─────────────────────────────────────
  async detect(trafficData) {
    try {
      const res = await fetch(`${this.BASE_URL}/detect`, {
        method  : "POST",
        headers : { "Content-Type": "application/json" },
        body    : JSON.stringify(trafficData)
      });
      return await res.json();
    } catch (e) {
      console.error("Detection error:", e);
      return null;
    }
  },

  // ─────────────────────────────────────
  // ALERTS
  // ─────────────────────────────────────
  async getAlerts(limit = 20) {
    try {
      const res = await fetch(
        `${this.BASE_URL}/alerts?limit=${limit}`
      );
      return await res.json();
    } catch (e) {
      console.error("Alerts error:", e);
      return null;
    }
  },

  async getRecentAlerts() {
    try {
      const res = await fetch(
        `${this.BASE_URL}/alerts/recent`
      );
      return await res.json();
    } catch (e) {
      console.error("Recent alerts error:", e);
      return null;
    }
  },

  async getAlertStats() {
    try {
      const res = await fetch(
        `${this.BASE_URL}/alerts/stats`
      );
      return await res.json();
    } catch (e) {
      console.error("Alert stats error:", e);
      return null;
    }
  },

  async resolveAlert(alertId) {
    try {
      const res = await fetch(
        `${this.BASE_URL}/alerts/resolve/${alertId}`,
        { method: "POST" }
      );
      return await res.json();
    } catch (e) {
      console.error("Resolve alert error:", e);
      return null;
    }
  },

  // ─────────────────────────────────────
  // BLOCKED IPs
  // ─────────────────────────────────────
  async getBlockedIPs() {
    try {
      const res = await fetch(
        `${this.BASE_URL}/alerts/blocked`
      );
      return await res.json();
    } catch (e) {
      console.error("Blocked IPs error:", e);
      return null;
    }
  },

  async unblockIP(ip) {
    try {
      const res = await fetch(
        `${this.BASE_URL}/alerts/unblock/${ip}`,
        { method: "POST" }
      );
      return await res.json();
    } catch (e) {
      console.error("Unblock IP error:", e);
      return null;
    }
  },

  // ─────────────────────────────────────
  // PREVENTION MODE
  // ─────────────────────────────────────
  async setMode(auto) {
    try {
      const res = await fetch(
        `${this.BASE_URL}/alerts/mode`,
        {
          method  : "POST",
          headers : { "Content-Type": "application/json" },
          body    : JSON.stringify({ auto })
        }
      );
      return await res.json();
    } catch (e) {
      console.error("Set mode error:", e);
      return null;
    }
  },

  // ─────────────────────────────────────
  // PREDICTION
  // ─────────────────────────────────────
  async getPrediction(trafficData) {
    try {
      const res = await fetch(
        `${this.BASE_URL}/predict`,
        {
          method  : "POST",
          headers : { "Content-Type": "application/json" },
          body    : JSON.stringify(trafficData)
        }
      );
      return await res.json();
    } catch (e) {
      console.error("Prediction error:", e);
      return null;
    }
  },

  async getPredictionHistory() {
    try {
      const res = await fetch(
        `${this.BASE_URL}/predict/history`
      );
      return await res.json();
    } catch (e) {
      console.error("Prediction history error:", e);
      return null;
    }
  },

  // ─────────────────────────────────────
  // MALWARE
  // ─────────────────────────────────────
  async scanMalware(fileData) {
    try {
      const res = await fetch(
        `${this.BASE_URL}/malware`,
        {
          method  : "POST",
          headers : { "Content-Type": "application/json" },
          body    : JSON.stringify(fileData)
        }
      );
      return await res.json();
    } catch (e) {
      console.error("Malware scan error:", e);
      return null;
    }
  },

  // ─────────────────────────────────────
  // DEVICES
  // ─────────────────────────────────────
  async getDevices() {
    try {
      const res = await fetch(
        `${this.BASE_URL}/devices`
      );
      return await res.json();
    } catch (e) {
      console.error("Devices error:", e);
      return null;
    }
  },

  async getDeviceStats() {
    try {
      const res = await fetch(
        `${this.BASE_URL}/devices/stats`
      );
      return await res.json();
    } catch (e) {
      console.error("Device stats error:", e);
      return null;
    }
  },

  // ─────────────────────────────────────
  // SIMULATE TRAFFIC (for demo)
  // ─────────────────────────────────────
  generateNormalTraffic() {
    const ips = [
      "192.168.1.10",
      "192.168.1.11",
      "192.168.1.20"
    ];
    return {
      ip_address    : ips[Math.floor(Math.random()*ips.length)],
      request_count : Math.floor(Math.random() * 40) + 1,
      packet_size   : Math.floor(Math.random() * 600) + 200,
      login_attempts: Math.floor(Math.random() * 2),
      file_entropy  : (Math.random() * 3 + 1).toFixed(3),
      duration_sec  : Math.floor(Math.random() * 20) + 1,
      protocol      : ["TCP","UDP","HTTP"][
        Math.floor(Math.random()*3)
      ]
    };
  },

  generateAttackTraffic() {
    const attacks = [
      {
        ip_address    : "10.0.0." + Math.floor(Math.random()*255),
        request_count : Math.floor(Math.random()*1500)+500,
        packet_size   : Math.floor(Math.random()*60)+40,
        login_attempts: 0,
        file_entropy  : (Math.random()*2+1).toFixed(3),
        duration_sec  : Math.floor(Math.random()*4)+1,
        protocol      : "UDP"
      },
      {
        ip_address    : "172.16.0."+Math.floor(Math.random()*255),
        request_count : Math.floor(Math.random()*150)+50,
        packet_size   : Math.floor(Math.random()*200)+100,
        login_attempts: Math.floor(Math.random()*40)+10,
        file_entropy  : (Math.random()*2+1.5).toFixed(3),
        duration_sec  : Math.floor(Math.random()*50)+10,
        protocol      : "TCP"
      }
    ];
    return attacks[Math.floor(Math.random()*attacks.length)];
  }
};