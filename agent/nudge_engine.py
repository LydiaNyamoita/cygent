# agent/nudge_engine.py
import random

# JSON profile (legacy store)
from agent.user_model import update_behavior, log_nudge as profile_log_nudge
# SQLite DB logger (analytics)
from utils.logger import log_nudge as db_log_nudge

NUDGES = {
    "weak_password": [
        "Consider using a stronger password with symbols and numbers.",
        "Enable 2FA to improve your account security.",
        "It's time to upgrade your password habits!"
    ],
    "outdated_software": [
        "Update your software to patch known vulnerabilities.",
        "Outdated apps can expose you to threats—update now!",
        "Regular updates = stronger protection."
    ],
    "suspicious_clicks": [
        "Be cautious—this link could be a phishing attempt.",
        "Avoid clicking unknown links. Hover to preview first.",
        "Think twice before clicking unusual links."
    ]
}

def get_personalised_nudge(user_id: str, behavior: str) -> str:
    # increment per-user counters in JSON profile
    try:
        update_behavior(user_id, behavior)
    except Exception:
        pass

    # choose the nudge text
    nudge = random.choice(NUDGES.get(behavior, ["Stay secure. Think before you click!"]))

    # write to JSON profile (2-arg function)
    try:
        profile_log_nudge(user_id, nudge)
    except Exception:
        pass

    # write to SQLite DB (3-arg function)
    try:
        db_log_nudge(user_id, behavior, nudge)
    except Exception:
        pass

    return nudge
