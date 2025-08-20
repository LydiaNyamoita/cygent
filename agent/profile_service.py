# agent/profile_service.py
import sqlite3
from pathlib import Path
from datetime import datetime, timedelta
DB_PATH = Path(__file__).resolve().parents[1] / "data" / "cyber_agent.db"

def _conn(): return sqlite3.connect(DB_PATH)

def user_summary(user_id: str, days: int = 30):
    since = (datetime.now() - timedelta(days=days)).isoformat()
    with _conn() as conn:
        cur = conn.cursor()
        # URL checks & risk
        cur.execute("""
          SELECT LOWER(COALESCE(risk,'')) AS r, COUNT(*) FROM url_checks
          WHERE user_id=? AND timestamp>=? GROUP BY r
        """, (user_id, since))
        risk_counts = {r or "unknown": c for r, c in cur.fetchall()}

        # Password checks (from events)
        cur.execute("""
          SELECT json_extract(payload,'$.reused') as reused, COUNT(*) 
          FROM events 
          WHERE user_id=? AND event_type='password_check' AND timestamp>=?
          GROUP BY reused
        """, (user_id, since))
        pw = {("reused" if bool(r) else "unique"): c for r, c in cur.fetchall()}

        # Nudges
        cur.execute("""
          SELECT behavior, COUNT(*) FROM nudge_log 
          WHERE user_id=? AND timestamp>=? GROUP BY behavior
        """, (user_id, since))
        nudges = dict(cur.fetchall())

    total_checks = sum(risk_counts.values())
    high_rate = (risk_counts.get("high",0) / total_checks) if total_checks else 0
    reuse_rate = (pw.get("reused",0) / (pw.get("reused",0)+pw.get("unique",0))) if (pw.get("reused",0)+pw.get("unique",0)) else 0

    return {
        "user_id": user_id,
        "window_days": days,
        "risk_counts": risk_counts,
        "password": {"reuse_rate": reuse_rate, "counts": pw},
        "nudges": nudges,
        "high_risk_rate": high_rate
    }
