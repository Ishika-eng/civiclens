// Generates CivicLens_Pitch.pptx
const pptxgen = require("pptxgenjs");
const p = new pptxgen();
p.defineLayout({ name: "W", width: 13.333, height: 7.5 });
p.layout = "W";

// palette
const NAVY = "0B1020", NAVY2 = "13203C", CARD = "17233F", LINE = "2A3A63";
const BLUE = "4F8CFF", CYAN = "22D3EE", WHITE = "FFFFFF", INK = "1E2A44";
const MUT = "9AA8C7", LIGHT = "F3F6FC", GOOD = "34D399", WARN = "FBBF24", BAD = "F87171";
const HF = "Cambria", BF = "Calibri";

const W = 13.333, H = 7.5, M = 0.7;

function bg(s, color) { s.background = { color }; }
function circleIcon(s, x, y, ch, fill) {
  s.addShape("ellipse", { x, y, w: 0.55, h: 0.55, fill: { color: fill }, line: { type: "none" } });
  s.addText(ch, { x, y, w: 0.55, h: 0.55, align: "center", valign: "middle", fontSize: 20, color: NAVY, bold: true });
}
function kicker(s, t, color = CYAN) {
  s.addText(t.toUpperCase(), { x: M, y: 0.5, w: 8, h: 0.35, fontSize: 12, color, bold: true, charSpacing: 3, fontFace: BF });
}
function title(s, t, color = WHITE) {
  s.addText(t, { x: M, y: 0.82, w: 12, h: 0.9, fontSize: 34, color, bold: true, fontFace: HF });
}
function card(s, x, y, w, h, fill = CARD) {
  s.addShape("roundRect", { x, y, w, h, rectRadius: 0.09, fill: { color: fill }, line: { color: LINE, width: 1 } });
}

/* 1 — Title */
let s = p.addSlide(); bg(s, NAVY);
s.addShape("ellipse", { x: 10.3, y: -2.2, w: 6, h: 6, fill: { color: NAVY2 }, line: { type: "none" } });
s.addShape("roundRect", { x: M, y: 1.7, w: 0.9, h: 0.9, rectRadius: 0.12, fill: { color: BLUE }, line: { type: "none" } });
s.addText("◈", { x: M, y: 1.7, w: 0.9, h: 0.9, align: "center", valign: "middle", fontSize: 34, color: NAVY, bold: true });
s.addText("CivicLens", { x: 1.75, y: 1.7, w: 9, h: 0.9, fontSize: 46, bold: true, color: WHITE, fontFace: HF, valign: "middle" });
s.addText("AI-Powered Decision Intelligence Platform", { x: M, y: 3.0, w: 11, h: 0.7, fontSize: 26, color: CYAN, fontFace: HF });
s.addText("Turn messy civic data into decisions — ask, analyze, predict, recommend, and act.",
  { x: M, y: 3.8, w: 11, h: 0.6, fontSize: 16, color: MUT, fontFace: BF });
["Gemini", "Cloud Run", "BigQuery", "Vertex AI", "ADK"].forEach((t, i) => {
  s.addShape("roundRect", { x: M + i * 1.75, y: 4.8, w: 1.6, h: 0.5, rectRadius: 0.25, fill: { color: NAVY2 }, line: { color: LINE, width: 1 } });
  s.addText(t, { x: M + i * 1.75, y: 4.8, w: 1.6, h: 0.5, align: "center", valign: "middle", fontSize: 12, color: MUT, fontFace: BF });
});
s.addText("AI Decision Intelligence Challenge  ·  Google Cloud Ecosystem", { x: M, y: 6.6, w: 11, h: 0.4, fontSize: 12, color: MUT, fontFace: BF });

/* 2 — Problem */
s = p.addSlide(); bg(s, LIGHT);
kicker(s, "The Problem", BLUE); title(s, "Communities drown in data, but starve for decisions", INK);
const probs = [
  ["🗂️", "Siloed & heterogeneous", "Sensors, CSVs, PDFs, and free-text complaints never come together."],
  ["🧑‍💻", "Insight needs analysts", "The people who need answers can't write SQL or read dashboards."],
  ["🔍", "Signals stay buried", "Anomalies and emerging patterns surface only after they're crises."],
  ["⛔", "Insight ≠ action", "A dashboard flags a problem — but nothing actually happens next."],
];
probs.forEach((pr, i) => {
  const x = M + (i % 2) * 6.05, y = 2.0 + Math.floor(i / 2) * 2.15;
  card(s, x, y, 5.75, 1.9, WHITE);
  circleIcon(s, x + 0.35, y + 0.35, pr[0], "" + CYAN);
  s.addText(pr[1], { x: x + 1.1, y: y + 0.3, w: 4.4, h: 0.5, fontSize: 18, bold: true, color: INK, fontFace: HF });
  s.addText(pr[2], { x: x + 1.1, y: y + 0.85, w: 4.4, h: 0.9, fontSize: 13.5, color: "5A6785", fontFace: BF });
});

/* 3 — Solution loop */
s = p.addSlide(); bg(s, NAVY);
kicker(s, "The Solution"); title(s, "One platform that closes the loop");
const loop = [["Ask", "Natural language", BLUE], ["Analyze", "Data + RAG", CYAN], ["Predict", "Forecasts", BLUE],
["Recommend", "Ranked actions", CYAN], ["Act", "Automate", GOOD]];
loop.forEach((l, i) => {
  const x = M + i * 2.45;
  card(s, x, 2.6, 2.15, 1.9);
  s.addText(l[0], { x, y: 2.85, w: 2.15, h: 0.5, align: "center", fontSize: 20, bold: true, color: l[2], fontFace: HF });
  s.addText(l[1], { x, y: 3.4, w: 2.15, h: 0.6, align: "center", fontSize: 12.5, color: MUT, fontFace: BF });
  if (i < 4) s.addText("→", { x: x + 2.05, y: 2.6, w: 0.5, h: 1.9, align: "center", valign: "middle", fontSize: 24, color: MUT });
});
s.addText("A citizen, an NGO, or a city official asks a question — and gets an evidence-backed decision they can act on in one click.",
  { x: M, y: 5.1, w: 12, h: 0.8, fontSize: 16, color: CYAN, italic: true, fontFace: BF });
s.addText("Ships two domains deeply:  Environmental sustainability (air quality)  ·  Citizen engagement (311-style complaints)",
  { x: M, y: 6.0, w: 12, h: 0.5, fontSize: 13, color: MUT, fontFace: BF });

/* 4 — Features */
s = p.addSlide(); bg(s, LIGHT);
kicker(s, "Capabilities", BLUE); title(s, "Six capabilities, one workflow", INK);
const feats = [
  ["💬", "Conversational analytics", "NL question → SQL → answer, chart, and the query shown for transparency."],
  ["📄", "Grounded document Q&A", "Answers policy questions from real docs with citations. No source, no answer."],
  ["⚡", "Proactive anomaly detection", "Auto-surfaces complaint spikes & air-quality breaches — unprompted."],
  ["📈", "Predictive forecasting", "7-day forecast with a confidence band for complaints and AQI."],
  ["✅", "Recommendations", "Ranked, evidence-backed actions with expected impact."],
  ["🤖", "Workflow automation", "One-click dispatch + notification — the closed loop."],
];
feats.forEach((f, i) => {
  const x = M + (i % 3) * 4.05, y = 2.0 + Math.floor(i / 3) * 2.35;
  card(s, x, y, 3.8, 2.1, WHITE);
  circleIcon(s, x + 0.3, y + 0.32, f[0], CYAN);
  s.addText(f[1], { x: x + 0.3, y: y + 1.0, w: 3.2, h: 0.5, fontSize: 15.5, bold: true, color: INK, fontFace: HF });
  s.addText(f[2], { x: x + 0.3, y: y + 1.45, w: 3.3, h: 0.6, fontSize: 11.5, color: "5A6785", fontFace: BF });
});

/* 5 — Live demo highlights */
s = p.addSlide(); bg(s, NAVY);
kicker(s, "Live Prototype"); title(s, "Working, deployable, demo-ready");
const stats = [["133%", "complaint spike auto-flagged", BAD], ["337", "AQI breach detected (3d avg)", WARN],
["7-day", "forecast with confidence band", CYAN], ["1-click", "dispatch closes the loop", GOOD]];
stats.forEach((st, i) => {
  const x = M + i * 3.05; card(s, x, 2.3, 2.8, 2.0);
  s.addText(st[0], { x, y: 2.55, w: 2.8, h: 0.9, align: "center", fontSize: 40, bold: true, color: st[2], fontFace: HF });
  s.addText(st[1], { x: x + 0.15, y: 3.5, w: 2.5, h: 0.7, align: "center", fontSize: 12.5, color: MUT, fontFace: BF });
});
s.addText("Runs fully offline in a deterministic demo mode — add one Gemini API key to upgrade to live LLM answers. Same UI, smarter results.",
  { x: M, y: 4.9, w: 12, h: 0.7, fontSize: 15, color: CYAN, italic: true, fontFace: BF });
s.addText("Deployed as a single container on Cloud Run  ·  public HTTPS URL  ·  GitHub repository", { x: M, y: 5.8, w: 12, h: 0.5, fontSize: 13, color: MUT, fontFace: BF });

/* 6 — Architecture */
s = p.addSlide(); bg(s, LIGHT);
kicker(s, "Architecture", BLUE); title(s, "Built for the Google Cloud ecosystem", INK);
const layers = [
  ["Frontend", "Single-page app · self-rendered SVG charts · zero external CDN", BLUE],
  ["Cloud Run (FastAPI)", "Agent routing · NL→SQL · RAG · anomaly · forecast · recommend · automate", CYAN],
  ["AI layer", "Gemini (Vertex AI) for understanding & synthesis — deterministic fallback when offline", BLUE],
  ["Data layer", "Prototype: SQLite  →  Production: BigQuery + BigQuery ML + AlloyDB + Vertex AI Search", CYAN],
];
layers.forEach((l, i) => {
  const y = 2.0 + i * 1.15; card(s, M, y, 12, 1.0, WHITE);
  s.addShape("roundRect", { x: M + 0.2, y: y + 0.2, w: 0.15, h: 0.6, rectRadius: 0.05, fill: { color: l[2] }, line: { type: "none" } });
  s.addText(l[0], { x: M + 0.55, y: y + 0.12, w: 3.5, h: 0.76, valign: "middle", fontSize: 17, bold: true, color: INK, fontFace: HF });
  s.addText(l[1], { x: 4.7, y: y + 0.12, w: 8.1, h: 0.76, valign: "middle", fontSize: 12.5, color: "5A6785", fontFace: BF });
});
s.addText("Production mapping: statistical forecast → BigQuery ML ARIMA_PLUS · TF retrieval → Vertex AI Search · dispatch → Cloud Functions + Pub/Sub · routing → Agent Development Kit",
  { x: M, y: 6.75, w: 12, h: 0.5, fontSize: 11, color: "5A6785", italic: true, fontFace: BF });

/* 7 — Responsible AI */
s = p.addSlide(); bg(s, NAVY);
kicker(s, "Trust"); title(s, "Responsible & explainable by design");
const rai = [
  ["Grounded", "RAG cites sources; no source means no answer — not a hallucination."],
  ["Transparent", "The generated SQL is shown to the user with every analytics answer."],
  ["Human-in-the-loop", "CivicLens advises; a person clicks Dispatch. It never acts alone."],
  ["Honest uncertainty", "Forecasts ship with confidence bands, not false precision."],
];
rai.forEach((r, i) => {
  const x = M + (i % 2) * 6.05, y = 2.2 + Math.floor(i / 2) * 1.9;
  card(s, x, y, 5.75, 1.65);
  s.addText(r[0], { x: x + 0.35, y: y + 0.25, w: 5, h: 0.5, fontSize: 18, bold: true, color: CYAN, fontFace: HF });
  s.addText(r[1], { x: x + 0.35, y: y + 0.75, w: 5.1, h: 0.75, fontSize: 13, color: MUT, fontFace: BF });
});

/* 8 — Impact */
s = p.addSlide(); bg(s, LIGHT);
kicker(s, "Impact", BLUE); title(s, "Better decisions, measurable outcomes", INK);
const imp = [
  ["Citizens", "Ask anything about their neighborhood in plain language and get a clear, cited answer."],
  ["City staff", "Spot spikes days earlier and act before backlogs and health risks escalate."],
  ["NGOs & communities", "See which wards need outreach next, backed by real trend + forecast data."],
];
imp.forEach((im, i) => {
  const x = M + i * 4.05; card(s, x, 2.1, 3.8, 3.4, WHITE);
  s.addShape("roundRect", { x, y: 2.1, w: 3.8, h: 0.65, rectRadius: 0.09, fill: { color: BLUE }, line: { type: "none" } });
  s.addText(im[0], { x, y: 2.1, w: 3.8, h: 0.65, align: "center", valign: "middle", fontSize: 17, bold: true, color: WHITE, fontFace: HF });
  s.addText(im[1], { x: x + 0.3, y: 3.0, w: 3.2, h: 2.2, fontSize: 14, color: "5A6785", fontFace: BF, valign: "top" });
});
s.addText("From reactive dashboards → to proactive, decision-ready intelligence for community well-being.",
  { x: M, y: 5.9, w: 12, h: 0.6, fontSize: 15, color: INK, italic: true, bold: true, fontFace: BF });

/* 9 — Roadmap */
s = p.addSlide(); bg(s, NAVY);
kicker(s, "Roadmap"); title(s, "From prototype to city-scale");
const road = [
  ["Now", "Working prototype: full Ask→Act loop, Cloud Run deployable, Gemini-ready.", GOOD],
  ["Next", "Swap SQLite → BigQuery + BQML ARIMA_PLUS; Vertex AI Search for RAG at scale.", CYAN],
  ["Then", "ADK multi-agent orchestration; real ticketing/SMS via Cloud Functions + Pub/Sub.", BLUE],
  ["Vision", "Multimodal intake (photo of a pothole → auto-filed), more domains, live sensor streams.", WARN],
];
road.forEach((r, i) => {
  const y = 2.2 + i * 1.0; card(s, M, y, 12, 0.85);
  s.addText(r[0], { x: M + 0.3, y, w: 1.8, h: 0.85, valign: "middle", fontSize: 17, bold: true, color: r[2], fontFace: HF });
  s.addText(r[1], { x: 2.9, y, w: 9.9, h: 0.85, valign: "middle", fontSize: 13.5, color: MUT, fontFace: BF });
});
s.addText("CivicLens", { x: M, y: 6.5, w: 4, h: 0.5, fontSize: 18, bold: true, color: WHITE, fontFace: HF });
s.addText("Intelligent decisions for everyday community life.", { x: 3.0, y: 6.5, w: 9, h: 0.5, valign: "middle", fontSize: 13, color: CYAN, fontFace: BF });

p.writeFile({ fileName: "CivicLens_Pitch.pptx" }).then((f) => console.log("Saved", f));
