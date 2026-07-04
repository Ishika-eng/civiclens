"""Turn detected anomalies + forecasts into ranked, explainable recommendations."""
import ai
import anomaly
import forecast


_PLAYBOOK = {
    "Complaint spike": "Deploy a targeted response team to {ward} and open a dedicated tracking drive.",
    "Air quality breach": "Trigger the Air Quality Action Plan in {ward}: road sprinkling, pause "
                          "non-essential construction, issue a health advisory.",
    "Category surge": "Investigate root cause of the {metric} surge and reallocate crews.",
}


def build():
    findings = anomaly.detect()
    recs = []
    for f in findings:
        action = _PLAYBOOK.get(f["type"], "Review and assign an owner.").format(
            ward=f["ward"], metric=f["metric"])
        # attach a forward-looking signal where possible
        outlook = ""
        try:
            if f["type"] == "Complaint spike" and f["ward"].startswith("Ward"):
                fc = forecast.forecast_complaints(f["ward"])
                if "trend" in fc:
                    outlook = f"7-day forecast is {fc['trend']} (~{fc['next_value']:.0f}/day)."
            elif f["type"] == "Air quality breach":
                fc = forecast.forecast_aqi(f["ward"])
                if "trend" in fc:
                    outlook = f"AQI forecast is {fc['trend']} (~{fc['next_value']:.0f})."
        except Exception:
            pass

        rec = {
            "priority": f["severity"],
            "ward": f["ward"],
            "title": f"{f['type']} in {f['ward']}",
            "evidence": f"{f['metric']} at {f['value']} ({f['change_pct']:+d}% vs expected {f['expected']}). {outlook}".strip(),
            "action": action,
            "expected_impact": _impact(f),
            "source_finding": f,
        }
        recs.append(rec)

    # Optionally let Gemini polish the phrasing into an exec-ready brief.
    if ai.enabled() and recs:
        summary = ai.generate(
            "Write a 2-sentence executive summary for a city commissioner based on these "
            f"prioritized issues: {[{k: r[k] for k in ('title','evidence','action')} for r in recs]}",
            temperature=0.3)
    else:
        summary = (f"{len(recs)} issue(s) need attention. Top priority: {recs[0]['title']}."
                   if recs else "No significant issues detected in the current window.")
    return {"summary": summary, "recommendations": recs}


def _impact(f):
    if f["severity"] == "High":
        return "Prevents escalation and reduces backlog within 48 hours if acted on now."
    return "Stabilizes service levels and improves ward wellbeing score."
