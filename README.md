# CivicLens 🏙️ — AI-Powered Decision Intelligence Platform

> Turn messy civic data into decisions. Ask questions in plain language, surface
> anomalies automatically, forecast what's next, get evidence-backed
> recommendations, and trigger automated action — all in one place.

Built for the **AI Decision Intelligence** challenge on the Google Cloud ecosystem
(Gemini · Cloud Run · BigQuery · ADK).

![status](https://img.shields.io/badge/status-prototype-blue) ![cloud](https://img.shields.io/badge/Cloud%20Run-ready-4f8cff) ![ai](https://img.shields.io/badge/Gemini-optional-22d3ee)

---

## The loop: Ask → Analyze → Predict → Recommend → Act

| Capability | What it does | Where |
|---|---|---|
| 💬 **Conversational analytics** | Natural-language question → SQL → answer **+ chart + the SQL** (explainable) | `analytics.py` |
| 📄 **Grounded document Q&A (RAG)** | Answers city-policy questions with **citations**; refuses when no source | `rag.py` |
| ⚡ **Proactive anomaly detection** | Auto-surfaces complaint spikes & air-quality breaches — no query needed | `anomaly.py` |
| 📈 **Predictive forecasting** | 7-day forecast with confidence band for complaints/AQI | `forecast.py` |
| ✅ **Recommendations** | Ranked, evidence-backed actions with expected impact | `recommend.py` |
| 🤖 **Workflow automation** | One-click **dispatch + notification** — the closed loop | `automation.py` |

Two civic domains ship deeply: **environmental sustainability** (air quality) and
**citizen engagement / public services** (311-style complaints).

## Runs anywhere, with or without a key

The app runs fully **offline in demo mode** using deterministic statistical models
and a keyword intent-matcher, so nothing breaks in a live demo. Add a
`GEMINI_API_KEY` and it upgrades to real **Gemini** text-to-SQL, RAG synthesis,
and natural-language explanations — same UI, smarter answers. The badge in the
header shows which mode is live.

---

## Quick start (local)

```bash
cd civiclens
python3.13 -m venv .venv && source .venv/bin/activate   # Python 3.11–3.13
pip install -r backend/requirements.txt
cd backend && python seed_data.py && python main.py
# open http://localhost:8080
```

Optional — enable real Gemini:
```bash
export GEMINI_API_KEY=your_key_here        # from Google AI Studio
```

## Run with Docker

```bash
docker build -t civiclens .
docker run -p 8080:8080 -e GEMINI_API_KEY=$GEMINI_API_KEY civiclens
```

## Deploy to Google Cloud Run

```bash
gcloud run deploy civiclens \
  --source . \
  --region asia-south1 \
  --allow-unauthenticated \
  --set-env-vars GEMINI_API_KEY=YOUR_KEY,GEMINI_MODEL=gemini-2.5-flash
```

Cloud Run builds the `Dockerfile`, seeds the demo DB at build time, and returns a
public HTTPS URL — that's your submission deployment link.

---

## Architecture

```
Browser SPA (SVG charts, zero external CDN)
        │  /api/*
Cloud Run container ── FastAPI
        ├─ analytics (NL→SQL)      ┐
        ├─ rag (grounded Q&A)      │ Gemini (Vertex AI) when key present,
        ├─ anomaly / forecast      │ deterministic fallback otherwise
        ├─ recommend               ┘
        └─ automation (dispatch + notify)
        │
   SQLite (prototype)  ──►  swap for BigQuery + BQML + AlloyDB in production
```

**Production mapping:** SQLite→BigQuery/AlloyDB, statistical forecast→BigQuery ML
`ARIMA_PLUS`, TF retrieval→Vertex AI Search, dispatch→Cloud Functions + Pub/Sub,
agent routing→Agent Development Kit (ADK).

## API

| Method | Route | Purpose |
|---|---|---|
| POST | `/api/chat` | Unified NL endpoint (routes analytics vs. document Q&A) |
| GET | `/api/stats` | KPI dashboard numbers |
| GET | `/api/insights` | Detected anomalies |
| GET | `/api/forecast?metric=complaints\|aqi&ward=` | Time-series forecast |
| GET | `/api/recommendations` | Ranked recommendations + summary |
| POST | `/api/act` | Dispatch an action (creates dispatch + notification) |
| GET | `/api/dispatches` | Action log |

## Responsible AI

Grounded RAG (no source → no answer), transparent generated SQL shown to the user,
PII-light synthetic data, confidence bands on forecasts, and a human-in-the-loop
"Dispatch" step — CivicLens advises, humans decide.

## Tech stack

FastAPI · Python 3 · SQLite · vanilla-JS SPA with hand-rolled SVG charts ·
Google Gemini (optional) · Docker · Cloud Run.

## Project layout

```
civiclens/
├─ backend/   main.py, analytics.py, rag.py, anomaly.py, forecast.py,
│             recommend.py, automation.py, ai.py, database.py, seed_data.py
├─ frontend/  index.html, styles.css, app.js
├─ Dockerfile, .env.example, README.md
```

---
Built with ❤️ for better community decisions.
