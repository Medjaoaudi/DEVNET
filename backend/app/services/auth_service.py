import bcrypt
import jwt
from flask import current_app

from app.exceptions import UnauthorizedError, ValidationError


def _build_users() -> list[dict]:
    config = current_app.config
    return [
        {
            "username": config["SECRETAIRE_USERNAME"],
            "role": "secretaire",
            "password_hash": bcrypt.hashpw(
                config["SECRETAIRE_PASSWORD"].encode("utf-8"),
                bcrypt.gensalt(rounds=10),
            ),
        },
        {
            "username": config["MEDECIN_USERNAME"],
            "role": "medecin",
            "password_hash": bcrypt.hashpw(
                config["MEDECIN_PASSWORD"].encode("utf-8"),
                bcrypt.gensalt(rounds=10),
            ),
        },
    ]


def login(username: str | None, password: str | None) -> dict:
    if not username or not password:
        raise ValidationError("Nom d'utilisateur et mot de passe requis.")

    users = _build_users()
    user = next((item for item in users if item["username"] == username), None)
    if not user:
        raise UnauthorizedError("Identifiants invalides.")

    if not bcrypt.checkpw(password.encode("utf-8"), user["password_hash"]):
        raise UnauthorizedError("Identifiants invalides.")

    token = jwt.encode(
        {
            "username": user["username"],
            "role": user["role"],
            "exp": _token_expiry(),
        },
        current_app.config["JWT_SECRET"],
        algorithm="HS256",
    )

    return {
        "token": token,
        "user": {"username": user["username"], "role": user["role"]},
    }


def _token_expiry():
    from datetime import datetime, timedelta, timezone

    hours = current_app.config["JWT_EXPIRY_HOURS"]
    return datetime.now(timezone.utc) + timedelta(hours=hours)
