# Cygent: An AI-Driven Cyber Hygiene Assistant Empowering Human-Centric Security

## Abstract

Cygent is an intelligent agent designed to improve end-user cyber hygiene by combining machine learning phishing detection, heuristic analysis, Google Safe Browsing integration, and password hygiene monitoring with real-time behavioural nudges.

Delivered as a Chrome browser extension connected to a FastAPI backend, the system analyzes URLs, monitors password strength and reuse, and issues timely, privacy-preserving feedback to guide safer online behaviour.

A Streamlit analytics dashboard provides real-time visualisation of user interactions, phishing detection outcomes, and nudge effectiveness — enabling longitudinal analysis and evaluation of behaviour change.

<!-- ## Table of Contents
- [CyberEngineAAgent: An AI-Driven Cyber Hygiene Assistant Empowering Human-Centric Security](#cyberengineaagent-an-ai-driven-cyber-hygiene-assistant-empowering-human-centric-security)
  - [Abstract](#abstract)
  - [Table of Contents](#table-of-contents)
  - [Introduction and Motivation](#introduction-and-motivation)
  - [System Architecture](#system-architecture)
    - [Architecture Overview](#architecture-overview)
    - [1. Backend AI Inference Engine](#1-backend-ai-inference-engine)
    - [2. Behavioral Analytics \& Data Management](#2-behavioral-analytics--data-management)
    - [3. Browser Extension (Chrome/Firefox)](#3-browser-extension-chromefirefox)
    - [4. Streamlit Dashboard](#4-streamlit-dashboard)
  - [Methodology](#methodology)
    - [Data Collection \& Training](#data-collection--training)
    - [Behavioral Modeling \& Nudging](#behavioral-modeling--nudging)
    - [Privacy and Security](#privacy-and-security)
  - [Evaluation and Results](#evaluation-and-results)
  - [Impact and Significance](#impact-and-significance)
  - [Installation \& Usage Guide](#installation--usage-guide)
    - [Requirements](#requirements)
    - [Setup Steps](#setup-steps)
    - [API Endpoints](#api-endpoints)
  - [Architecture Overview](#architecture-overview)
  - [🔧 COMPONENTS \& DEPLOYMENT OPTIONS](#-components--deployment-options)
    - [1. 🌐 Browser Extension (Chrome/Firefox Plugin)](#1--browser-extension-chromefirefox-plugin)
      - [✅ Deployment Options:](#-deployment-options)
    - [2. 🧠 Backend AI Engine (Python + SQLite + NLP)](#2--backend-ai-engine-python--sqlite--nlp)
      - [✅ Deployment Options:](#-deployment-options-1)
    - [3. 📊 Database (SQLite)](#3--database-sqlite)
    - [Tables](#tables)
      - [1. `url_checks`](#1-url_checks)
      - [2. `nudge_log`](#2-nudge_log)
      - [3. `events`](#3-events)
  - [🧱 System Architecture Overview](#-system-architecture-overview)
  - [📦 Requirements](#-requirements)
    - [Python Dependencies](#python-dependencies)
    - [Browser Extension](#browser-extension)
  - [Future Improvements](#future-improvements)
  - [License](#license)
  - [Contact](#contact) -->

## Introduction and Motivation

Human behaviour remains a persistent vulnerability in cybersecurity; phishing attacks, password reuse, and unsafe browsing habits are among the leading causes of breaches.

- Cygent addresses this challenge by:
- Detecting phishing URLs using a hybrid approach (ML + heuristics + Google Safe Browsing API).
- Monitoring password strength, entropy, and reuse during signups and logins.
- Delivering nudges and adaptive feedback directly in the browser.
- Logging anonymized behavioural data to enable evaluation of effectiveness.
- Providing a dashboard to visualise usage trends, risk profiles, and nudge performance.

## System Architecture
### 1. Architecture overview


+---------------------+        +----------------------------+
|   User's Browser    | <----> |     Browser Extension      |
| (content/background)|        | (DOM, popup, notifications)|
+---------------------+        +----------------------------+
            |                              |
            v                              v
   +-------------------+        +--------------------------+
   |  REST API (FastAPI)| <----> |  SQLite Behavior Logger  |
   +-------------------+        +--------------------------+
            |
            v
 +----------------------------+
 |   Streamlit Dashboard      |
 | (User metrics, phishing,   |
 |  password hygiene, nudges) |
 +----------------------------+


     +-------------------------------------------------------------+
|                                                             |
|                    User's Browser                           |
|                                                             |
|  +------------------+      +-------------------+            |
|  |  Content Script  | <--> |   Background.js   | <----------+--- User interacts with web pages, 
|  |  (content.js)    |      |  (tab monitor &   |    Fetch   |   password fields, URLs, etc.
|  |  password checks)|      |  notifications)  |            |
|  +------------------+      +-------------------+            |
|          |                         |                        |
|          | Monitors DOM events     | Manages notifications  |
|          | (passwords, URLs)       | & API communication    |
|          v                         v                        |
|  +---------------------------------------------------+      |
|  |           Chrome Extension Popup UI               |      |
|  |  (manual URL/password checks, user feedback)      |      |
|  +---------------------------------------------------+      |
|                                                             |
+-------------------------------|-----------------------------+
                                |
                       Communicates via Chrome APIs
                                |
                                v
+-------------------------------------------------------------+
|                                                             |
|                     Backend Server                          |
|               (FastAPI + ML Models + DB)                    |
|                                                             |
|  +-----------------+      +----------------------+          |
|  | Phishing Model  |      | User Behavior Logger |          |
|  +-----------------+      +----------------------+          |
|                                                             |
|  • NLP + ML inference for phishing risk analysis            |
|  • Heuristic checks (TLDs, subdomains, keywords, etc.)      |
|  • Password hygiene API (entropy, reuse, strength)          |
|  • Personalized nudges (behaviour-based advice)             |
|  • SQLite DB for user interaction logs                      |
|                                                             |
+-------------------------------|-----------------------------+
                                |
                         RESTful API calls
                                |
                                v
+-------------------------------------------------------------+
|                                                             |
|             Streamlit Analytics Dashboard                   |
|                                                             |
|  • Visualizes aggregated user behaviour                     |
|  • Shows phishing risk trends, password hygiene stats        |
|  • Tracks effectiveness of nudges over time                 |
|  • Provides actionable insights for improvement             |
|                                                             |
+-------------------------------------------------------------+

### 2. Backend (Fast API)
- POST /analyze_url → Hybrid phishing analysis (ML + heuristics + Safe Browsing).
- POST /check_password → Password strength, entropy, and reuse analysis.
- GET /nudge → Behaviour-based advice.
- Logs results into SQLite for later evaluation.

### 2. Browser extension
- Content Script (content.js) → Monitors password fields, evaluates hygiene, triggers nudges.
- Background Script (background.js) → Monitors tab navigation, checks URLs, shows phishing/safe browsing notifications.
- Popup UI (popup.js) → Manual interface for URL/password checks and feedback.

### 3. Database/ Tables
- url_checks → Logs URL risk results, ML prediction, heuristics, advice.
- password_checks → Logs password strength, entropy, reuse flags.
- nudge_log → Records behaviour → nudge mappings.
- events → General event logging for evaluation.

### 4. Streamlit Dashboard
- Visualises phishing detection accuracy, URL risk distribution, password reuse trends, and nudge effectiveness.
- Provides per-user security summaries and exportable reports.
- Useful for both research evaluation and user feedback.

## Methodology

### Phishing detection
- ML model training:
    - Collected labelled phishing and benign URLs from PhishTank, OpenPhish, and Alexa Top Sites.
    - Cleaned and preprocessed data (e.g., normalising domains, removing duplicates).
    - Trained a lightweight classifier (scikit-learn) to distinguish phishing vs safe URLs.
- Heuristics (rule-based checks): suspicious TLDs, excessive subdomains, IP-based URLs, lookalike domains (paypa1.com), and phishing keywords (“verify your account”, “urgent”, etc.).
- Google Safe Browsing API: cross-checks URLs against Google’s real-time list of unsafe sites.
- Risk levels returned: none, low, medium, high.

### Password Hygiene
- Entropy calculation:

        ![alt text](image-1.png)

  where L = password length and C = size of the character set used.

- Heuristics: flags common passwords, sequential digits (1234), keyboard runs (qwerty), and only letters/digits.
- Scoring (0–4): Very Weak → Very Strong.
- Reuse detection: locally stores password fingerprints as:
  ``` scss
      SHA-256(password + pepper + user_id)
  ```
ensuring privacy while detecting reused credentials.

### Behavioural Nudging
- Prompts at decision points (typing a password, opening a risky site).
- Reminders via lightweight notifications (⚠️ Weak password / ⚠️ Suspicious site).
- Positive reinforcement for good behaviour (✅ Strong password / ✅ Safe site).
- Grounded in Nudge Theory, Fogg’s Behaviour Model, and COM-B framework to ensure feedback is motivating but not intrusive.

### Privacy & Security

- No raw passwords are stored.
- Only hashed identifiers are transmitted to backend.
- Minimal, anonymised logging → ensures GDPR-conscious evaluation without exposing user data.

## Impact and Significance !!!!!!!!!!!!!!!!!!!!!!!!!!!

CyberEngineAAgent contributes by:
- Bridging AI with human-centric cybersecurity.
- Providing an operational, adaptable platform for behavior-aware threat defense.
- Enabling analytics-driven cybersecurity risk management for individuals and institutions.

## Evaluation 

- Phishing Detection: Precision, recall, F1, latency.
- Passwords: Weak/reuse rate, entropy distribution, conversion to strong after nudge.
- Nudges: Frequency, actionability, notification fatigue.
- Dashboard: Tracks per-user risk trends, nudge counts, and password hygiene improvements.
- System Performance: API uptime, notification delivery success.

## Installation & Usage Guide

### Requirements
- Python 3.11+
- Chrome (latest, Developer Mode enabled under manage extensions)

### Setup Steps

1. **Clone the repo**
```bash
git git clone https://github.com/yourusername/cygent.git
cd cygent
```

2. **Create and activate virtual environment**
```bash
python3 -m venv venv
source venv/bin/activate  # macOS/Linux
venv\Scripts\activate.bat  # Windows
```

3. **Install dependencies**
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

4. **Run the backend API**
```bash
uvicorn app.main:app --reload

```

5. **Launch Streamlit dashboard**
```bash
streamlit run app/streamlit_app.py
```

6. **Load the browser extension**
- Open Chrome > Extensions/Add-ons.
- Enable Developer Mode.
- Click "Load Unpacked" or "Load Temporary Add-on".
- Choose the `chrome_extension` folder.

### API Endpoints
- `POST /analyze_url`: Checks URLs for pishing.
- `GET /nudge`: Returns behavior-based nudges/advice.
- `POST /check_password`: Checks for weak or reused passwords.


---


### 3. 📊 Database (SQLite)

- SQLite is file-based — suitable for local testing.
- For production/scaling, consider upgrading to PostgreSQL, PlanetScale, Supabase, or AWS RDS.


---
The SQLite database lives in:  
```
data/cyber_agent.db
```

### Tables

#### 1. `url_checks`
| Column    | Type     | Description                                   |
| --------- | -------- | --------------------------------------------- |
| id        | INTEGER  | Primary key (auto-increment)                  |
| user_id  | TEXT      |  User/session identifier                       |
| url       | TEXT     | URL scanned                                   |
| risk      | TEXT     | Risk level (`none`, `low`, `medium`, `high`)  |
| message   | TEXT     | Human-readable risk explanation/advice        |
| extra     | JSON     | Additional model output (heuristics, ML, GSB) |
| timestamp | DATETIME | When scan was performed                       |


#### 2. `nudge_log`
| Column    | Type     | Description                        |
| --------- | -------- | ---------------------------------- |
| id        | INTEGER  | Primary key                        |
| user_id  | TEXT      | User/session identifier            |
| behavior  | TEXT     | Behaviour that triggered the nudge |
| nudge     | TEXT     | Delivered nudge/advice text        |
| timestamp | DATETIME | When delivered                     |


#### 3. `events`
| Column      | Type     | Description                                             |
| ----------- | -------- | ------------------------------------------------------- |
| id          | INTEGER  | Primary key                                             |
| event_type | TEXT      | Type of event (`url_check`, `password_check`, etc.)     |
| user_id    | TEXT      | User/session identifier                                 |
| payload     | JSON     | Raw event details (ML confidence, strength score, etc.) |
| timestamp   | DATETIME | When logged                                             |


#### 4. `password_checkss`
| Column    | Type     | Description                                     |
| --------- | -------- | ----------------------------------------------- |
| id        | INTEGER  | Primary key                                     |
| user_id  | TEXT     | User/session identifier                         |
| verdict   | TEXT     | Final verdict (`weak`, `reused`, `strong`)      |
| reused    | BOOLEAN  | True if password was reused (scoped hash match) |
| score     | INTEGER  | Strength score (0–4)                            |
| length    | INTEGER  | Password length                                 |
| classes   | INTEGER  | Number of character classes used                |
| entropy   | FLOAT    | Shannon entropy (bits)                          |
| timestamp | DATETIME | When check was performed                        |



## Future Improvements

- Adaptive nudging (history-aware, personalised).
- User settings for notification preferences.
- Integration with HaveIBeenPwned for credential breach alerts.
- Cloud deployment of backend (AWS, Render, Railway).
- Enhanced dashboard analytics (user cohorts, longitudinal studies).

## License

This project is open-source under the MIT License.

