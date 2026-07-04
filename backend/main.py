"""CivicLens API + static frontend (single Cloud Run container)."""
import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

import ai
import analytics
import anomaly
import automation
import forecast
import rag
import recommend
from database import ensure_seeded, query

ensure_seeded()

app = FastAPI(title="CivicLens API", version="1.0")
app.add_middleware(
    CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"],
)

FRONTEND_DIR = os.path.join(os.path.dirname(__file__), "..", "frontend")


# ---------- models ----------
class ChatIn(BaseModel):
    message: str


class ActIn(BaseModel):
    ward: str
    action: str
    source_type: str = "recommendation"
    detail: str = ""


# ---------- routes ----------
@app.get("/api/health")
def health():
    return {"status": "ok", "ai": "gemini" if ai.enabled() else "offline-fallback"}


@app.get("/api/stats")
def stats():
    total_c = query("SELECT COUNT(*) c FROM complaints")[0]["c"]
    open_c = query("SELECT COUNT(*) c FROM complaints WHERE status='Open'")[0]["c"]
    high_c = query("SELECT COUNT(*) c FROM complaints WHERE priority='High' AND status!='Resolved'")[0]["c"]
    avg_aqi = query("SELECT ROUND(AVG(aqi),0) a FROM air_quality WHERE substr(ts,1,10) >= date('now','-3 day')")
    resolved = query("SELECT COUNT(*) c FROM complaints WHERE status='Resolved'")[0]["c"]
    rate = round(resolved / total_c * 100) if total_c else 0
    worst = query("SELECT ward, ROUND(AVG(aqi),0) a FROM air_quality "
                  "WHERE substr(ts,1,10) >= date('now','-3 day') GROUP BY ward ORDER BY a DESC LIMIT 1")
    return {
        "total_complaints": total_c,
        "open_complaints": open_c,
        "high_priority": high_c,
        "resolution_rate": rate,
        "avg_aqi": (avg_aqi[0]["a"] if avg_aqi and avg_aqi[0]["a"] else 0),
        "worst_air_ward": worst[0]["ward"] if worst else "-",
        "ai_mode": "Gemini" if ai.enabled() else "Offline fallback",
    }


@app.post("/api/chat")
def chat(body: ChatIn):
    msg = body.message.strip()
    q = msg.lower()
    doc_words = ("policy", "rule", "charter", "standard", "allowed", "fine", "how many days",
                 "sla", "target", "supposed to", "required", "guideline", "regulation",
                 "what should", "responsibility", "escalat")
    if any(w in q for w in doc_words):
        res = rag.ask(msg)
        res["mode"] = "document"
        return res
    res = analytics.analyze(msg)
    res["mode"] = "analytics"
    return res


@app.get("/api/insights")
def insights():
    return {"findings": anomaly.detect()}


@app.get("/api/recommendations")
def recommendations():
    return recommend.build()


@app.get("/api/forecast")
def get_forecast(metric: str = "complaints", ward: str = ""):
    if metric == "aqi":
        return forecast.forecast_aqi(ward or "Ward 3 - Industrial East")
    return forecast.forecast_complaints(ward or None)


@app.post("/api/act")
def act(body: ActIn):
    return automation.create_dispatch(body.source_type, body.ward, body.action, body.detail)


@app.get("/api/dispatches")
def dispatches():
    return {"dispatches": automation.list_dispatches(), "notifications": automation.list_notifications()}


@app.get("/api/wards")
def wards():
    return {"wards": [r["ward"] for r in query("SELECT DISTINCT ward FROM complaints ORDER BY ward")]}


# ---------- static frontend ----------
if os.path.isdir(FRONTEND_DIR):
    app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")

    @app.get("/")
    def index():
        return FileResponse(os.path.join(FRONTEND_DIR, "index.html"))


if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", "8080"))
    uvicorn.run("main:app", host="0.0.0.0", port=port, reload=False)
