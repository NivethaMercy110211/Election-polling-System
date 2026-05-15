"""Application configuration from environment variables."""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

SQLITE_PATH = os.getenv("SQLITE_PATH", str(DATA_DIR / "poll.db"))
SECRET_KEY = os.getenv("SESSION_SECRET", "dev-session-secret-change-me")
JWT_SECRET = os.getenv("JWT_SECRET", "dev-jwt-secret-change-me-in-production-32b")
JWT_EXPIRES_HOURS = int(os.getenv("JWT_EXPIRES_HOURS", "8"))
ADMIN_USERNAME = os.getenv("ADMIN_USERNAME", "admin")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "admin123")
PORT = int(os.getenv("PORT", "3001"))
