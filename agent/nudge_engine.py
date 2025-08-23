


# agent/nudge_engine.py
import random

# --- Optional legacy JSON profile (safe to remove later) ---
try:
    from agent.user_model import update_behavior as _legacy_update_behavior
    from agent.user_model import log_nudge as _legacy_profile_log_nudge
except Exception:
    def _legacy_update_behavior(*args, **kwargs):  # no-op
        return None
    def _legacy_profile_log_nudge(*args, **kwargs):  # no-op
        return None

# --- Primary analytics logger (SQLite) ---
from utils.logger import log_nudge as db_log_nudge

NUDGES = {
    "weak_password": [
        "Consider using a stronger password with symbols and numbers.",
        "Enable 2FA to improve your account security.",
        "It's time to upgrade your password habits!",
    ],
    "outdated_software": [
        "Update your software to patch known vulnerabilities.",
        "Outdated apps can expose you to threats—update now!",
        "Regular updates = stronger protection.",
    ],
    "suspicious_clicks": [
        "Be cautious—this link could be a phishing attempt.",
        "Avoid clicking unknown links. Hover to preview first.",
        "Think twice before clicking unusual links.",
    ],
}

def get_personalised_nudge(user_id: str, behavior: str) -> str:
    """
    Pick a nudge for the given behavior and log it to the SQLite DB.
    Legacy JSON profile updates are best-effort (no-ops if removed).
    """
    # Best-effort legacy counters (safe if removed)
    try:
        _legacy_update_behavior(user_id, behavior)
    except Exception:
        pass

    # Pick the nudge text
    nudge = random.choice(NUDGES.get(behavior, ["Stay secure. Think before you click!"]))

    # Best-effort legacy JSON logging (safe if removed)
    try:
        _legacy_profile_log_nudge(user_id, nudge)
    except Exception:
        pass

    # Primary: log to SQLite
    try:
        db_log_nudge(user_id, behavior, nudge)
    except Exception:
        # keep the nudge flowing even if logging fails
        pass

    return nudge
