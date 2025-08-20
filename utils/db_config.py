from pathlib import Path

# Always keep DB in data/
PROJECT_ROOT = Path(__file__).resolve().parents[1]
DB_PATH = PROJECT_ROOT / "data" / "cyber_agent.db"
