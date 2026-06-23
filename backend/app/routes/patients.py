from flask import Blueprint, request

from app.middleware.auth import token_required
from app.services import patient_service

patients_bp = Blueprint("patients", __name__, url_prefix="/api/patients")


@patients_bp.get("")
@token_required
def list_patients():
    patients = patient_service.get_patients(request.args.get("search"))
    return patients, 200


@patients_bp.post("")
@token_required
def create_patient():
    data = request.get_json(silent=True) or {}
    patient = patient_service.create_patient(data)
    return patient, 201


@patients_bp.get("/<patient_id>")
@token_required
def get_patient(patient_id):
    patient = patient_service.get_patient_by_id(patient_id)
    return patient, 200


@patients_bp.put("/<patient_id>")
@token_required
def update_patient(patient_id):
    data = request.get_json(silent=True) or {}
    patient = patient_service.update_patient(patient_id, data)
    return patient, 200


@patients_bp.delete("/<patient_id>")
@token_required
def delete_patient(patient_id):
    result = patient_service.delete_patient(patient_id)
    return result, 200


@patients_bp.patch("/<patient_id>/photo")
@token_required
def upload_patient_photo(patient_id):
    photo = request.files.get("photo")
    patient = patient_service.upload_patient_photo(patient_id, photo)
    return patient, 200
