import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent


class Config:
    PORT = int(os.getenv("PORT", 5000))
    DEBUG = os.getenv("FLASK_ENV", "development") == "development"
    MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/medical_appointments")
    MONGO_DB_NAME = os.getenv("MONGO_DB_NAME", "medical_appointments")
    JWT_SECRET = os.getenv("JWT_SECRET", "dev_secret")
    JWT_EXPIRY_HOURS = 8
    UPLOAD_FOLDER = os.getenv("UPLOAD_FOLDER", str(BASE_DIR / "uploads"))
    MAX_CONTENT_LENGTH = 5 * 1024 * 1024  # 5 MB

    SECRETAIRE_USERNAME = os.getenv("SECRETAIRE_USERNAME", "secretaire")
    SECRETAIRE_PASSWORD = os.getenv("SECRETAIRE_PASSWORD", "secret123")
    MEDECIN_USERNAME = os.getenv("MEDECIN_USERNAME", "medecin")
    MEDECIN_PASSWORD = os.getenv("MEDECIN_PASSWORD", "med123")

    ALLOWED_PHOTO_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "webp"}
    APPOINTMENT_STATUSES = ("planifie", "confirme", "termine", "annule")
