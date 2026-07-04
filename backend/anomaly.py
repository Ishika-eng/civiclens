"""Proactive anomaly & pattern detection over the last window of data.

Pure-statistics (z-score / recent-vs-baseline) so it needs no LLM, but each
finding is handed to Gemini (if available) for a plain-language explanation.
"""
import statistics
from datetime import datetime, timedelta

import ai
from database import query


def _iso_days_ago(n):
    return (datetime.now() - timedelta(days=n)).date().isoformat()


def detect():
    findings = []
    findings += _complaint_ward_spikes()
    findings += _aqi_breaches()
    findings += _category_surge()
    findings.sort(key=lambda f: f["severity_score"], reverse=True)
    for f in findings:
        f["explanation"] = _explain(f)
    return findings


def _complaint_ward_spikes():
    # last 7 days per ward vs prior baseline (per-day average)
    recent = {r["ward"]: r["v"] for r in query(
        "SELECT ward, COUNT(*) AS v FROM complaints WHERE substr(ts,1,10) >= ? GROUP BY ward",
        (_iso_days_ago(7),))}
    base = query(
        "SELECT ward, COUNT(*)/60.0 AS per_day FROM complaints "
        "WHERE substr(ts,1,10) < ? GROUP BY ward", (_iso_days_ago(7),))
    base_map = {r["ward"]: r["per_day"] for r in base}
    out = []
    for ward, cnt in recent.items():
        expected = base_map.get(ward, 0.5) * 7
        if expected < 3:
            continue
        ratio = cnt / expected
        if ratio >= 1.6:
            out.append({
                "type": "Complaint spike",
                "ward": ward,
                "metric": "complaints (7d)",
                "value": cnt,
                "expected": round(expected, 1),
                "change_pct": round((ratio - 1) * 100),
                "severity": "High" if ratio >= 2 else "Medium",
                "severity_score": ratio,
            })
    return out


def _aqi_breaches():
    rows = query(
        "SELECT ward, ROUND(AVG(aqi),0) AS avg_aqi, MAX(aqi) AS max_aqi FROM air_quality "
        "WHERE substr(ts,1,10) >= ? GROUP BY ward", (_iso_days_ago(3),))
    out = []
    for r in rows:
        if r["avg_aqi"] >= 200:
            out.append({
                "type": "Air quality breach",
                "ward": r["ward"],
                "metric": "avg AQI (3d)",
                "value": r["avg_aqi"],
                "expected": 200,
                "change_pct": round((r["avg_aqi"] / 200 - 1) * 100),
                "severity": "High" if r["avg_aqi"] >= 300 else "Medium",
                "severity_score": r["avg_aqi"] / 100,
            })
    return out


def _category_surge():
    recent = query(
        "SELECT category, COUNT(*) AS v FROM complaints WHERE substr(ts,1,10) >= ? "
        "GROUP BY category ORDER BY v DESC LIMIT 1", (_iso_days_ago(7),))
    if not recent:
        return []
    top = recent[0]
    prior = query(
        "SELECT COUNT(*)/8.0 AS per_week FROM complaints "
        "WHERE category=? AND substr(ts,1,10) < ?", (top["category"], _iso_days_ago(7)))
    expected = (prior[0]["per_week"] if prior else 0) or 1
    ratio = top["v"] / expected
    if ratio >= 1.5:
        return [{
            "type": "Category surge",
            "ward": "Citywide",
            "metric": f"{top['category']} (7d)",
            "value": top["v"],
            "expected": round(expected, 1),
            "change_pct": round((ratio - 1) * 100),
            "severity": "Medium",
            "severity_score": ratio,
        }]
    return []


def _explain(f):
    prompt = (
        f"A city monitoring system detected: {f['type']} in {f['ward']}. "
        f"Metric {f['metric']} is {f['value']} vs expected {f['expected']} "
        f"({f['change_pct']:+d}%). Write ONE short sentence explaining the concern "
        f"to a city official. Be factual, no fluff."
    )
    text = ai.generate(prompt, temperature=0.2)
    if text:
        return text
    return (f"{f['metric']} in {f['ward']} is {f['value']} — {f['change_pct']:+d}% "
            f"versus the expected {f['expected']}, warranting attention.")
