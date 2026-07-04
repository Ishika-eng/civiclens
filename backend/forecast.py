"""Lightweight time-series forecasting (pure Python, no heavy deps).

Linear trend + recent-average blend with a simple confidence band derived from
residual spread. Good enough to demonstrate predictive analytics; swap for
BigQuery ML ARIMA_PLUS or Vertex AI Forecast in production.
"""
import statistics
from datetime import datetime, timedelta

from database import query


def _linreg(xs, ys):
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    denom = sum((x - mx) ** 2 for x in xs) or 1e-9
    slope = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / denom
    intercept = my - slope * mx
    return slope, intercept


def _forecast_series(days, values, horizon=7):
    xs = list(range(len(values)))
    slope, intercept = _linreg(xs, values)
    resid = [values[i] - (slope * i + intercept) for i in xs]
    sigma = statistics.pstdev(resid) if len(resid) > 1 else 0.0
    recent = statistics.mean(values[-5:])
    out = []
    last_day = datetime.fromisoformat(days[-1])
    for h in range(1, horizon + 1):
        x = len(values) - 1 + h
        trend = slope * x + intercept
        # blend trend with recent level so short series stay sane
        pred = 0.6 * trend + 0.4 * recent
        d = (last_day + timedelta(days=h)).date().isoformat()
        out.append({
            "day": d,
            "value": round(max(0, pred), 1),
            "lower": round(max(0, pred - 1.64 * sigma), 1),
            "upper": round(pred + 1.64 * sigma, 1),
        })
    return out, slope


def forecast_complaints(ward=None, horizon=7):
    if ward:
        rows = query(
            "SELECT substr(ts,1,10) AS day, COUNT(*) AS v FROM complaints "
            "WHERE ward=? GROUP BY day ORDER BY day", (ward,))
    else:
        rows = query(
            "SELECT substr(ts,1,10) AS day, COUNT(*) AS v FROM complaints "
            "GROUP BY day ORDER BY day")
    return _assemble(rows, horizon, "complaints/day", ward)


def forecast_aqi(ward, horizon=7):
    rows = query(
        "SELECT substr(ts,1,10) AS day, ROUND(AVG(aqi),0) AS v FROM air_quality "
        "WHERE ward=? GROUP BY day ORDER BY day", (ward,))
    return _assemble(rows, horizon, "avg AQI", ward)


def _assemble(rows, horizon, metric, ward):
    if len(rows) < 5:
        return {"error": "not enough history"}
    days = [r["day"] for r in rows]
    values = [float(r["v"]) for r in rows]
    fc, slope = _forecast_series(days, values, horizon)
    direction = "rising" if slope > 0.15 else "falling" if slope < -0.15 else "roughly flat"
    return {
        "metric": metric,
        "ward": ward or "All wards",
        "history": [{"day": d, "value": v} for d, v in zip(days, values)],
        "forecast": fc,
        "trend": direction,
        "next_value": fc[-1]["value"],
    }
