const API = ""; // same origin
const $ = (s) => document.querySelector(s);
const el = (t, c, h) => { const e = document.createElement(t); if (c) e.className = c; if (h != null) e.innerHTML = h; return e; };

async function api(path, opts) {
  const r = await fetch(API + path, opts);
  if (!r.ok) throw new Error(await r.text());
  return r.json();
}

/* ---------- tabs ---------- */
document.querySelectorAll(".tab").forEach((b) =>
  b.addEventListener("click", () => {
    document.querySelectorAll(".tab").forEach((x) => x.classList.remove("active"));
    document.querySelectorAll(".panel").forEach((x) => x.classList.remove("active"));
    b.classList.add("active");
    $("#tab-" + b.dataset.tab).classList.add("active");
    if (b.dataset.tab === "insights") loadInsights();
    if (b.dataset.tab === "decide") loadRecs();
  })
);

/* ---------- SVG charts (no external libs) ---------- */
function barChart(labels, data, title) {
  const W = 640, H = 240, pad = 40, max = Math.max(...data, 1);
  const bw = (W - pad * 2) / data.length;
  let bars = "", axis = "";
  data.forEach((v, i) => {
    const h = (v / max) * (H - pad * 2);
    const x = pad + i * bw + bw * 0.15, y = H - pad - h;
    bars += `<rect x="${x}" y="${y}" width="${bw * 0.7}" height="${h}" rx="4" fill="url(#g)"/>`;
    bars += `<text x="${x + bw * 0.35}" y="${y - 5}" text-anchor="middle" fill="#cdd8f0">${v}</text>`;
    const lbl = String(labels[i]).replace(/^Ward \d+ - /, "").slice(0, 12);
    axis += `<text x="${x + bw * 0.35}" y="${H - pad + 16}" text-anchor="middle" transform="rotate(20 ${x + bw * 0.35} ${H - pad + 16})">${lbl}</text>`;
  });
  return svgWrap(title, W, H, `${bars}${axis}`);
}

function lineChart(labels, data, title, band) {
  const W = 640, H = 240, pad = 40;
  const allVals = data.concat(band ? band.flatMap((b) => [b.lower, b.upper]) : []);
  const max = Math.max(...allVals, 1), min = Math.min(...allVals, 0);
  const xstep = (W - pad * 2) / Math.max(data.length - 1, 1);
  const yv = (v) => H - pad - ((v - min) / (max - min || 1)) * (H - pad * 2);
  const pts = data.map((v, i) => `${pad + i * xstep},${yv(v)}`).join(" ");
  let dots = data.map((v, i) => `<circle cx="${pad + i * xstep}" cy="${yv(v)}" r="2.5" fill="#4f8cff"/>`).join("");
  let bandPoly = "";
  if (band) {
    const start = data.length - band.length;
    const up = band.map((b, i) => `${pad + (start + i) * xstep},${yv(b.upper)}`);
    const lo = band.map((b, i) => `${pad + (start + i) * xstep},${yv(b.lower)}`).reverse();
    bandPoly = `<polygon points="${up.concat(lo).join(" ")}" fill="#22d3ee22" stroke="none"/>`;
  }
  const nlabels = 6, step = Math.ceil(labels.length / nlabels);
  let axis = "";
  labels.forEach((l, i) => { if (i % step === 0) axis += `<text x="${pad + i * xstep}" y="${H - pad + 16}" text-anchor="middle">${String(l).slice(5)}</text>`; });
  return svgWrap(title, W, H, `${bandPoly}<polyline points="${pts}" fill="none" stroke="#4f8cff" stroke-width="2.5"/>${dots}${axis}`);
}

function svgWrap(title, W, H, inner) {
  return `<div class="chartwrap"><h4>${title || ""}</h4>
  <svg viewBox="0 0 ${W} ${H}" width="100%">
    <defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#4f8cff"/><stop offset="100%" stop-color="#22d3ee"/></linearGradient></defs>
    ${inner}
  </svg></div>`;
}

/* ---------- KPIs ---------- */
async function loadStats() {
  const s = await api("/api/stats");
  const badge = $("#aiBadge");
  badge.textContent = s.ai_mode === "Gemini" ? "● Gemini live" : "● Offline demo mode";
  badge.classList.toggle("live", s.ai_mode === "Gemini");
  const kpis = [
    ["Total complaints", s.total_complaints, ""],
    ["Open now", s.open_complaints, "warn"],
    ["High priority", s.high_priority, "bad"],
    ["Resolution rate", s.resolution_rate + "%", "good"],
    ["Avg AQI (3d)", s.avg_aqi, s.avg_aqi >= 200 ? "bad" : s.avg_aqi >= 120 ? "warn" : "good"],
    ["Worst air ward", (s.worst_air_ward || "-").replace(/^Ward \d+ - /, ""), ""],
  ];
  $("#kpis").innerHTML = kpis.map(([l, v, c]) => `<div class="kpi"><div class="v ${c}">${v}</div><div class="l">${l}</div></div>`).join("");
}

/* ---------- Ask ---------- */
const CHIPS = [
  "Which wards have the most complaints?",
  "Show complaint volume over time",
  "Which ward has the worst air quality?",
  "Break down complaints by category",
  "How many days to resolve a high priority complaint?",
  "What does the policy say about illegal dumping?",
];
function renderChips() {
  $("#chips").innerHTML = "";
  CHIPS.forEach((c) => { const ch = el("div", "chip", c); ch.onclick = () => { $("#q").value = c; sendMsg(); }; $("#chips").appendChild(ch); });
}
function addMsg(who, html) {
  const m = el("div", "msg " + who); m.appendChild(el("div", "", html)); $("#chat").appendChild(m);
  $("#chat").scrollTop = $("#chat").scrollHeight; return m;
}
async function sendMsg() {
  const q = $("#q").value.trim(); if (!q) return;
  addMsg("user", `<p>${escapeHtml(q)}</p>`);
  $("#q").value = "";
  const loading = addMsg("bot", `<p class="loading">Analyzing…</p>`);
  try {
    const r = await api("/api/chat", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ message: q }) });
    let html = `<p>${escapeHtml(r.answer)}</p>`;
    if (r.mode === "document" && r.citations && r.citations.length)
      html += `<div class="cite">📄 Sources: ${r.citations.map((c) => `[${c.n}] ${c.title} — ${c.source}`).join("  ·  ")}</div>`;
    if (r.chart) {
      const c = r.chart;
      html += c.type === "line" ? lineChart(c.labels, c.series[0].data) : barChart(c.labels, c.series[0].data);
    }
    html += `<div class="meta">mode: ${r.mode} · engine: ${r.source}</div>`;
    if (r.sql) html += `<div class="sql">${escapeHtml(r.sql)}</div>`;
    loading.querySelector("div").innerHTML = html;
  } catch (e) {
    loading.querySelector("div").innerHTML = `<p>Sorry, something went wrong.</p>`;
  }
  $("#chat").scrollTop = $("#chat").scrollHeight;
}
$("#composer").addEventListener("submit", (e) => { e.preventDefault(); sendMsg(); });

/* ---------- Insights ---------- */
async function loadInsights() {
  const box = $("#insights"); box.innerHTML = `<div class="loading">Scanning city data…</div>`;
  const r = await api("/api/insights");
  if (!r.findings.length) { box.innerHTML = `<div class="empty">No anomalies detected 🎉</div>`; return; }
  box.innerHTML = "";
  r.findings.forEach((f) => {
    const card = el("card" === "x" ? "div" : "div", "card");
    card.innerHTML = `<span class="tag ${f.severity}">${f.severity} · ${f.type}</span>
      <h3>${f.ward}</h3>
      <div class="ev">${f.explanation}</div>
      <div class="act">📊 ${f.metric}: <b>${f.value}</b> vs expected ${f.expected} (${f.change_pct >= 0 ? "+" : ""}${f.change_pct}%)</div>`;
    box.appendChild(card);
  });
}

/* ---------- Forecast ---------- */
async function loadWards() {
  const r = await api("/api/wards");
  $("#fcWard").innerHTML = `<option value="">All wards</option>` + r.wards.map((w) => `<option>${w}</option>`).join("");
}
async function runForecast() {
  const metric = $("#fcMetric").value, ward = $("#fcWard").value;
  const out = $("#forecastOut"); out.innerHTML = `<div class="loading">Forecasting…</div>`;
  const r = await api(`/api/forecast?metric=${metric}&ward=${encodeURIComponent(ward)}`);
  if (r.error) { out.innerHTML = `<div class="empty">${r.error}</div>`; return; }
  const labels = r.history.map((h) => h.day).concat(r.forecast.map((f) => f.day));
  const data = r.history.map((h) => h.value).concat(r.forecast.map((f) => f.value));
  out.innerHTML = `<div class="summary">Forecast for <b>${r.ward}</b> — ${r.metric}. Trend is
    <b>${r.trend}</b>; next-week estimate ≈ <b>${r.next_value}</b> (shaded = confidence band).</div>` +
    lineChart(labels, data, `${r.metric} — history + 7-day forecast`, r.forecast);
}
$("#fcRun").addEventListener("click", runForecast);

/* ---------- Recommendations & Actions ---------- */
async function loadRecs() {
  const box = $("#recs"); box.innerHTML = `<div class="loading">Generating recommendations…</div>`;
  const r = await api("/api/recommendations");
  $("#recSummary").innerHTML = `🧭 <b>Executive summary:</b> ${escapeHtml(r.summary)}`;
  box.innerHTML = "";
  if (!r.recommendations.length) box.innerHTML = `<div class="empty">Nothing needs action right now.</div>`;
  r.recommendations.forEach((rec) => {
    const card = el("div", "card");
    card.innerHTML = `<span class="tag ${rec.priority}">${rec.priority} priority</span>
      <h3>${rec.title}</h3>
      <div class="ev">📌 ${rec.evidence}</div>
      <div class="act">✅ <b>Recommended:</b> ${rec.action}</div>
      <div class="ev" style="margin-top:6px">🎯 ${rec.expected_impact}</div>
      <div class="btnrow"><button>Dispatch action</button></div>`;
    card.querySelector("button").onclick = async (e) => {
      e.target.disabled = true; e.target.textContent = "Dispatching…";
      await api("/api/act", { method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ ward: rec.ward, action: rec.action, source_type: rec.title }) });
      e.target.textContent = "✔ Dispatched"; loadDispatches();
    };
    box.appendChild(card);
  });
  loadDispatches();
}
async function loadDispatches() {
  const r = await api("/api/dispatches");
  const box = $("#dispatchLog");
  if (!r.dispatches.length) { box.innerHTML = `<div class="empty">No actions dispatched yet.</div>`; return; }
  box.innerHTML = r.dispatches.map((d) =>
    `<div class="row"><span><b>${d.ward}</b> — ${d.action}</span>
     <span class="ok">✔ ${d.status} · notified · ${d.created_at.slice(0, 16).replace("T", " ")}</span></div>`).join("");
}

function escapeHtml(s) { return String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c])); }

/* init */
renderChips(); loadStats(); loadWards();
