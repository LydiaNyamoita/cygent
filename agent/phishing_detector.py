# # agent/phishing_detector.py
# import pickle, re, urllib.parse

# # --- Optional spaCy (won't crash if missing) ---
# try:
#     import spacy
#     NLP = spacy.load("en_core_web_sm")
# except Exception:
#     NLP = None

# MODEL_PATH = "agent/model/phishing_model.pkl"
# VECTORIZER_PATH = "agent/model/vectorizer.pkl"
# with open(MODEL_PATH, "rb") as f:
#     model = pickle.load(f)
# with open(VECTORIZER_PATH, "rb") as f:
#     vectorizer = pickle.load(f)

# SUSPICIOUS_TLDS = {"zip","mov","xyz","top","gq","tk"}
# PHISH_KEYWORDS = [
#     "urgent","click here","verify your account","password expired",
#     "suspended","confirm your identity","update payment info",
#     "you have won","security alert","login attempt","act now"
# ]
# SAFE_BASE_DOMAINS = {
#     "google.com","github.com","instagram.com","chatgpt.com",
#     "paypal.com","barclays.co.uk","hsbc.co.uk","microsoft.com",
#     "login.microsoftonline.com","amazon.co.uk","docs.google.com",
#     "manutd.com","mufoundation.org","login.manutd.com"
# }

# def _base_domain(s: str) -> str | None:
#     try:
#         u = urllib.parse.urlparse(s)
#         host = u.netloc.split("@")[-1]
#         parts = host.split(".")
#         if len(parts) >= 2:
#             return ".".join(parts[-2:])
#     except Exception:
#         pass
#     return None

# def _url_heuristics(s: str):
#     s = (s or "").lower()
#     reasons = []
#     if re.search(r"https?://\d{1,3}(\.\d{1,3}){3}", s): reasons.append("ip_in_url")
#     if "@" in s.split("/")[2:] if "://" in s else False: reasons.append("at_symbol_in_host")
#     if s.count(".") >= 4: reasons.append("many_subdomains")
#     tld = s.rsplit(".", 1)[-1] if "." in s else ""
#     if tld in SUSPICIOUS_TLDS: reasons.append(f"suspicious_tld:{tld}")
#     if re.search(r"paypa1|app1e|faceb00k|rriicrosoft|rnet[a0]?", s): reasons.append("lookalike_domain")
#     return reasons

# def analyze_input(text_or_url: str):
#     txt = text_or_url or ""
#     low = txt.lower()

#     # 1) Keyword heuristics
#     detected_keywords = [k for k in PHISH_KEYWORDS if k in low]

#     # 2) URL heuristics
#     url_reasons = _url_heuristics(low)
#     base = _base_domain(txt)
#     is_safe_base = base in SAFE_BASE_DOMAINS if base else False

#     # 3) Optional spaCy entities
#     risky_ents = []
#     if NLP is not None:
#         doc = NLP(txt)
#         ents = [(ent.text, ent.label_) for ent in doc.ents]
#         risky_ents = [e for e in ents if e[1] in ("EMAIL","URL","ORG","MONEY","PERSON")]

#     # 4) ML model
#     X = vectorizer.transform([txt])
#     pred = int(model.predict(X)[0])
#     proba = float(model.predict_proba(X)[0].max()) if hasattr(model, "predict_proba") else 0.5
#     ml_label = "phishing" if pred == 1 else "safe"

#     # 5) Combine (conservative but whitelist-aware)
#     risk_score = len(detected_keywords) + len(url_reasons) + (1 if risky_ents else 0)
#     strong = any(r in ("ip_in_url","lookalike_domain") for r in url_reasons) or any(r.startswith("suspicious_tld") for r in url_reasons)

#     if strong:
#         risk = "high"
#     elif ml_label == "phishing" and proba >= 0.85:
#         risk = "high"
#     elif (ml_label == "phishing" and proba >= 0.65) or risk_score >= 3:
#         risk = "low" if is_safe_base else "medium"
#     elif risk_score == 2:
#         risk = "low" if is_safe_base else "medium"
#     elif risk_score == 1:
#         risk = "low"
#     else:
#         risk = "none"

#     return {
#         "risk": risk,
#         "heuristic_score": risk_score,
#         "ml_prediction": ml_label,
#         "ml_confidence": round(proba, 3),
#         "detected_keywords": detected_keywords,
#         "detected_entities": risky_ents,
#         "url_reasons": url_reasons,
#         "base_domain": base,
#         "message": "Phishing analysis complete."
#     }


# agent/phishing_detector.py
import pickle, re, urllib.parse

# --- Optional spaCy (won't crash if missing) ---
try:
    import spacy
    NLP = spacy.load("en_core_web_sm")
except Exception:
    NLP = None

MODEL_PATH = "agent/model/phishing_model.pkl"
VECTORIZER_PATH = "agent/model/vectorizer.pkl"
with open(MODEL_PATH, "rb") as f:
    model = pickle.load(f)
with open(VECTORIZER_PATH, "rb") as f:
    vectorizer = pickle.load(f)

SUSPICIOUS_TLDS = {"zip","mov","xyz","top","gq","tk"}
PHISH_KEYWORDS = [
    "urgent","click here","verify your account","password expired",
    "suspended","confirm your identity","update payment info",
    "you have won","security alert","login attempt","act now"
]
SAFE_BASE_DOMAINS = {
    "google.com","github.com","instagram.com","chatgpt.com",
    "paypal.com","barclays.co.uk","hsbc.co.uk","microsoft.com",
    "login.microsoftonline.com","amazon.co.uk","docs.google.com",
    "manutd.com","mufoundation.org","login.manutd.com"
}

def _base_domain(s: str) -> str | None:
    try:
        u = urllib.parse.urlparse(s)
        host = u.netloc.split("@")[-1]
        parts = host.split(".")
        if len(parts) >= 2:
            return ".".join(parts[-2:])
    except Exception:
        pass
    return None

def _url_heuristics(s: str):
    s = (s or "").lower()
    reasons = []
    if re.search(r"https?://\d{1,3}(\.\d{1,3}){3}", s): reasons.append("ip_in_url")
    if "@" in s.split("/")[2:] if "://" in s else False: reasons.append("at_symbol_in_host")
    if s.count(".") >= 4: reasons.append("many_subdomains")
    tld = s.rsplit(".", 1)[-1] if "." in s else ""
    if tld in SUSPICIOUS_TLDS: reasons.append(f"suspicious_tld:{tld}")
    if re.search(r"paypa1|app1e|faceb00k|rriicrosoft|rnet[a0]?", s): reasons.append("lookalike_domain")
    return reasons

def _generate_advice(analysis_result: dict) -> str:
    risk = analysis_result.get("risk", "none")
    reasons = analysis_result.get("url_reasons", [])
    keywords = analysis_result.get("detected_keywords", [])
    base_domain = analysis_result.get("base_domain", None)
    
    # Base advice per tier
    advice_map = {
        "high": "⚠️ Warning: This message or link looks highly suspicious.",
        "medium": "⚠️ Caution: This shows several suspicious signs.",
        "low": "ℹ️ This seems relatively safe, but stay alert.",
        "none": "✅ This site appears safe.",
    }
    advice = advice_map.get(risk, "Analysis incomplete.")

    # Add reasoning if available
    details = []
    if reasons:
        details.append("Suspicious indicators: " + ", ".join(reasons))
    if keywords:
        details.append("Phishing phrases detected: " + ", ".join(keywords))
    if base_domain and risk != "none":
        details.append(f"Domain analyzed: {base_domain}")

    # Extra action-oriented tips
    if risk == "high":
        tips = "Do NOT click the link, enter credentials, or download attachments. Report it if possible."
    elif risk == "medium":
        tips = "Avoid entering sensitive info. Verify sender identity before taking action."
    elif risk == "low":
        tips = "Looks okay, but double-check the sender and domain just in case."
    else:
        tips = "No immediate action needed."

    return "\n".join([advice] + details + [tips])

def analyze_input(text_or_url: str):
    txt = text_or_url or ""
    low = txt.lower()

    # 1) Keyword heuristics
    detected_keywords = [k for k in PHISH_KEYWORDS if k in low]

    # 2) URL heuristics
    url_reasons = _url_heuristics(low)
    base = _base_domain(txt)
    is_safe_base = base in SAFE_BASE_DOMAINS if base else False

    # 3) Optional spaCy entities
    risky_ents = []
    if NLP is not None:
        doc = NLP(txt)
        ents = [(ent.text, ent.label_) for ent in doc.ents]
        risky_ents = [e for e in ents if e[1] in ("EMAIL","URL","ORG","MONEY","PERSON")]

    # 4) ML model
    X = vectorizer.transform([txt])
    pred = int(model.predict(X)[0])
    proba = float(model.predict_proba(X)[0].max()) if hasattr(model, "predict_proba") else 0.5
    ml_label = "phishing" if pred == 1 else "safe"

    # 5) Combine (conservative but whitelist-aware)
    risk_score = len(detected_keywords) + len(url_reasons) + (1 if risky_ents else 0)
    strong = any(r in ("ip_in_url","lookalike_domain") for r in url_reasons) or any(r.startswith("suspicious_tld") for r in url_reasons)

    if strong:
        risk = "high"
    elif ml_label == "phishing" and proba >= 0.85:
        risk = "high"
    elif (ml_label == "phishing" and proba >= 0.65) or risk_score >= 3:
        risk = "low" if is_safe_base else "medium"
    elif risk_score == 2:
        risk = "low" if is_safe_base else "medium"
    elif risk_score == 1:
        risk = "low"
    else:
        risk = "none"

    result = {
        "risk": risk,
        "heuristic_score": risk_score,
        "ml_prediction": ml_label,
        "ml_confidence": round(proba, 3),
        "detected_keywords": detected_keywords,
        "detected_entities": risky_ents,
        "url_reasons": url_reasons,
        "base_domain": base,
        "message": "Phishing analysis complete."
    }

    # Attach advice
    result["advice"] = _generate_advice(result)
    return result
