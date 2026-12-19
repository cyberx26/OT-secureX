const trafficData = { labels: [], normal: [], attack: [] };
let threatCounts = { critical: 0, high: 0, medium: 0, low: 0 };

function prepareCanvas(canvas) {
  const ratio = window.devicePixelRatio || 1;
  const width = Math.max(canvas.clientWidth, 240);
  const height = 230;
  if (canvas.width !== width * ratio || canvas.height !== height * ratio) {
    canvas.width = width * ratio;
    canvas.height = height * ratio;
  }
  const context = canvas.getContext("2d");
  context.setTransform(ratio, 0, 0, ratio, 0, 0);
  context.clearRect(0, 0, width, height);
  return { context, width, height };
}

function initCharts() {
  window.addEventListener("resize", renderCharts);
  renderCharts();
}

function renderCharts() {
  renderTrafficChart();
  renderThreatChart();
}

function renderTrafficChart() {
  const canvas = document.getElementById("trafficChart");
  if (!canvas) return;
  const { context: ctx, width, height } = prepareCanvas(canvas);
  const left = 44;
  const right = width - 12;
  const top = 14;
  const bottom = height - 31;
  const values = [...trafficData.normal, ...trafficData.attack];
  const max = Math.max(100, ...values);

  ctx.font = "10px Segoe UI, sans-serif";
  ctx.strokeStyle = "#243247";
  ctx.fillStyle = "#718198";
  ctx.lineWidth = 1;
  for (let tick = 0; tick <= 3; tick += 1) {
    const y = bottom - (bottom - top) * tick / 3;
    ctx.beginPath();
    ctx.moveTo(left, y);
    ctx.lineTo(right, y);
    ctx.stroke();
    ctx.fillText(String(Math.round(max * tick / 3)), 4, y + 3);
  }

  if (!trafficData.labels.length) {
    ctx.fillStyle = "#91a0b5";
    ctx.textAlign = "center";
    ctx.fillText("Flow records submitted for analysis will appear here", width / 2, height / 2);
    ctx.textAlign = "left";
    return;
  }

  const step = trafficData.labels.length > 1
    ? (right - left) / (trafficData.labels.length - 1)
    : 0;
  [
    { values: trafficData.normal, color: "#59d6a2" },
    { values: trafficData.attack, color: "#fb7185" }
  ].forEach(series => {
    ctx.beginPath();
    series.values.forEach((value, index) => {
      const x = trafficData.labels.length > 1
        ? left + index * step
        : (left + right) / 2;
      const y = bottom - (Math.max(0, value) / max) * (bottom - top);
      if (index === 0) ctx.moveTo(x, y);
      else ctx.lineTo(x, y);
    });
    ctx.strokeStyle = series.color;
    ctx.lineWidth = 2;
    ctx.stroke();
    series.values.forEach((value, index) => {
      const x = trafficData.labels.length > 1
        ? left + index * step
        : (left + right) / 2;
      const y = bottom - (Math.max(0, value) / max) * (bottom - top);
      ctx.fillStyle = series.color;
      ctx.beginPath();
      ctx.arc(x, y, 3, 0, Math.PI * 2);
      ctx.fill();
    });
  });

  ctx.fillStyle = "#718198";
  const labelIndexes = new Set([0, Math.floor((trafficData.labels.length - 1) / 2), trafficData.labels.length - 1]);
  labelIndexes.forEach(index => {
    const x = trafficData.labels.length > 1 ? left + index * step : (left + right) / 2;
    ctx.textAlign = index === 0 ? "left" : index === trafficData.labels.length - 1 ? "right" : "center";
    ctx.fillText(trafficData.labels[index], x, height - 8);
  });
  ctx.textAlign = "left";
}

function updateTrafficChart(isAttack, requestCount) {
  trafficData.labels.push(new Date().toLocaleTimeString([], {
    hour: "2-digit", minute: "2-digit", second: "2-digit"
  }));
  trafficData.normal.push(isAttack ? 0 : requestCount);
  trafficData.attack.push(isAttack ? requestCount : 0);
  if (trafficData.labels.length > 15) {
    trafficData.labels.shift();
    trafficData.normal.shift();
    trafficData.attack.shift();
  }
  renderTrafficChart();
}

function updateThreatChart(stats) {
  const severity = stats?.alerts?.by_severity || {};
  threatCounts = {
    critical: severity.critical || 0,
    high: severity.high || 0,
    medium: severity.medium || 0,
    low: severity.low || 0
  };
  renderThreatChart();
}

function renderThreatChart() {
  const canvas = document.getElementById("threatChart");
  if (!canvas) return;
  const { context: ctx, width, height } = prepareCanvas(canvas);
  const entries = [
    ["Critical", threatCounts.critical, "#fb7185"],
    ["High", threatCounts.high, "#f0a35b"],
    ["Medium", threatCounts.medium, "#f0bf5b"],
    ["Low", threatCounts.low, "#59d6a2"]
  ];
  const total = entries.reduce((sum, item) => sum + item[1], 0);
  const centerX = width / 2;
  const centerY = 96;
  const radius = Math.min(68, width * .19);

  if (!total) {
    ctx.beginPath();
    ctx.arc(centerX, centerY, radius, 0, Math.PI * 2);
    ctx.strokeStyle = "#243247";
    ctx.lineWidth = 20;
    ctx.stroke();
  } else {
    let start = -Math.PI / 2;
    entries.forEach(([, value, color]) => {
      if (!value) return;
      const end = start + (value / total) * Math.PI * 2;
      ctx.beginPath();
      ctx.arc(centerX, centerY, radius, start, end);
      ctx.strokeStyle = color;
      ctx.lineWidth = 20;
      ctx.stroke();
      start = end;
    });
  }

  ctx.textAlign = "center";
  ctx.fillStyle = "#e7edf5";
  ctx.font = "700 22px Segoe UI, sans-serif";
  ctx.fillText(String(total), centerX, centerY + 4);
  ctx.fillStyle = "#91a0b5";
  ctx.font = "10px Segoe UI, sans-serif";
  ctx.fillText("ALERTS", centerX, centerY + 21);
  ctx.textAlign = "left";

  const legendWidth = width / 2;
  entries.forEach((entry, index) => {
    const row = Math.floor(index / 2);
    const column = index % 2;
    const x = column * legendWidth + Math.max(8, (legendWidth - 116) / 2);
    const y = 188 + row * 22;
    ctx.fillStyle = entry[2];
    ctx.fillRect(x, y - 8, 8, 8);
    ctx.fillStyle = "#91a0b5";
    ctx.font = "10px Segoe UI, sans-serif";
    ctx.fillText(`${entry[0]}  ${entry[1]}`, x + 13, y);
  });
}
