"""Conversational analytics: natural language question -> SQL -> answer + chart.

Uses Gemini for text-to-SQL when available; otherwise falls back to a keyword
intent matcher over safe, predefined queries. Every SQL statement is validated
to be a single read-only SELECT before it touches the database.
"""
import re

import ai
from database import SCHEMA, query

FORBIDDEN = re.compile(r"\b(insert|update|delete|drop|alter|create|attach|pragma|replace)\b", re.I)


def _safe_select(sql: str) -> bool:
    s = sql.strip().rstrip(";")
    if ";" in s:  # no multiple statements
        return False
    if not s.lower().startswith(("select", "with")):
        return False
    if FORBIDDEN.search(s):
        return False
    return True


def _chart_from_rows(rows, x, y, ctype="bar"):
    if not rows or x not in rows[0] or y not in rows[0]:
        return None
    return {
        "type": ctype,
        "labels": [str(r[x]) for r in rows],
        "series": [{"name": y, "data": [r[y] for r in rows]}],
    }


# ---------------- Gemini path ----------------
_SQL_SYSTEM = (
    "You are a data analyst for a city decision-intelligence platform. "
    "Given a SQLite schema and a user question, write ONE read-only SQLite SELECT "
    "query that answers it. Prefer GROUP BY aggregates suitable for a chart. Limit "
    "results to at most 30 rows. Return strict JSON: "
    '{"sql": "...", "chart_type": "bar|line", "x": "<column alias>", "y": "<column alias>"}. '
    "Use clear column aliases. Never write anything except a SELECT."
)


def _gemini_analyze(question: str):
    spec = ai.generate_json(
        f"SCHEMA:\n{SCHEMA}\n\nQUESTION: {question}", system=_SQL_SYSTEM
    )
    sql = (spec or {}).get("sql", "")
    if not sql or not _safe_select(sql):
        return None
    try:
        rows = query(sql)
    except Exception:
        return None
    chart = _chart_from_rows(rows, spec.get("x", ""), spec.get("y", ""), spec.get("chart_type", "bar"))
    answer = ai.generate(
        f"Question: {question}\n\nQuery results (JSON): {rows[:30]}\n\n"
        "Write a concise 2-3 sentence, plain-language answer for a city official. "
        "Mention concrete numbers. Do not invent data.",
        temperature=0.2,
    )
    if not answer:
        answer = f"Found {len(rows)} result(s) for your question."
    return {"answer": answer, "sql": sql, "chart": chart, "table": rows[:30], "source": "gemini"}


# ---------------- Rule-based fallback ----------------
def _rules_analyze(question: str):
    q = question.lower()
    has = lambda *w: any(k in q for k in w)
    air = has("air", "aqi", "pm2", "pm25", "pollution", "pm10")

    if air and has("trend", "over time", "daily", "day", "week", "forecast", "last"):
        sql = (
            "SELECT substr(ts,1,10) AS day, ROUND(AVG(aqi),0) AS avg_aqi "
            "FROM air_quality GROUP BY day ORDER BY day"
        )
        rows = query(sql)
        return _pack(f"Average AQI has ranged from about {min(r['avg_aqi'] for r in rows):.0f} to "
                     f"{max(r['avg_aqi'] for r in rows):.0f} across the period.",
                     sql, _chart_from_rows(rows, "day", "avg_aqi", "line"), rows)
    if air:
        sql = ("SELECT ward, ROUND(AVG(aqi),0) AS avg_aqi FROM air_quality "
               "GROUP BY ward ORDER BY avg_aqi DESC")
        rows = query(sql)
        worst = rows[0]
        return _pack(f"{worst['ward']} has the worst air quality with an average AQI of "
                     f"{worst['avg_aqi']:.0f}.", sql,
                     _chart_from_rows(rows, "ward", "avg_aqi", "bar"), rows)

    if has("category", "type"):
        sql = ("SELECT category, COUNT(*) AS complaints FROM complaints "
               "GROUP BY category ORDER BY complaints DESC")
        rows = query(sql)
        return _pack(f"'{rows[0]['category']}' is the top complaint category with "
                     f"{rows[0]['complaints']} complaints.", sql,
                     _chart_from_rows(rows, "category", "complaints"), rows)
    if has("status"):
        sql = "SELECT status, COUNT(*) AS complaints FROM complaints GROUP BY status ORDER BY complaints DESC"
        rows = query(sql)
        return _pack("Complaints broken down by resolution status.", sql,
                     _chart_from_rows(rows, "status", "complaints"), rows)
    if has("priority"):
        sql = "SELECT priority, COUNT(*) AS complaints FROM complaints GROUP BY priority ORDER BY complaints DESC"
        rows = query(sql)
        return _pack("Complaints broken down by priority.", sql,
                     _chart_from_rows(rows, "priority", "complaints"), rows)
    if has("trend", "over time", "daily", "day", "week"):
        sql = ("SELECT substr(ts,1,10) AS day, COUNT(*) AS complaints FROM complaints "
               "GROUP BY day ORDER BY day")
        rows = query(sql)
        return _pack(f"Daily complaint volume, peaking at {max(r['complaints'] for r in rows)} in a day.",
                     sql, _chart_from_rows(rows, "day", "complaints", "line"), rows)

    # default: complaints by ward
    sql = "SELECT ward, COUNT(*) AS complaints FROM complaints GROUP BY ward ORDER BY complaints DESC"
    rows = query(sql)
    return _pack(f"{rows[0]['ward']} has the most complaints ({rows[0]['complaints']}).", sql,
                 _chart_from_rows(rows, "ward", "complaints"), rows)


def _pack(answer, sql, chart, rows):
    return {"answer": answer, "sql": sql, "chart": chart, "table": rows[:30], "source": "rules"}


def analyze(question: str):
    if ai.enabled():
        result = _gemini_analyze(question)
        if result:
            return result
    return _rules_analyze(question)
