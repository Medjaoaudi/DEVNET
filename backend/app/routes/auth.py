from flask import Blueprint, request

from app.middleware.auth import token_required
from app.services import auth_service

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


@auth_bp.post("/login")
def login():
    data = request.get_json(silent=True) or {}
    result = auth_service.login(data.get("username"), data.get("password"))
    return result, 200
