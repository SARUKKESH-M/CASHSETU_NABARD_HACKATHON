// CashSetu frontend - vanilla JS, zero external dependencies (works fully offline)
const API = "/api";
let ENTERPRISES = [];
let SECTORS = {};
let selectedId = null;
let selfSelectedId = null;

// ---------- helpers ----------
async function getJSON(url, opts) {
  const res = await fetch(url, opts);
  if (!res.ok) throw new Error(`Request failed: ${res.status}`);
  return res.json();
}

function fmtMoney(n) {
  return "₹" + Math.round(n).toLocaleString("en-IN");
}

// ---------- tab switching ----------
document.querySelectorAll(".tab-btn").forEach(btn => {
  btn.addEventListener("click", () => {
    document.querySelectorAll(".tab-btn").forEach(b => b.classList.remove("active"));
    btn.classList.add("active");
    const view = btn.dataset.view;
    document.querySelectorAll(".view").forEach(v => v.classList.remove("active"));
    document.getElementById(`view-${view}`).classList.add("active");
  });
});

// ---------- tiny canvas line chart (no dependencies) ----------
function drawForecastChart(canvas, forecast, historyTail) {
  const ctx = canvas.getContext("2d");
  const dpr = window.devicePixelRatio || 1;
  const cssW = canvas.clientWidth || 560;
  const cssH = 220;
  canvas.width = cssW * dpr;
  canvas.height = cssH * dpr;
  canvas.style.height = cssH + "px";
  ctx.scale(dpr, dpr);
  ctx.clearRect(0, 0, cssW, cssH);

  const histLen = historyTail.length;
  const allVals = [...historyTail, ...forecast.best, ...forecast.worst, ...forecast.likely];
  const minV = Math.min(...allVals, 0);
  const maxV = Math.max(...allVals);
  const pad = { l: 55, r: 15, t: 15, b: 25 };
  const plotW = cssW - pad.l - pad.r;
  const plotH = cssH - pad.t - pad.b;
  const totalPoints = histLen + forecast.weeks.length;

  const xFor = i => pad.l + (i / (totalPoints - 1)) * plotW;
  const yFor = v => pad.t + plotH - ((v - minV) / (maxV - minV + 1)) * plotH;

  // grid + y labels
  ctx.strokeStyle = "#e6ebe8";
  ctx.fillStyle = "#8a948e";
  ctx.font = "10px sans-serif";
  ctx.lineWidth = 1;
  for (let g = 0; g <= 4; g++) {
    const v = minV + ((maxV - minV) * g) / 4;
    const y = yFor(v);
    ctx.beginPath();
    ctx.moveTo(pad.l, y);
    ctx.lineTo(cssW - pad.r, y);
    ctx.stroke();
    ctx.fillText(Math.round(v / 1000) + "k", 4, y + 3);
  }

  // divider between actuals and forecast
  const divX = xFor(histLen - 1);
  ctx.strokeStyle = "#c9d3ce";
  ctx.setLineDash([4, 4]);
  ctx.beginPath();
  ctx.moveTo(divX, pad.t);
  ctx.lineTo(divX, pad.t + plotH);
  ctx.stroke();
  ctx.setLineDash([]);

  // best/worst band (forecast region only)
  ctx.beginPath();
  forecast.best.forEach((v, i) => {
    const x = xFor(histLen + i);
    const y = yFor(v);
    i === 0 ? ctx.moveTo(x, y) : ctx.lineTo(x, y);
  });
  for (let i = forecast.worst.length - 1; i >= 0; i--) {
    const x = xFor(histLen + i);
    const y = yFor(forecast.worst[i]);
    ctx.lineTo(x, y);
  }
  ctx.closePath();
  ctx.fillStyle = "rgba(31,122,92,0.12)";
  ctx.fill();

  // history line (actuals)
  ctx.beginPath();
  historyTail.forEach((v, i) => {
    const x = xFor(i);
    const y = yFor(v);
    i === 0 ? ctx.moveTo(x, y) : ctx.lineTo(x, y);
  });
  ctx.strokeStyle = "#142019";
  ctx.lineWidth = 2;
  ctx.stroke();

  // likely forecast line
  ctx.beginPath();
  forecast.likely.forEach((v, i) => {
    const x = xFor(histLen + i);
    const y = yFor(v);
    i === 0 ? ctx.moveTo(x, y) : ctx.lineTo(x, y);
  });
  ctx.strokeStyle = "#1f7a5c";
  ctx.lineWidth = 2.2;
  ctx.stroke();

  // connector from last actual to first forecast point
  ctx.beginPath();
  ctx.moveTo(xFor(histLen - 1), yFor(historyTail[histLen - 1]));
  ctx.lineTo(xFor(histLen), yFor(forecast.likely[0]));
  ctx.strokeStyle = "#1f7a5c";
  ctx.lineWidth = 2.2;
  ctx.stroke();

  ctx.fillStyle = "#5c6b64";
  ctx.font = "10px sans-serif";
  ctx.fillText("history", pad.l, cssH - 6);
  ctx.fillText("forecast →", divX + 6, cssH - 6);
}

// ---------- Field Officer Dashboard ----------
async function loadOfficerDashboard() {
  const [list, summary] = await Promise.all([
    getJSON(`${API}/enterprises`),
    getJSON(`${API}/portfolio/summary`),
  ]);
  ENTERPRISES = list;
  renderSummaryCards(summary);
  renderEntTable(list);
}

function renderSummaryCards(summary) {
  const el = document.getElementById("summaryCards");
  const c = summary.by_risk_color;
  el.innerHTML = `
    <div class="summary-card">
      <div class="label">Total Enterprises</div>
      <div class="value">${summary.total_enterprises}</div>
    </div>
    <div class="summary-card">
      <div class="label">Avg Risk Score</div>
      <div class="value">${summary.average_risk_score}</div>
    </div>
    <div class="summary-card">
      <div class="label">Loan Outstanding</div>
      <div class="value">${fmtMoney(summary.total_loan_outstanding)}</div>
    </div>
    <div class="summary-card risk-red">
      <div class="label">Red / Orange Flags</div>
      <div class="value">${c.red + c.orange}</div>
    </div>
    <div class="summary-card risk-green">
      <div class="label">Green (healthy)</div>
      <div class="value">${c.green}</div>
    </div>
  `;
}

function renderEntTable(list) {
  const tbody = document.getElementById("entTableBody");
  tbody.innerHTML = list.map(e => `
    <tr data-id="${e.id}" class="${e.id === selectedId ? 'selected' : ''}">
      <td><span class="risk-dot ${e.risk_color}"></span></td>
      <td>${e.name}</td>
      <td>${e.sector}</td>
      <td>${e.village}</td>
      <td>${e.risk_score}</td>
      <td>${fmtMoney(e.loan_outstanding)}</td>
    </tr>
  `).join("");

  tbody.querySelectorAll("tr").forEach(row => {
    row.addEventListener("click", () => {
      selectedId = row.dataset.id;
      tbody.querySelectorAll("tr").forEach(r => r.classList.remove("selected"));
      row.classList.add("selected");
      loadDetail(selectedId, "detailPanel");
    });
  });
}

async function loadDetail(id, containerId) {
  const [ent, forecast] = await Promise.all([
    getJSON(`${API}/enterprises/${id}`),
    getJSON(`${API}/enterprises/${id}/forecast`),
  ]);
  renderDetail(ent, forecast, containerId);
}

function renderDetail(ent, forecast, containerId) {
  const risk = ent.risk;
  const container = document.getElementById(containerId);
  container.innerHTML = `
    <div class="detail-header">
      <div>
        <h3>${ent.name}</h3>
        <div class="meta">${ent.sector} · ${ent.village} · Onboarded ${ent.onboarded_on}</div>
      </div>
      <span class="badge ${risk.color}">${risk.color} — ${risk.score}/100</span>
    </div>

    <ul class="reasons-list">
      ${risk.reasons.map(r => `<li>${r}</li>`).join("")}
    </ul>
    <div class="action-box"><strong>Recommended next step:</strong> ${risk.action}</div>

    <div class="stat-grid">
      <div class="stat-box"><div class="k">Trend (6wk)</div><div class="v">${risk.trend_pct}%</div></div>
      <div class="stat-box"><div class="k">Volatility index</div><div class="v">${risk.volatility_index}</div></div>
      <div class="stat-box"><div class="k">Loan outstanding</div><div class="v">${fmtMoney(ent.loan_outstanding)}</div></div>
    </div>

    <div class="chart-wrap">
      <h4 style="margin-bottom:4px;font-size:13.5px;">Weekly Cash Flow — actuals &amp; 24-week forecast</h4>
      <canvas id="chart-${containerId}" style="width:100%;"></canvas>
      <div class="chart-legend">
        <span><span class="legend-swatch" style="background:#142019;"></span>Actual history</span>
        <span><span class="legend-swatch" style="background:#1f7a5c;"></span>Likely forecast</span>
        <span><span class="legend-swatch" style="background:rgba(31,122,92,0.35);"></span>Best/Worst band</span>
      </div>
    </div>
  `;
  const canvas = document.getElementById(`chart-${containerId}`);
  requestAnimationFrame(() => drawForecastChart(canvas, forecast, ent.history.slice(-12)));
}

// ---------- Enterprise self-view ----------
async function loadEnterpriseApp() {
  if (ENTERPRISES.length === 0) {
    ENTERPRISES = await getJSON(`${API}/enterprises`);
  }
  const picker = document.getElementById("entSelfSelect");
  picker.innerHTML = ENTERPRISES.map(e =>
    `<button data-id="${e.id}" class="${e.id === selfSelectedId ? 'active' : ''}">${e.name}</button>`
  ).join("");
  picker.querySelectorAll("button").forEach(btn => {
    btn.addEventListener("click", () => {
      selfSelectedId = btn.dataset.id;
      picker.querySelectorAll("button").forEach(b => b.classList.remove("active"));
      btn.classList.add("active");
      loadDetail(selfSelectedId, "entSelfDetail");
    });
  });
  if (!selfSelectedId && ENTERPRISES.length) {
    selfSelectedId = ENTERPRISES[0].id;
    picker.firstElementChild.classList.add("active");
    loadDetail(selfSelectedId, "entSelfDetail");
  }
}

// ---------- Onboarding form ----------
async function loadSectorsIntoSelect() {
  SECTORS = await getJSON(`${API}/sectors`);
  const sel = document.getElementById("ob_sector");
  Object.keys(SECTORS).forEach(s => {
    const opt = document.createElement("option");
    opt.value = s;
    opt.textContent = s;
    sel.appendChild(opt);
  });
}

document.getElementById("onboardForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const payload = {
    name: document.getElementById("ob_name").value,
    sector: document.getElementById("ob_sector").value,
    village: document.getElementById("ob_village").value,
    base_weekly_cashflow: Number(document.getElementById("ob_base").value),
  };
  const resultBox = document.getElementById("onboardResult");
  resultBox.innerHTML = `<div class="hint">Generating forecast...</div>`;
  try {
    const ent = await getJSON(`${API}/enterprises/onboard`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    ENTERPRISES.push({
      id: ent.id, name: ent.name, sector: ent.sector, village: ent.village,
      risk_score: ent.risk.score, risk_color: ent.risk.color, loan_outstanding: ent.loan_outstanding,
    });
    resultBox.innerHTML = `<div class="action-box">✅ ${ent.name} onboarded with an initial risk score of ${ent.risk.score}/100 (${ent.risk.color}). It now appears in the officer dashboard and enterprise picker.</div>`;
    document.getElementById("onboardForm").reset();
    loadEnterpriseApp();
  } catch (err) {
    resultBox.innerHTML = `<div class="hint">Something went wrong: ${err.message}</div>`;
  }
});

// ---------- init ----------
(async function init() {
  await loadOfficerDashboard();
  await loadSectorsIntoSelect();
  await loadEnterpriseApp();
})();
