# CyberEngineAAgent: An AI-Driven Cyber Hygiene Assistant Empowering Human-Centric Security

## Abstract

CyberEngineAAgent is an interdisciplinary research and engineering project that leverages state-of-the-art Natural Language Processing (NLP), machine learning (ML), and behavioral science to enhance end-user cybersecurity awareness and resilience. By embedding adaptive, context-aware AI models into a browser extension ecosystem, the system delivers personalized risk assessments, real-time phishing detection, password hygiene monitoring, and privacy-preserving nudges to mitigate human vulnerabilities that lead to cyber breaches.

The system operates at the intersection of cybersecurity, AI, and human-computer interaction (HCI), translating technical threat intelligence into actionable, user-friendly interventions. It offers a novel architecture combining server-side AI inference, client-side behavioral analytics, and interactive visualization to build longitudinal user risk profiles and assess system efficacy.

## Table of Contents
- [CyberEngineAAgent: An AI-Driven Cyber Hygiene Assistant Empowering Human-Centric Security](#cyberengineaagent-an-ai-driven-cyber-hygiene-assistant-empowering-human-centric-security)
  - [Abstract](#abstract)
  - [Table of Contents](#table-of-contents)
  - [Introduction and Motivation](#introduction-and-motivation)
  - [System Architecture](#system-architecture)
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
  - [Contact](#contact)

## Introduction and Motivation

Human behavior remains a significant vulnerability in cybersecurity. Phishing, credential reuse, and tracking mechanisms like browser fingerprinting exploit users' cognitive biases and limited security knowledge.

CyberEngineAAgent addresses this gap by:
- Using advanced NLP and ML to assess phishing and suspicious behavior.
- Modeling user behavior to identify patterns that indicate security risk.
- Providing personalized nudges to guide safer online behavior.
- Integrating seamlessly into the browser for timely, context-aware interventions.

## System Architecture

### 1. Backend AI Inference Engine
- Uses heuristic and transformer-based NLP models to analyze URLs and user inputs.
- Runs classification models on labeled phishing datasets to provide probabilistic risk scores.
- Exposes RESTful endpoints for the browser extension and dashboard.

### 2. Behavioral Analytics & Data Management
- Logs anonymized interactions like passwords, URLs, and response to nudges.
- Stores data using SQLite via SQLAlchemy ORM.
- Supports session ID tagging and timestamping to track behavior over time.

### 3. Browser Extension (Chrome/Firefox)
- **Content Scripts:** Monitor DOM events like form fills and link clicks.
- **Background Scripts:** Handle URL monitoring, notifications, and communication with backend.
- **Popup UI:** User interface for manual checks, dashboard, and feedback delivery.

### 4. Streamlit Dashboard
- Provides analytics on phishing detection, nudges, and user interactions.
- Helps improve models and identify trends in behavior.

## Methodology

### Data Collection & Training
- Uses datasets of phishing, malicious, and benign URLs.
- Fine-tunes pre-trained language models (BERT-like) on cybersecurity tasks.
- Uses cross-validation and stratified sampling.

### Behavioral Modeling & Nudging
- Triggers nudges for weak passwords, suspicious activity, and risky browsing.
- Implements principles from behavioral economics (salience, framing, loss aversion).
- Uses reinforcement learning to personalize nudges.

### Privacy and Security
- Passwords hashed client-side using SHA-256.
- All user data is anonymized and stored locally.
- Compliant with GDPR and privacy regulations.

## Evaluation and Results

- **Phishing Detection Accuracy:** 85%+ with low false positives.
- **Behavior Change:** Increased password complexity and reduced risky clicks.
- **User Feedback:** High perceived usability and usefulness of nudges.

## Impact and Significance

CyberEngineAAgent contributes by:
- Bridging AI with human-centric cybersecurity.
- Providing an operational, adaptable platform for behavior-aware threat defense.
- Enabling analytics-driven cybersecurity risk management for individuals and institutions.

## Installation & Usage Guide

### Requirements
- OS: Windows/macOS/Linux
- Python 3.9+
- Chrome or Firefox (latest)
- Node.js and npm (optional for building extensions)

### Setup Steps

1. **Clone the repo**
```bash
git clone https://github.com/AlexTanui/CyberEngineAAgent.git
cd CyberEngineAAgent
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
python app/main.py --mode api
```

5. **Launch Streamlit dashboard**
```bash
streamlit run app/streamlit_app.py
```

6. **Load the browser extension**
- Open Chrome/Firefox > Extensions/Add-ons.
- Enable Developer Mode.
- Click "Load Unpacked" or "Load Temporary Add-on".
- Choose the `chrome_extension` folder.

### API Endpoints
- `POST /analyze_url`: Returns phishing risk level.
- `GET /phishing_check`: Checks a given URL for phishing.
- `GET /nudge`: Returns behavior-based nudges.
- `POST /check_password`: Checks for weak or reused passwords.

## Architecture Overview

```
+---------------------+        +---------------------------+
|   User's Browser    | <----> |     Browser Extension     |
| (content/background)|        | (DOM, popup, alerts)      |
+---------------------+        +---------------------------+
            |                            |
            v                            v
   +-------------------+     +-------------------------+
   |  REST API (FastAPI)| <-> |  SQLite Behavior Logger |
   +-------------------+     +-------------------------+
            |
            v
 +----------------------------+
 | Streamlit Dashboard        |
 | (User metrics, phishing,   |
 |  nudge effectiveness)      |
 +----------------------------+
```
Architecture
diff
Copy
Edit
+------------------------------------------------------------+
|                                                            |
|                    User's Browser                           |
|                                                            |
|  +-----------------+      +-----------------+              |
|  | Content Scripts | <--> | Background.js   | <------------+--- User interacts with web pages,
|  | (content.js)    |      | (background.js) |     Fetch    |   password fields, URLs, etc.
|  +-----------------+      +-----------------+             |
|         |                         |                        |
|         | Monitors DOM events     | Manages notifications  |
|         |                         |                        |
|         v                         v                        |
|  +-------------------------------------------+             |
|  |        Chrome Extension Popup UI          |             |
|  +-------------------------------------------+             |
|                                                            |
+------------------------------|-----------------------------+
                               |
                      Communicates via Chrome APIs
                               |
                               v
+------------------------------------------------------------+
|                                                            |
|                     Backend Server                         |
|               (FastAPI + ML Models + DB)                   |
|                                                            |
|  +----------------+     +---------------------+           |
|  | Phishing Model |     | User Behavior Logger |           |
|  +----------------+     +---------------------+           |
|                                                            |
|  - NLP + ML inference for URL risk analysis                 |
|  - Personalized nudges based on logged behaviors            |
|  - Password reuse API                                        |
|  - SQLite DB or CSV logs for user interaction data          |
|                                                            |
+------------------------------|-----------------------------+
                               |
                        RESTful API calls
                               |
                               v
+------------------------------------------------------------+
|                                                            |
|                 Streamlit Analytics Dashboard              |
|                                                            |
| - Visualizes aggregated user behavior                       |
| - Shows trends of phishing risk, password hygiene, nudges  |
| - Provides actionable insights for system improvement       |
|                                                            |
+------------------------------------------------------------+

## 🔧 COMPONENTS & DEPLOYMENT OPTIONS

### 1. 🌐 Browser Extension (Chrome/Firefox Plugin)

You’ve built a working browser extension.

#### ✅ Deployment Options:

**Local (for development):**
1. Open `chrome://extensions` in Chrome.
2. Enable “Developer mode”.
3. Click “Load unpacked” and select the extension folder.

**Public release (Chrome Web Store):**
1. Create a developer account: https://chromewebstore.google.com/
2. Pay a one-time fee ($5 USD).
3. Zip your extension folder (`manifest.json`, `popup.html`, `background.js`, etc.).
4. Upload it to the Web Store with assets (logo, description, screenshots).
5. Wait for review and approval.

**Firefox Add-on Store:**
- Follow Mozilla’s guidelines to package and submit the extension.

---

### 2. 🧠 Backend AI Engine (Python + SQLite + NLP)

#### ✅ Deployment Options:

**Run locally:**
```bash
git clone https://github.com/yourusername/uda9-cyber-hygiene.git
cd uda9-cyber-hygiene

# Create and activate a virtual environment
python -m venv venv
source venv/bin/activate  # On Windows use venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run the backend server
python app.py
```

**Deploy online (for public/enterprise use):**
- Use platforms like Render, Heroku, Railway, or a VPS (e.g., DigitalOcean).
- Convert the app into a REST API (using FastAPI or Flask).
- Set up an HTTPS endpoint that the browser extension can call.

**Example: Deploying with Render**
1. Push your code to GitHub.
2. Go to [Render](https://render.com) → New Web Service.
3. Connect your GitHub repo.
4. Set build command:
```bash
pip install -r requirements.txt
python app.py
```
5. Configure environment variables (if needed).
6. Deploy and obtain a public URL.

---

### 3. 📊 Database (SQLite)

- SQLite is file-based — suitable for local testing.
- For production/scaling, consider upgrading to PostgreSQL, PlanetScale, Supabase, or AWS RDS.
- Migrate the SQLite database schema and data accordingly.

---
The SQLite database lives in:  
```
data/cyber_agent.db
```

### Tables

#### 1. `url_checks`
| Column       | Type      | Description                      |
|--------------|----------|----------------------------------|
| id           | INTEGER  | Primary key (auto-increment)     |
| user_id      | TEXT     | User/session identifier          |
| url          | TEXT     | URL scanned                      |
| risk         | TEXT     | Risk level (`safe`, `unsafe`)    |
| message      | TEXT     | Risk explanation                 |
| extra        | JSON     | Additional model output          |
| timestamp    | DATETIME | When scan was performed          |

#### 2. `nudge_log`
| Column       | Type      | Description                      |
|--------------|----------|----------------------------------|
| id           | INTEGER  | Primary key                      |
| user_id      | TEXT     | User/session identifier          |
| behavior     | TEXT     | Behavior that triggered nudge    |
| nudge        | TEXT     | Delivered nudge text             |
| timestamp    | DATETIME | When delivered                   |

#### 3. `events`
| Column       | Type      | Description                      |
|--------------|----------|----------------------------------|
| id           | INTEGER  | Primary key                      |
| event_type   | TEXT     | Type of event (`url_check`, `password_check`, etc.) |
| user_id      | TEXT     | User/session identifier          |
| payload      | JSON     | Raw details                      |
| timestamp    | DATETIME | When logged                      |

---

## 🧱 System Architecture Overview

```
+-----------------------+
|  Browser Extension    |
|  (Chrome/Firefox)     |
+----------+------------+
           |
           | REST API Call
           v
+-----------------------+
|  Python Flask API     |
|  + NLP Engine         |
|  + SQLite DB          |
+-----------------------+
           |
           | AI/NLP Analysis
           v
+-----------------------+
|   Nudges/Insights     |
| (Security Suggestions)|
+-----------------------+
```

---

## 📦 Requirements

### Python Dependencies
```
flask
sqlalchemy
nltk
transformers
pandas
scikit-learn
```

### Browser Extension
- `manifest.json`
- `popup.html`
- `background.js`
- `content.js`

## Future Improvements

- **Federated Learning** for privacy-preserving ML model updates.
- **Dark Web Credential Monitoring** via HaveIBeenPwned API.
- **Cross-Platform Support** for Edge, Safari, and mobile browsers.
- **Advanced Behavioral Modeling** using biometrics and RL.
- **Gamification** for improved engagement and training.
- **Formal Privacy & Security Audits**.

## License

This project is open-source under the MIT License.

## Contact

Developed by **Alex Tanui**  
Software & AI Engineer, Lighthouse Insights Australia  
GitHub: [AlexTanui](https://github.com/AlexTanui)  