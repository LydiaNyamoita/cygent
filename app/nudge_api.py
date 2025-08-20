import sys
import os

# Ensure project root is in sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from flask import Flask, request, jsonify
from flask_cors import CORS

from agent.nudge_engine import get_personalised_nudge
from agent.phishing_detector import analyze_input

# Initialize Flask app
app = Flask(__name__)
CORS(app)  # Allow Chrome extension fetch requests


# --- Root nudge endpoint ---
@app.route('/nudge', methods=["GET"])
def nudge():
    user_id = request.args.get("user_id", "user_001")
    behavior = request.args.get("behavior", "")
    nudge = get_personalised_nudge(user_id, behavior)
    return jsonify({"user_id": user_id, "nudge": nudge})


# --- Legacy phishing check endpoint (GET) ---
@app.route('/phishing_check', methods=["GET"])
def phishing_check():
    text = request.args.get("text", "")
    if not text:
        return jsonify({"error": "Missing text parameter"}), 400
    result = analyze_input(text)
    return jsonify(result)


# --- New phishing analysis endpoint (POST JSON) ---
@app.route('/analyze_url', methods=["POST"])
def analyze_url():
    data = request.get_json(silent=True) or {}
    url = data.get("url")
    if not url:
        return jsonify({"error": "Missing 'url' in body"}), 400

    result = analyze_input(url)  # your ML/heuristics
    return jsonify(result)


if __name__ == "__main__":
    # debug=True = auto-reload; host=0.0.0.0 for extension access
    app.run(host="0.0.0.0", port=8000, debug=True)
