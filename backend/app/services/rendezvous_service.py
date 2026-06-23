import re
from datetime import datetime, time, timezone

from flask import current_app
from pymongo import ReturnDocument

from app.exceptions import NotFoundError, ValidationError
from app.extensions import get_db
from app.utils.mongo import is_valid_object_id, parse_date, parse_object_id, utc_now
from app.utils.serializers import serialize_doc, serialize_docs


def _rendezvous_collection():
    return get_db().rendezvous


def _populate_patient(rendezvous: dict | None) -> dict | None:
    if not rendezvous:
        return None

    patient_id = rendezvous.get("patientId")
    if isinstance(patient_id, dict):
        return serialize_doc(rendezvous)

    if patient_id is not None:
        patient = get_db().patients.find_one({"_id": patient_id})
        rendezvous = {**rendezvous, "patientId": patient}

    return serialize_doc(rendezvous)


def _populate_patients(rendezvous_list: list[dict]) -> list[dict]:
    return [_populate_patient(item) for item in rendezvous_list]


def _validate_rendezvous_payload(data: dict, partial: bool = False) -> dict:
    if not data:
        raise ValidationError("Donnees rendez-vous invalides.")

    required_fields = ("patientId", "doctorName", "dateTime", "reason")
    if not partial:
        for field in required_fields:
            if not data.get(field):
                raise ValidationError(f"Le champ '{field}' est obligatoire.")

    payload = {}
    for field in ("patientId", "doctorName", "dateTime", "reason", "status"):
        if field in data:
            value = data[field]
            if field in required_fields and not value:
                raise ValidationError(f"Le champ '{field}' est obligatoire.")
            if isinstance(value, str):
                value = value.strip()
            payload[field] = value

    if "patientId" in payload:
        payload["patientId"] = parse_object_id(str(payload["patientId"]), "Identifiant patient")
        patient = get_db().patients.find_one({"_id": payload["patientId"]})
        if not patient:
            raise NotFoundError("Patient introuvable.")

    if "dateTime" in payload:
        payload["dateTime"] = parse_date(payload["dateTime"], "Date de rendez-vous")

    if "status" in payload:
        allowed = current_app.config["APPOINTMENT_STATUSES"]
        if payload["status"] not in allowed:
            raise ValidationError("Statut invalide.")

    return payload


def create_rendezvous(data: dict) -> dict:
    payload = _validate_rendezvous_payload(data)
    now = utc_now()
    payload["status"] = payload.get("status", "planifie")
    payload["createdAt"] = now
    payload["updatedAt"] = now

    result = _rendezvous_collection().insert_one(payload)
    rendezvous = _rendezvous_collection().find_one({"_id": result.inserted_id})
    return serialize_doc(rendezvous)


def get_rendezvous(filters: dict) -> list[dict]:
    query = {}

    date = filters.get("date")
    if date:
        day = datetime.fromisoformat(date).date()
        day_start = datetime.combine(day, time.min, tzinfo=timezone.utc)
        day_end = datetime.combine(day, time.max, tzinfo=timezone.utc)
        query["dateTime"] = {"$gte": day_start, "$lte": day_end}

    doctor = filters.get("doctor")
    if doctor:
        query["doctorName"] = re.compile(re.escape(doctor), re.IGNORECASE)

    status = filters.get("status")
    if status:
        query["status"] = status

    patient_id = filters.get("patientId")
    if patient_id and is_valid_object_id(patient_id):
        query["patientId"] = parse_object_id(patient_id, "Identifiant patient")

    start_date = filters.get("startDate")
    end_date = filters.get("endDate")
    if start_date or end_date:
        query.setdefault("dateTime", {})
        if start_date:
            query["dateTime"]["$gte"] = parse_date(start_date, "Date de debut")
        if end_date:
            query["dateTime"]["$lte"] = parse_date(end_date, "Date de fin")

    rendezvous_list = _rendezvous_collection().find(query).sort("dateTime", 1)
    return _populate_patients(list(rendezvous_list))


def get_patient_history(patient_id: str) -> list[dict]:
    object_id = parse_object_id(patient_id, "Identifiant patient")
    history = _rendezvous_collection().find({"patientId": object_id}).sort("dateTime", -1)
    return _populate_patients(list(history))


def get_rendezvous_by_id(rendezvous_id: str) -> dict:
    object_id = parse_object_id(rendezvous_id, "Identifiant rendez-vous")
    rendezvous = _rendezvous_collection().find_one({"_id": object_id})
    if not rendezvous:
        raise NotFoundError("Rendez-vous introuvable.")
    return _populate_patient(rendezvous)


def update_rendezvous(rendezvous_id: str, data: dict) -> dict:
    object_id = parse_object_id(rendezvous_id, "Identifiant rendez-vous")
    payload = _validate_rendezvous_payload(data, partial=True)
    payload["updatedAt"] = utc_now()

    rendezvous = _rendezvous_collection().find_one_and_update(
        {"_id": object_id},
        {"$set": payload},
        return_document=ReturnDocument.AFTER,
    )
    if not rendezvous:
        raise NotFoundError("Rendez-vous introuvable.")
    return serialize_doc(rendezvous)


def update_rendezvous_status(rendezvous_id: str, status: str | None) -> dict:
    object_id = parse_object_id(rendezvous_id, "Identifiant rendez-vous")
    allowed = current_app.config["APPOINTMENT_STATUSES"]
    if status not in allowed:
        raise ValidationError("Statut invalide.")

    rendezvous = _rendezvous_collection().find_one_and_update(
        {"_id": object_id},
        {"$set": {"status": status, "updatedAt": utc_now()}},
        return_document=ReturnDocument.AFTER,
    )
    if not rendezvous:
        raise NotFoundError("Rendez-vous introuvable.")
    return _populate_patient(rendezvous)


def delete_rendezvous(rendezvous_id: str) -> dict:
    object_id = parse_object_id(rendezvous_id, "Identifiant rendez-vous")
    rendezvous = _rendezvous_collection().find_one_and_delete({"_id": object_id})
    if not rendezvous:
        raise NotFoundError("Rendez-vous introuvable.")
    return {"message": "Rendez-vous supprime avec succes."}
