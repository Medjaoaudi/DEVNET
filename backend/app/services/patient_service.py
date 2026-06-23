import os
import re
from pathlib import Path

from flask import current_app
from werkzeug.utils import secure_filename

from pymongo import ReturnDocument

from app.exceptions import NotFoundError, ValidationError
from app.extensions import get_db
from app.utils.mongo import parse_object_id, utc_now
from app.utils.serializers import serialize_doc, serialize_docs


def _patients_collection():
    return get_db().patients


def _validate_patient_payload(data: dict, partial: bool = False) -> dict:
    if not data:
        raise ValidationError("Donnees patient invalides.")

    required_fields = ("firstName", "lastName", "birthDate", "phone")
    if not partial:
        for field in required_fields:
            if not data.get(field):
                raise ValidationError(f"Le champ '{field}' est obligatoire.")

    payload = {}
    for field in ("firstName", "lastName", "birthDate", "phone", "email", "address", "photoUrl"):
        if field in data:
            value = data[field]
            if field in required_fields and not value:
                raise ValidationError(f"Le champ '{field}' est obligatoire.")
            if field == "email" and value:
                value = str(value).strip().lower()
            elif isinstance(value, str):
                value = value.strip()
            payload[field] = value

    if "birthDate" in payload:
        from app.utils.mongo import parse_date

        payload["birthDate"] = parse_date(payload["birthDate"], "Date de naissance")

    return payload


def create_patient(data: dict) -> dict:
    payload = _validate_patient_payload(data)
    now = utc_now()
    payload["createdAt"] = now
    payload["updatedAt"] = now
    if "photoUrl" not in payload:
        payload["photoUrl"] = None

    result = _patients_collection().insert_one(payload)
    patient = _patients_collection().find_one({"_id": result.inserted_id})
    return serialize_doc(patient)


def get_patients(search: str | None = None) -> list[dict]:
    query = {}
    if search:
        pattern = re.compile(re.escape(search), re.IGNORECASE)
        query["$or"] = [{"firstName": pattern}, {"lastName": pattern}]

    patients = _patients_collection().find(query).sort("createdAt", -1)
    return serialize_docs(list(patients))


def get_patient_by_id(patient_id: str) -> dict:
    object_id = parse_object_id(patient_id, "Identifiant patient")
    patient = _patients_collection().find_one({"_id": object_id})
    if not patient:
        raise NotFoundError("Patient introuvable.")
    return serialize_doc(patient)


def update_patient(patient_id: str, data: dict) -> dict:
    object_id = parse_object_id(patient_id, "Identifiant patient")
    payload = _validate_patient_payload(data, partial=True)
    payload["updatedAt"] = utc_now()

    patient = _patients_collection().find_one_and_update(
        {"_id": object_id},
        {"$set": payload},
        return_document=ReturnDocument.AFTER,
    )
    if not patient:
        raise NotFoundError("Patient introuvable.")
    return serialize_doc(patient)


def delete_patient(patient_id: str) -> dict:
    object_id = parse_object_id(patient_id, "Identifiant patient")
    patient = _patients_collection().find_one_and_delete({"_id": object_id})
    if not patient:
        raise NotFoundError("Patient introuvable.")
    return {"message": "Patient supprime avec succes."}


def upload_patient_photo(patient_id: str, file_storage) -> dict:
    object_id = parse_object_id(patient_id, "Identifiant patient")
    if not file_storage or not file_storage.filename:
        raise ValidationError("Aucune image envoyee.")

    filename = secure_filename(file_storage.filename)
    extension = Path(filename).suffix.lower().lstrip(".")
    allowed = current_app.config["ALLOWED_PHOTO_EXTENSIONS"]
    if extension not in allowed:
        raise ValidationError("Format d'image non supporte.")

    upload_dir = Path(current_app.config["UPLOAD_FOLDER"])
    upload_dir.mkdir(parents=True, exist_ok=True)

    stored_name = f"{int(utc_now().timestamp() * 1000)}-{os.urandom(4).hex()}.{extension}"
    file_path = upload_dir / stored_name
    file_storage.save(file_path)

    photo_url = f"/uploads/{stored_name}"
    patient = _patients_collection().find_one_and_update(
        {"_id": object_id},
        {"$set": {"photoUrl": photo_url, "updatedAt": utc_now()}},
        return_document=ReturnDocument.AFTER,
    )
    if not patient:
        file_path.unlink(missing_ok=True)
        raise NotFoundError("Patient introuvable.")

    return serialize_doc(patient)
