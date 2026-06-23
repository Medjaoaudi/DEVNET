from flask import Blueprint, request

from app.middleware.auth import token_required
from app.services import holiday_service

holidays_bp = Blueprint("holidays", __name__, url_prefix="/api/holidays")


@holidays_bp.get("/check")
@token_required
def check_holiday():
    result = holiday_service.check_holiday(request.args.get("date"))
    return result, 200


@holidays_bp.get("/<int:year>")
@token_required
def get_holidays(year: int):
    result = holiday_service.get_holidays(year)
    return result, 200
