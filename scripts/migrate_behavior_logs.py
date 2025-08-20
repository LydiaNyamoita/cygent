#!/usr/bin/env python3
import json
import sqlite3
from pathlib import Path

DB_PATH = Path("data/cyber_agent.db")

def ensure_tables(conn):
    cur = conn.cursor()
    cur.executescript("""
    PRAGMA journal_mode=WAL;

    CREATE TABLE IF NOT EXISTS url_checks(
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      timestamp TEXT,
      user_id TEXT,
      url TEXT,
      risk TEXT,
      message TEXT,
      extra TEXT
    );
    CREATE INDEX IF NOT EXISTS idx_url_checks_user_time ON url_checks(user_id, timestamp);
    CREATE INDEX IF NOT EXISTS idx_url_checks_url ON url_checks(url);

    CREATE TABLE IF NOT EXISTS nudge_log(
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      timestamp TEXT,
      user_id TEXT,
      behavior TEXT,
      nudge TEXT
    );
    CREATE INDEX IF NOT EXISTS idx_nudge_user_time ON nudge_log(user_id, timestamp);

    CREATE TABLE IF NOT EXISTS events(
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      timestamp TEXT,
      event_type TEXT,
      user_id TEXT,
      payload TEXT
    );
    CREATE INDEX IF NOT EXISTS idx_events_type_time ON events(event_type, timestamp);
    """)
    conn.commit()

def table_exists(conn, name):
    cur = conn.cursor()
    cur.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=? LIMIT 1", (name,))
    return cur.fetchone() is not None

def migrate_user_behavior_to_events(conn):
    if not table_exists(conn, "user_behavior_log"):
        return 0
    cur = conn.cursor()
    rows = cur.execute("SELECT user_id, action, timestamp, metadata FROM user_behavior_log").fetchall()
    inserted = 0
    for user_id, action, ts, metadata in rows:
        try:
            payload = json.dumps({"metadata": json.loads(metadata) if metadata else {}, "source": "user_behavior_log"})
        except Exception:
            payload = json.dumps({"metadata": metadata or {}, "source": "user_behavior_log"})
        cur.execute(
            "INSERT INTO events (timestamp, event_type, user_id, payload) VALUES (?, ?, ?, ?)",
            (ts, action or "unknown", user_id or "user_anon", payload)
        )
        inserted += 1
    conn.commit()
    return inserted

def backfill_url_checks_from_events(conn):
    """Best-effort: if events payload contains URL/risk/message, copy into url_checks."""
    cur = conn.cursor()
    # load events that look like URL checks
    events = cur.execute("""
      SELECT id, timestamp, user_id, event_type, payload
      FROM events
      WHERE event_type IN ('url_check','phishing_check')
    """).fetchall()

    inserted = 0
    for eid, ts, user_id, etype, payload in events:
        url = None
        risk = None
        message = None
        extra = {}

        try:
            data = json.loads(payload) if payload else {}
        except Exception:
            data = {"raw": payload}

        # Common shapes you might have stored earlier
        meta = data.get("metadata") or data.get("result") or data
        if isinstance(meta, dict):
            url = meta.get("url") or meta.get("text") or meta.get("target") or None
            risk = (meta.get("risk") or "").lower() or None
            message = meta.get("message") or meta.get("reason") or None
            extra = meta
        else:
            # plain string payload
            message = str(meta)

        cur.execute("""
            INSERT INTO url_checks (timestamp, user_id, url, risk, message, extra)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (ts, user_id or "user_anon", url, risk or "unknown", message or "Imported from events", json.dumps(extra)))
        inserted += 1

    conn.commit()
    return inserted

def main():
    if not DB_PATH.exists():
        raise SystemExit(f"DB not found at {DB_PATH}")

    conn = sqlite3.connect(DB_PATH)
    try:
        ensure_tables(conn)
        ins_events = migrate_user_behavior_to_events(conn)
        ins_url = backfill_url_checks_from_events(conn)
        print(f"[ok] events inserted: {ins_events}")
        print(f"[ok] url_checks inserted: {ins_url}")
    finally:
        conn.close()

if __name__ == "__main__":
    main()
