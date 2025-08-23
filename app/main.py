


# app/main.py
import sys, os, uuid
from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from typing import Optional, Dict, Any, List

# Add parent dir to path for local imports
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import warnings
from sklearn.exceptions import InconsistentVersionWarning

# Suppress the specific warning
warnings.filterwarnings("ignore", category=InconsistentVersionWarning)

from agent.phishing_detector import analyze_input
from agent.nudge_engine import get_personalised_nudge
from utils.logger import (
    init_db, migrate_legacy_csv_if_present,
    log_behavior, log_url_check, log_nudge, log_event, get_behavior_trends,
    log_password_check_row,   # <-- ensure this import exists
)

app = FastAPI(title="Cyber Hygiene API")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --------- Models ----------
class URLPayload(BaseModel):
    url: str
    user_id: str = f"user_{uuid.uuid4()}"

class StrengthPayload(BaseModel):
    score: int
    length: int
    classes: int
    entropy_bits: float
    issues: Optional[List[str]] = []
    suggestions: Optional[List[str]] = []

# Replace your old PasswordPayload with this flexible one:
class PasswordCheckPayload(BaseModel):
    user_id: str = "user_anon"
    password: Optional[str] = None           # legacy/plaintext path
    password_hash: Optional[str] = None      # preferred (from content.js)
    strength: Optional[Dict[str, Any]] = None
    source: Optional[str] = None
    page_url: Optional[str] = None
# --------- Startup ----------
@app.on_event("startup")
def _startup():
    init_db()
    migrated = migrate_legacy_csv_if_present()
    if migrated:
        print(f"[startup] Migrated {migrated} legacy CSV rows into DB")

# --------- Endpoints ----------

# @app.post("/analyze_url") -1 
# def analyze_url(payload: URLPayload):
#     analysis = analyze_input(payload.url)
#     risk = str(analysis.get("risk", "")).lower()
#     message = analysis.get("message") or analysis.get("reason") or "URL scanned."
#     log_url_check(user_id=payload.user_id, url=payload.url, risk=risk, message=message, extra=analysis)
#     log_event("url_check", payload.user_id, {"url": payload.url, "result": analysis})
#     return {**analysis, "risk": risk, "message": message, "user_id": payload.user_id}


# @app.post("/analyze_url") -2 
# def analyze_url(payload: URLPayload):
#     analysis = analyze_input(payload.url)
#     risk = str(analysis.get("risk", "")).lower()
#     message = analysis.get("message") or analysis.get("reason") or "URL scanned."

#     analysis.update({"risk": risk, "message": message, "user_id": payload.user_id})

#     # print("DEBUG /analyze_url returning:", analysis)  # 👈 log full response

#     return analysis

import json

# @app.post("/analyze_url")
# def analyze_url(payload: URLPayload):
#     analysis = analyze_input(payload.url)
#     risk = str(analysis.get("risk", "")).lower()
#     message = analysis.get("message") or analysis.get("reason") or "URL scanned."

#     # enrich analysis dict
#     analysis.update({
#         "risk": risk,
#         "message": message,
#         "user_id": payload.user_id
#     })

#     # --- DB Logging ---
#     try:
#         # make sure extra is JSON-serializable string
#         log_url_check(
#             user_id=payload.user_id,
#             url=payload.url,
#             risk=risk,
#             message=message,
#             extra=json.dumps(analysis)  # ✅ ensures dict is safe for DB
#         )
#     except Exception as e:
#         print("ERROR logging url_check:", e)

#     try:
#         log_event("url_check", payload.user_id, {"url": payload.url, "result": analysis})
#     except Exception as e:
#         print("ERROR logging event:", e)

#     return analysis
@app.post("/analyze_url")
def analyze_url(payload: URLPayload):
    analysis = analyze_input(payload.url)
    risk = str(analysis.get("risk", "")).lower()

    # Use advice if available, else fallback
    advice = analysis.get("advice") or analysis.get("message") or "URL scanned."

    # Update analysis so frontend also gets correct text
    analysis.update({
        "risk": risk,
        "message": advice,
        "user_id": payload.user_id
    })

    #  Log user-facing advice instead of "Phishing analysis complete."
    log_url_check(
        user_id=payload.user_id,
        url=payload.url,
        risk=risk,
        message=advice,      # 👈 storing real feedback
        extra=analysis
    )

    log_event("url_check", payload.user_id, {"url": payload.url, "result": analysis})
    return analysis



@app.get("/phishing_check")
def phishing_check(text: str = "", user_id: str = "user_anon"):
    result = analyze_input(text)
    risk = str(result.get("risk", "")).lower()
    message = result.get("message") or result.get("reason") or "URL scanned."
    log_url_check(user_id=user_id, url=text, risk=risk, message=message, extra=result)
    log_event("phishing_check", user_id, {"url": text, "result": result})
    return {**result, "risk": risk, "message": message, "user_id": user_id}

@app.get("/nudge")
def nudge(user_id: str = "user_001", behavior: str = ""):
    nudge_text = get_personalised_nudge(user_id, behavior)
    log_nudge(user_id, behavior, nudge_text)
    log_behavior(user_id, behavior)  # compat shim, logs to events
    return {"user_id": user_id, "nudge": nudge_text}

# Replace the /check_password endpoint with this:
@app.post("/check_password")
def check_password(payload: PasswordCheckPayload):
    from utils.password_manager import (
        check_password_reuse,
        check_password_reuse_hash,
        evaluate_strength
    )
    from utils.logger import log_event, log_behavior, log_password_check_row

    # decide path
    strength = payload.strength or {}
    if payload.password_hash:
        reused, message = check_password_reuse_hash(payload.user_id, payload.password_hash)
        # strength may be provided by client; if missing, we can’t compute from hash, so leave as {}
    elif payload.password:
        reused, message = check_password_reuse(payload.user_id, payload.password)
        if not strength:
            strength = evaluate_strength(payload.password)
    else:
        return {"error": "Provide either password_hash or password", "user_id": payload.user_id}

    score = int(strength.get("score", 0)) if isinstance(strength, dict) else 0
    length = int(strength.get("length", 0)) if isinstance(strength, dict) else 0
    classes = int(strength.get("classes", 0)) if isinstance(strength, dict) else 0
    entropy = float(strength.get("entropy_bits", 0.0)) if isinstance(strength, dict) else 0.0

    verdict = "high" if reused or score <= 1 else ("medium" if score == 2 else "low")

    # 1) log to events (for backward compatibility and analytics)
    log_event("password_check", payload.user_id, {
        "reused": reused,
        "message": message,
        "strength": strength,
        "verdict": verdict,
        "source": payload.source or "unknown",
        "page_url": payload.page_url or "",
    })
    log_behavior(payload.user_id, "password_check")

    # 2) ALSO log a clean row in password_checks (so Streamlit tab 5 always shows it)
    log_password_check_row(
        user_id=payload.user_id,
        verdict=verdict,
        reused=reused,
        score=score,
        length=length,
        classes=classes,
        entropy=entropy,
        message=message,
        source=payload.source or "unknown",
        page_url=payload.page_url or "",
    )

    return {
        "user_id": payload.user_id,
        "reused": reused,
        "message": message,
        "strength": strength,
        "verdict": verdict,
        "source": payload.source or "unknown",
        "page_url": payload.page_url or "",
    }