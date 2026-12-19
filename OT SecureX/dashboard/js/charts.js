// dashboard/js/charts.js
// Chart.js - Live Traffic & Threat Distribution Charts

// ─────────────────────────────────────────
// TRAFFIC CHART (Line Chart)
// ─────────────────────────────────────────
let trafficChart = null;
let trafficData  = {
  labels  : [],
  normal  : [],
  attack  : []
};

function initTrafficChart() {
  const ctx = document.getElementById(
    "trafficChart"
  ).getContext("2d");

  trafficChart = new Chart(ctx, {
    type: "line",
    data: {
      labels  : trafficData.labels,
      datasets: [
        {
          label          : "Normal Traffic",
          data           : trafficData.normal,
          borderColor    : "#00ff88",
          backgroundColor: "rgba(0,255,136,0.1)",
          borderWidth    : 2,
          tension        : 0.4,
          fill           : true,
          pointRadius    : 3,
          pointBackgroundColor: "#00ff88"
        },
        {
          label          : "Attack Traffic",
          data           : trafficData.attack,
          borderColor    : "#ff3366",
          backgroundColor: "rgba(255,51,102,0.1)",
          borderWidth    : 2,
          tension        : 0.4,
          fill           : true,
          pointRadius    : 3,
          pointBackgroundColor: "#ff3366"
        }
      ]
    },
    options: {
      responsive         : true,
      maintainAspectRatio: true,
      animation          : { duration: 300 },
      plugins: {
        legend: {
          labels: { color: "#94a3b8", font: { size: 11 } }
        }
      },
      scales: {
        x: {
          ticks : { color: "#4a5568", font: { size: 10 } },
          grid  : { color: "#1e2d45" }
        },
        y: {
          ticks : { color: "#4a5568", font: { size: 10 } },
          grid  : { color: "#1e2d45" },
          beginAtZero: true
        }
      }
    }
  });
}

// ─────────────────────────────────────────
// UPDATE TRAFFIC CHART
// ─────────────────────────────────────────
function updateTrafficChart(isAttack, requestCount) {
  const now = new Date().toLocaleTimeString(
    [], { hour: "2-digit", minute: "2-digit",
          second: "2-digit" }
  );

  // Add new data point
  trafficData.labels.push(now);

  if (isAttack) {
    trafficData.attack.push(requestCount);
    trafficData.normal.push(0);
  } else {
    trafficData.normal.push(requestCount);
    trafficData.attack.push(0);
  }

  // Keep only last 15 points
  if (trafficData.labels.length > 15) {
    trafficData.labels.shift();
    trafficData.normal.shift();
    trafficData.attack.shift();
  }

  if (trafficChart) trafficChart.update();
}

// ─────────────────────────────────────────
// THREAT CHART (Doughnut)
// ─────────────────────────────────────────
let threatChart = null;
let threatCounts = {
  critical : 0,
  high     : 0,
  medium   : 0,
  low      : 0
};

function initThreatChart() {
  const ctx = document.getElementById(
    "threatChart"
  ).getContext("2d");

  threatChart = new Chart(ctx, {
    type: "doughnut",
    data: {
      labels: ["Critical", "High", "Medium", "Low"],
      datasets: [{
        data           : [0, 0, 0, 0],
        backgroundColor: [
          "rgba(255,51,102,0.8)",
          "rgba(255,140,0,0.8)",
          "rgba(255,215,0,0.8)",
          "rgba(0,255,136,0.8)"
        ],
        borderColor: [
          "#ff3366",
          "#ff8c00",
          "#ffd700",
          "#00ff88"
        ],
        borderWidth: 2
      }]
    },
    options: {
      responsive         : true,
      maintainAspectRatio: true,
      plugins: {
        legend: {
          position : "bottom",
          labels   : {
            color    : "#94a3b8",
            font     : { size: 11 },
            padding  : 15,
            boxWidth : 12
          }
        }
      },
      cutout: "65%"
    }
  });
}

// ─────────────────────────────────────────
// UPDATE THREAT CHART
// ─────────────────────────────────────────
function updateThreatChart(stats) {
  if (!threatChart || !stats) return;

  const bySeverity = stats.alerts?.by_severity || {};

  threatCounts.critical = bySeverity.critical || 0;
  threatCounts.high     = bySeverity.high     || 0;
  threatCounts.medium   = bySeverity.medium   || 0;
  threatCounts.low      = bySeverity.low      || 0;

  threatChart.data.datasets[0].data = [
    threatCounts.critical,
    threatCounts.high,
    threatCounts.medium,
    threatCounts.low
  ];

  threatChart.update();
}

// ─────────────────────────────────────────
// INIT ALL CHARTS
// ─────────────────────────────────────────
function initCharts() {
  initTrafficChart();
  initThreatChart();
  console.log("✅ Charts initialized");
}

// ─────────────────────────────────────────
// SIMULATE TRAFFIC ON CHART (for demo)
// ─────────────────────────────────────────
function simulateTrafficOnChart() {
  const isAttack = Math.random() > 0.6;
  const count    = isAttack
    ? Math.floor(Math.random() * 1500) + 500
    : Math.floor(Math.random() * 40)   + 5;

  updateTrafficChart(isAttack, count);
}