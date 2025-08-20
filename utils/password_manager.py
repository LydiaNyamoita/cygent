# utils/password_manager.py

import os
import json
import math
import hashlib
import re
import tempfile
from typing import Tuple, Dict, List

# -----------------------------
# Reuse tracking (JSON per-user)
# -----------------------------

HISTORY_MAX = 500  # keep last N password hashes per user to limit file size

def hash_password(password: str) -> str:
    # SHA-256 of UTF-8 bytes
    return hashlib.sha256((password or "").encode("utf-8")).hexdigest()

def get_user_passwords_path(user_id: str) -> str:
    data_dir = "data/user_profiles"
    os.makedirs(data_dir, exist_ok=True)
    # sanitize user_id for filesystem (very basic)
    safe_uid = str(user_id or "user_anon").replace("/", "_")
    return os.path.join(data_dir, f"{safe_uid}_passwords.json")

def _load_history(path: str) -> List[str]:
    if not os.path.exists(path):
        return []
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        # ensure it's a list[str]
        if isinstance(data, list):
            return [str(x) for x in data if isinstance(x, (str, bytes))]
        return []
    except Exception:
        # corrupted file? start fresh
        return []

def _save_history_atomic(path: str, history: List[str]) -> None:
    # write atomically to avoid partial writes on crashes
    directory = os.path.dirname(path) or "."
    fd, tmp = tempfile.mkstemp(prefix=".pw_", dir=directory, text=True)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(history, f, ensure_ascii=False)
        os.replace(tmp, path)
    finally:
        try:
            if os.path.exists(tmp):
                os.remove(tmp)
        except Exception:
            pass

def check_password_reuse(user_id: str, password: str) -> Tuple[bool, str]:
    """
    Returns (reused?, message). Uses local JSON per-user store.
    """
    password_hash = hash_password(password or "")
    path = get_user_passwords_path(user_id)
    history = _load_history(path)

    if password_hash in history:
        return True, "⚠️ Password has been used before. Please choose a unique password."

    # append and bound the history
    history.append(password_hash)
    if len(history) > HISTORY_MAX:
        history = history[-HISTORY_MAX:]
    _save_history_atomic(path, history)

    return False, "✅ Password is unique."

# -----------------------------
# Strength analysis
# -----------------------------

# A tiny common-passwords list (expand for stricter checks)
COMMON_PASSWORDS = {
    "password", "123456", "123456789", "qwerty", "abc123", "111111", "12345678",
    "iloveyou", "admin", "welcome", "monkey", "dragon", "football", "letmein",
    "login", "princess", "qwerty123", "1234567", "sunshine", "1q2w3e4r", "000000"
}

_KEYBOARD_ROWS = [
    "1234567890",
    "qwertyuiop",
    "asdfghjkl",
    "zxcvbnm",
]

def _has_keyboard_run(s: str, length: int = 4) -> bool:
    s_low = (s or "").lower()
    for row in _KEYBOARD_ROWS:
        # forward
        for i in range(len(row) - length + 1):
            if row[i:i+length] in s_low:
                return True
        # reverse
        row_rev = row[::-1]
        for i in range(len(row_rev) - length + 1):
            if row_rev[i:i+length] in s_low:
                return True
    return False

def _has_seq(s: str, length: int = 4) -> bool:
    s = s or ""
    if len(s) < length:
        return False
    # numeric ascending/descending sequences inside the digits of the string
    digits = "".join(ch for ch in s if ch.isdigit())
    if len(digits) >= length:
        asc = "0123456789"
        desc = asc[::-1]
        for i in range(len(digits) - length + 1):
            chunk = digits[i:i+length]
            if chunk in asc or chunk in desc:
                return True
    return False

def _entropy_bits(s: str) -> float:
    """
    Very rough entropy estimate: length * log2(charset_size).
    Not a cryptographic metric—just an educational indicator.
    """
    s = s or ""
    classes = 0
    classes += bool(re.search(r"[a-z]", s))
    classes += bool(re.search(r"[A-Z]", s))
    classes += bool(re.search(r"\d", s))
    classes += bool(re.search(r"[^\w]", s))
    charset = 0
    if re.search(r"[a-z]", s): charset += 26
    if re.search(r"[A-Z]", s): charset += 26
    if re.search(r"\d", s): charset += 10
    if re.search(r"[^\w]", s): charset += 33  # rough printable symbols
    charset = max(charset, 1)
    return len(s) * math.log2(charset)

def evaluate_strength(password: str) -> Dict:
    """
    Returns a dict compatible with the dashboard & logger:

      {
        "score": 0..4,
        "issues": [str],
        "suggestions": [str],
        "length": int,
        "classes": 0..4,
        "entropy_bits": float
      }
    """
    password = password or ""
    issues: List[str] = []
    suggestions: List[str] = []

    length = len(password)
    has_lower = bool(re.search(r"[a-z]", password))
    has_upper = bool(re.search(r"[A-Z]", password))
    has_digit = bool(re.search(r"\d", password))
    has_symbol = bool(re.search(r"[^\w]", password))
    classes = int(has_lower + has_upper + has_digit + has_symbol)

    # Basic checks
    if length < 8:
        issues.append("Too short (< 8).")
        suggestions.append("Use at least 12+ characters (minimum 8).")
    if classes < 3:
        issues.append("Missing character variety.")
        suggestions.append("Include upper, lower, digits, and a symbol.")
    if password.lower() in COMMON_PASSWORDS:
        issues.append("Common password.")
        suggestions.append("Avoid common passwords; prefer passphrases.")
    if password.isalpha():
        issues.append("Only letters.")
        suggestions.append("Add digits and symbols.")
    if password.isdigit():
        issues.append("Only digits.")
        suggestions.append("Add letters and symbols.")
    if _has_seq(password, 4):
        issues.append("Sequential numbers detected.")
        suggestions.append("Avoid sequences like 1234 or 4321.")
    if _has_keyboard_run(password, 4):
        issues.append("Keyboard pattern detected.")
        suggestions.append("Avoid patterns like qwerty/asdf.")

    ent = _entropy_bits(password)

    # Scoring (simple, explainable rubric)
    score = 0
    if length >= 8 and classes >= 2:
        score = 1
    if length >= 10 and classes >= 3 and ent >= 40:
        score = 2
    if length >= 12 and classes >= 3 and ent >= 55 and not issues:
        score = 3
    if length >= 14 and classes == 4 and ent >= 65 and not issues:
        score = 4

    # Hard cap if it's on the common list
    if "Common password." in issues:
        score = min(score, 1)

    # unique suggestions
    suggestions = list(dict.fromkeys(suggestions))

    return {
        "score": int(score),
        "issues": issues,
        "suggestions": suggestions,
        "length": int(length),
        "classes": int(classes),
        "entropy_bits": float(round(ent, 1)),
    }
# utils/password_manager.py (add this)

def check_password_reuse_hash(user_id: str, password_hash: str) -> tuple[bool, str]:
    """
    Accepts a pre-hashed password (scoped by the client).
    Returns (reused?, message).
    """
    path = get_user_passwords_path(user_id)
    history = _load_history(path)
    if password_hash in history:
        return True, "⚠️ Password has been used before. Please choose a unique password."
    history.append(password_hash)
    if len(history) > 500:
        history = history[-500:]
    _save_history_atomic(path, history)
    return False, "✅ Password is unique."
