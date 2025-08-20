

# # utils/logger.py
# import sqlite3
# import json
# from datetime import datetime
# from pathlib import Path

# PROJECT_ROOT = Path(__file__).resolve().parents[1]
# DB_PATH = PROJECT_ROOT / "data" / "cyber_agent.db"
# CSV_PATH = PROJECT_ROOT / "user_behavior_log.csv"  # legacy

# def _connect():
#     return sqlite3.connect(DB_PATH)

# def _now():
#     return datetime.now().isoformat()

# def init_db():
#     DB_PATH.parent.mkdir(exist_ok=True)
#     conn = _connect()
#     cur = conn.cursor()

#     # Core tables
#     cur.execute("""
#     CREATE TABLE IF NOT EXISTS url_checks (
#       id INTEGER PRIMARY KEY AUTOINCREMENT,
#       timestamp TEXT,
#       user_id TEXT,
#       url TEXT,
#       risk TEXT,
#       message TEXT,
#       extra TEXT
#     )""")
#     cur.execute("CREATE INDEX IF NOT EXISTS idx_url_checks_user_time ON url_checks(user_id, timestamp)")
#     cur.execute("CREATE INDEX IF NOT EXISTS idx_url_checks_url ON url_checks(url)")

#     cur.execute("""
#     CREATE TABLE IF NOT EXISTS nudge_log (
#       id INTEGER PRIMARY KEY AUTOINCREMENT,
#       timestamp TEXT,
#       user_id TEXT,
#       behavior TEXT,
#       nudge TEXT
#     )""")
#     cur.execute("CREATE INDEX IF NOT EXISTS idx_nudge_user_time ON nudge_log(user_id, timestamp)")

#     cur.execute("""
#     CREATE TABLE IF NOT EXISTS events (
#       id INTEGER PRIMARY KEY AUTOINCREMENT,
#       timestamp TEXT,
#       event_type TEXT,
#       user_id TEXT,
#       payload TEXT
#     )""")
#     cur.execute("CREATE INDEX IF NOT EXISTS idx_events_type_time ON events(event_type, timestamp)")

#     # NEW: dedicated password_checks table
#     cur.execute("""
#     CREATE TABLE IF NOT EXISTS password_checks (
#       id INTEGER PRIMARY KEY AUTOINCREMENT,
#       timestamp TEXT,
#       user_id TEXT,
#       verdict TEXT,            -- 'high' | 'medium' | 'low'
#       reused INTEGER,          -- 0/1
#       score INTEGER,           -- 0..4
#       length INTEGER,
#       classes INTEGER,
#       entropy REAL,
#       issues TEXT,             -- JSON array
#       suggestions TEXT,        -- JSON array
#       raw_payload TEXT         -- full JSON for traceability
#     )""")
#     cur.execute("CREATE INDEX IF NOT EXISTS idx_pw_user_time ON password_checks(user_id, timestamp)")

#     conn.commit()
#     conn.close()

# def log_url_check(user_id: str, url: str, risk: str, message: str, extra: dict | None = None):
#     conn = _connect()
#     cur = conn.cursor()
#     cur.execute("""
#       INSERT INTO url_checks (timestamp, user_id, url, risk, message, extra)
#       VALUES (?, ?, ?, ?, ?, ?)
#     """, (_now(), user_id, url, risk, message, json.dumps(extra or {}, ensure_ascii=False)))
#     conn.commit()
#     conn.close()

# def log_nudge(user_id: str, behavior: str, nudge: str):
#     conn = _connect()
#     cur = conn.cursor()
#     cur.execute("""
#       INSERT INTO nudge_log (timestamp, user_id, behavior, nudge)
#       VALUES (?, ?, ?, ?)
#     """, (_now(), user_id, behavior, nudge))
#     conn.commit()
#     conn.close()

# def log_event(event_type: str, user_id: str, payload: dict | None = None):
#     conn = _connect()
#     cur = conn.cursor()
#     cur.execute("""
#       INSERT INTO events (timestamp, event_type, user_id, payload)
#       VALUES (?, ?, ?, ?)
#     """, (_now(), event_type, user_id, json.dumps(payload or {}, ensure_ascii=False)))
#     conn.commit()
#     conn.close()

# # NEW: dedicated password logging
# def log_password_check(user_id: str, resp: dict):
#     strength = resp.get("strength") or {}
#     conn = _connect()
#     cur = conn.cursor()
#     cur.execute("""
#       INSERT INTO password_checks
#         (timestamp, user_id, verdict, reused, score, length, classes, entropy, issues, suggestions, raw_payload)
#       VALUES
#         (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
#     """, (
#         _now(),
#         resp.get("user_id") or user_id,
#         resp.get("verdict"),
#         1 if resp.get("reused") else 0,
#         int(strength.get("score") or 0),
#         int(strength.get("length") or 0),
#         int(strength.get("classes") or 0),
#         float(strength.get("entropy_bits") or 0.0),
#         json.dumps(strength.get("issues") or [], ensure_ascii=False),
#         json.dumps(strength.get("suggestions") or [], ensure_ascii=False),
#         json.dumps(resp, ensure_ascii=False),
#     ))
#     conn.commit()
#     conn.close()

# # ---- Compat shim ----
# def log_behavior(user_id: str, event_type: str, payload: dict | None = None):
#     log_event(event_type=event_type, user_id=user_id, payload=payload or {})

# # ---- Optional legacy migration (unchanged) ----
# def migrate_legacy_csv_if_present():
#     try:
#         if not CSV_PATH.exists():
#             return 0
#         import csv
#         conn = _connect()
#         cur = conn.cursor()
#         with CSV_PATH.open(newline='', encoding='utf-8') as f:
#             reader = csv.DictReader(f)
#             rows = 0
#             for row in reader:
#                 cur.execute("""
#                   INSERT INTO events (timestamp, event_type, user_id, payload)
#                   VALUES (?, ?, ?, ?)
#                 """, (
#                     row.get("timestamp") or _now(),
#                     row.get("event_type") or "unknown",
#                     row.get("user_id") or "user_anon",
#                     json.dumps(row, ensure_ascii=False)
#                 ))
#                 rows += 1
#         conn.commit()
#         conn.close()
#         CSV_PATH.rename(CSV_PATH.with_name("user_behavior_log.migrated.csv"))
#         return rows
#     except Exception:
#         return 0

# def get_behavior_trends():
#     conn = _connect()
#     cur = conn.cursor()
#     cur.execute("""
#       SELECT substr(timestamp, 1, 10) AS date, event_type, COUNT(*)
#       FROM events
#       GROUP BY date, event_type
#       ORDER BY date DESC, event_type
#     """)
#     rows = [{"date": r[0], "event_type": r[1], "count": r[2]} for r in cur.fetchall()]
#     conn.close()
#     return rows


# utils/logger.py
import sqlite3
import json
from datetime import datetime
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DB_PATH = PROJECT_ROOT / "data" / "cyber_agent.db"
CSV_PATH = PROJECT_ROOT / "user_behavior_log.csv"  # legacy

def _connect():
    return sqlite3.connect(DB_PATH)

def _now():
    return datetime.now().isoformat()

# def init_db():
#     DB_PATH.parent.mkdir(exist_ok=True)
#     conn = _connect()
#     cur = conn.cursor()

#     # Core tables
#     cur.execute("""
#     CREATE TABLE IF NOT EXISTS url_checks (
#       id INTEGER PRIMARY KEY AUTOINCREMENT,
#       timestamp TEXT,
#       user_id TEXT,
#       url TEXT,
#       risk TEXT,
#       message TEXT,
#       extra TEXT
#     )""")
#     cur.execute("CREATE INDEX IF NOT EXISTS idx_url_checks_user_time ON url_checks(user_id, timestamp)")
#     cur.execute("CREATE INDEX IF NOT EXISTS idx_url_checks_url ON url_checks(url)")

#     cur.execute("""
#     CREATE TABLE IF NOT EXISTS nudge_log (
#       id INTEGER PRIMARY KEY AUTOINCREMENT,
#       timestamp TEXT,
#       user_id TEXT,
#       behavior TEXT,
#       nudge TEXT
#     )""")
#     cur.execute("CREATE INDEX IF NOT EXISTS idx_nudge_user_time ON nudge_log(user_id, timestamp)")

#     cur.execute("""
#     CREATE TABLE IF NOT EXISTS events (
#       id INTEGER PRIMARY KEY AUTOINCREMENT,
#       timestamp TEXT,
#       event_type TEXT,
#       user_id TEXT,
#       payload TEXT
#     )""")
#     cur.execute("CREATE INDEX IF NOT EXISTS idx_events_type_time ON events(event_type, timestamp)")

#     # 🔐 Dedicated table for password checks (so Streamlit tab 5 always fills)
#     cur.execute("""
#     CREATE TABLE IF NOT EXISTS password_checks (
#       id INTEGER PRIMARY KEY AUTOINCREMENT,
#       timestamp TEXT,
#       user_id TEXT,
#       verdict TEXT,         -- 'high'|'medium'|'low'
#       reused INTEGER,       -- 0/1
#       score INTEGER,        -- 0..4 (strength score)
#       length INTEGER,
#       classes INTEGER,
#       entropy REAL,
#       message TEXT,
#       source TEXT,          -- 'content'|'popup'|...
#       page_url TEXT
#     )""")
#     cur.execute("CREATE INDEX IF NOT EXISTS idx_pw_user_time ON password_checks(user_id, timestamp)")

#     conn.commit()
#     conn.close()

def init_db():
    DB_PATH.parent.mkdir(exist_ok=True)
    conn = _connect()
    cur = conn.cursor()

    # Core tables
    cur.execute("""
    CREATE TABLE IF NOT EXISTS url_checks (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      timestamp TEXT,
      user_id TEXT,
      url TEXT,
      risk TEXT,
      message TEXT,
      extra TEXT
    )""")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_url_checks_user_time ON url_checks(user_id, timestamp)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_url_checks_url ON url_checks(url)")

    cur.execute("""
    CREATE TABLE IF NOT EXISTS nudge_log (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      timestamp TEXT,
      user_id TEXT,
      behavior TEXT,
      nudge TEXT
    )""")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_nudge_user_time ON nudge_log(user_id, timestamp)")

    cur.execute("""
    CREATE TABLE IF NOT EXISTS events (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      timestamp TEXT,
      event_type TEXT,
      user_id TEXT,
      payload TEXT
    )""")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_events_type_time ON events(event_type, timestamp)")

    # --- Password checks table (new) ---
    cur.execute("""
    CREATE TABLE IF NOT EXISTS password_checks (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      timestamp TEXT,
      user_id TEXT,
      verdict TEXT,        -- 'high' / 'medium' / 'ok'
      reused INTEGER,      -- 0/1
      score INTEGER,       -- 0..4
      length INTEGER,      -- password length
      classes INTEGER,     -- 1..4 character classes present
      entropy REAL,        -- entropy_bits
      message TEXT,        -- feedback message
      source TEXT,         -- 'extension' | 'api' | etc
      page_url TEXT        -- page where it was typed (if provided)
    )""")

    # MIGRATE: add any missing columns (older DBs)
    cur.execute("PRAGMA table_info(password_checks)")
    have_cols = {row[1] for row in cur.fetchall()}
    want_cols = {
        "timestamp","user_id","verdict","reused","score","length",
        "classes","entropy","message","source","page_url"
    }
    missing = want_cols - have_cols
    for col in sorted(missing):
        if col in {"message","source","page_url"}:
            cur.execute(f"ALTER TABLE password_checks ADD COLUMN {col} TEXT")
        elif col in {"entropy"}:
            cur.execute(f"ALTER TABLE password_checks ADD COLUMN {col} REAL")
        elif col in {"reused","score","length","classes"}:
            cur.execute(f"ALTER TABLE password_checks ADD COLUMN {col} INTEGER")
        elif col in {"verdict","user_id","timestamp"}:
            cur.execute(f"ALTER TABLE password_checks ADD COLUMN {col} TEXT")
        # (SQLite doesn't support IF NOT EXISTS per column; this is fine.)

    conn.commit()
    conn.close()


def log_url_check(user_id: str, url: str, risk: str, message: str, extra: dict | None = None):
    conn = _connect()
    cur = conn.cursor()
    cur.execute("""
      INSERT INTO url_checks (timestamp, user_id, url, risk, message, extra)
      VALUES (?, ?, ?, ?, ?, ?)
    """, (_now(), user_id, url, risk, message, json.dumps(extra or {}, ensure_ascii=False)))
    conn.commit()
    conn.close()

def log_nudge(user_id: str, behavior: str, nudge: str):
    conn = _connect()
    cur = conn.cursor()
    cur.execute("""
      INSERT INTO nudge_log (timestamp, user_id, behavior, nudge)
      VALUES (?, ?, ?, ?)
    """, (_now(), user_id, behavior, nudge))
    conn.commit()
    conn.close()

def log_event(event_type: str, user_id: str, payload: dict | None = None):
    conn = _connect()
    cur = conn.cursor()
    cur.execute("""
      INSERT INTO events (timestamp, event_type, user_id, payload)
      VALUES (?, ?, ?, ?)
    """, (_now(), event_type, user_id, json.dumps(payload or {}, ensure_ascii=False)))
    conn.commit()
    conn.close()

# ✅ NEW: direct writer for password_checks table
def log_password_check_row(
    user_id: str,
    verdict: str,
    reused: bool,
    score: int,
    length: int | None,
    classes: int | None,
    entropy: float | None,
    message: str,
    source: str | None = None,
    page_url: str | None = None,
):
    conn = _connect()
    cur = conn.cursor()
    cur.execute("""
      INSERT INTO password_checks
        (timestamp, user_id, verdict, reused, score, length, classes, entropy, message, source, page_url)
      VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        _now(), user_id, verdict, int(bool(reused)),
        int(score or 0),
        int(length or 0),
        int(classes or 0),
        float(entropy or 0.0),
        message or "",
        source or "",
        page_url or "",
    ))
    conn.commit()
    conn.close()

# ---- Compat shim ----
def log_behavior(user_id: str, event_type: str, payload: dict | None = None):
    log_event(event_type=event_type, user_id=user_id, payload=payload or {})

def migrate_legacy_csv_if_present():
    if not CSV_PATH.exists():
        return 0
    try:
        import csv
        conn = _connect()
        cur = conn.cursor()
        with CSV_PATH.open(newline='', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            rows = 0
            for row in reader:
                cur.execute("""
                  INSERT INTO events (timestamp, event_type, user_id, payload)
                  VALUES (?, ?, ?, ?)
                """, (
                    row.get("timestamp") or _now(),
                    row.get("event_type") or "unknown",
                    row.get("user_id") or "user_anon",
                    json.dumps(row, ensure_ascii=False)
                ))
                rows += 1
        conn.commit()
        conn.close()
        CSV_PATH.rename(CSV_PATH.with_name("user_behavior_log.migrated.csv"))
        return rows
    except Exception:
        return 0

def get_behavior_trends():
    conn = _connect()
    cur = conn.cursor()
    cur.execute("""
      SELECT substr(timestamp, 1, 10) AS date, event_type, COUNT(*)
      FROM events
      GROUP BY date, event_type
      ORDER BY date DESC, event_type
    """)
    rows = [{"date": r[0], "event_type": r[1], "count": r[2]} for r in cur.fetchall()]
    conn.close()
    return rows
