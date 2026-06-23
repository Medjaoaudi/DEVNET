from datetime import datetime, timezone

from bson import ObjectId

from app.exceptions import ValidationError


def is_valid_object_id(value: str | None) -> bool:
    if not value or not isinstance(value, str):
        return False
    if not ObjectId.is_valid(value):
        return False
    return str(ObjectId(value)) == value


def parse_object_id(value: str, label: str = "Identifiant") -> ObjectId:
    if not is_valid_object_id(value):
        raise ValidationError(f"{label} invalide.")
    return ObjectId(value)


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def parse_date(value, label: str = "Date") -> datetime:
    if value is None:
        raise ValidationError(f"{label} invalide.")
    if isinstance(value, datetime):
        return value
    try:
        return datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except (TypeError, ValueError):
        raise ValidationError(f"{label} invalide.")
