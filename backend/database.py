"""SQLite access + schema description shared across modules."""
import os
import sqlite3

DB_PATH = os.path.join(os.path.dirname(__file__), "civiclens.db")

# Human/LLM-readable schema used for NL->SQL grounding.
SCHEMA = """
Table air_quality: id, ts (ISO datetime), ward (text), pm25 (real), pm10 (real),
  aqi (integer), no2 (real), temperature (real). One row per sensor reading (4/day/ward).
Table complaints: id, ts (ISO datetime), ward (text), category (text), subcategory (text),
  description (text), status (Open|In Progress|Resolved), priority (Low|Medium|High).
Table documents: id, title, content, source.
Wards look like 'Ward 7 - Market District'.
Complaint categories: Waste Management, Water Supply, Roads, Streetlights, Noise,
  Air Pollution, Parks & Public Spaces, Public Safety.
""".strip()


def get_con():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    return con


def query(sql, params=()):
    con = get_con()
    try:
        rows = con.execute(sql, params).fetchall()
        return [dict(r) for r in rows]
    finally:
        con.close()


def ensure_seeded():
    if not os.path.exists(DB_PATH):
        from seed_data import build
        build()
