"""Workflow automation: turn a recommendation into a real side effect.

In the prototype this writes a dispatch record + a notification to SQLite (the
closed loop is visible in the UI). In production these become Cloud Functions +
Pub/Sub topics + real email/SMS/ticketing integrations.
"""
from datetime import datetime

from database import get_con, query


def create_dispatch(source_type, ward, action, detail=""):
    now = datetime.now().isoformat(timespec="seconds")
    con = get_con()
    try:
        cur = con.execute(
            "INSERT INTO dispatches (created_at, source_type, ward, action, status, detail) "
            "VALUES (?,?,?,?,?,?)", (now, source_type, ward, action, "Dispatched", detail))
        dispatch_id = cur.lastrowid
        msg = f"[CivicLens] Action dispatched for {ward}: {action}"
        con.execute(
            "INSERT INTO notifications (created_at, channel, recipient, message) VALUES (?,?,?,?)",
            (now, "email", f"ops-{ward.split(' ')[1].lower()}@city.gov", msg))
        con.commit()
    finally:
        con.close()
    return {"dispatch_id": dispatch_id, "status": "Dispatched", "notified": True, "message": msg}


def list_dispatches(limit=20):
    return query("SELECT * FROM dispatches ORDER BY id DESC LIMIT ?", (limit,))


def list_notifications(limit=20):
    return query("SELECT * FROM notifications ORDER BY id DESC LIMIT ?", (limit,))
