# utils/safebrowsing.py
import os
import time
import json
from typing import Dict, Any
import requests

GSB_API_KEY = os.environ.get("GSB_API_KEY")  # <-- set this in your env
GSB_ENDPOINT = f"https://safebrowsing.googleapis.com/v4/threatMatches:find?key={GSB_API_KEY}" if GSB_API_KEY else None

# Tiny in-memory cache to avoid hammering the API while testing
_cache: Dict[str, Any] = {}
_TTL = 60  # seconds

def _cache_get(url: str):
    rec = _cache.get(url)
    if not rec:
        return None
    ts, data = rec
    if time.time() - ts > _TTL:
        _cache.pop(url, None)
        return None
    return data

def _cache_set(url: str, data: Any):
    _cache[url] = (time.time(), data)

def check_url_gsb(url: str) -> Dict[str, Any]:
    """
    Returns:
      {
        "enabled": bool,           # False if no API key set
        "error": Optional[str],
        "matched": bool,           # True if GSB found a threat
        "matches": list[dict],     # raw matches from GSB
      }
    """
    if not GSB_ENDPOINT:
        return {"enabled": False, "matched": False, "matches": []}

    cached = _cache_get(url)
    if cached is not None:
        return cached

    body = {
        "client": {"clientId": "cyberengineaagent", "clientVersion": "1.0"},
        "threatInfo": {
            "threatTypes": [
                "MALWARE",
                "SOCIAL_ENGINEERING",
                "UNWANTED_SOFTWARE",
                "POTENTIALLY_HARMFUL_APPLICATION",
            ],
            "platformTypes": ["ANY_PLATFORM"],
            "threatEntryTypes": ["URL"],
            "threatEntries": [{"url": url}],
        },
    }

    try:
        resp = requests.post(GSB_ENDPOINT, json=body, timeout=5)
        resp.raise_for_status()
        data = resp.json()
        matched = bool(data.get("matches"))
        result = {
            "enabled": True,
            "matched": matched,
            "matches": data.get("matches", []),
        }
        _cache_set(url, result)
        return result
    except requests.RequestException as e:
        result = {"enabled": True, "error": str(e), "matched": False, "matches": []}
        _cache_set(url, result)
        return result
