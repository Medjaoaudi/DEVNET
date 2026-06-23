from flask import Blueprint, request

from app.middleware.auth import roles_required, token_required
from app.services import rendezvous_service

rendezvous_bp = Blueprint("rendezvous", __name__, url_prefix="/api/rendezvous")


@rendezvous_bp.get("")
@token_required
def list_rendezvous():
    filters = {
        "date": request.args.get("date"),
        "doctor": request.args.get("doctor"),
        "status": request.args.get("status"),
        "patientId": request.args.get("patientId"),
        "startDate": request.args.get("startDate"),
        "endDate": request.args.get("endDate"),
    }
    rendezvous = rendezvous_service.get_rendezvous(filters)
    return rendezvous, 200


@rendezvous_bp.post("")
@token_required
@roles_required("secretaire")
def create_rendezvous():
    data = request.get_json(silent=True) or {}
    rendezvous = rendezvous_service.create_rendezvous(data)
    return rendezvous, 201


@rendezvous_bp.get("/history/<patient_id>")
@token_required
def get_patient_history(patient_id):
    history = rendezvous_service.get_patient_history(patient_id)
    return history, 200


@rendezvous_bp.patch("/<rendezvous_id>/status")
@token_required
@roles_required("medecin")
def update_rendezvous_status(rendezvous_id):
    data = request.get_json(silent=True) or {}
    rendezvous = rendezvous_service.update_rendezvous_status(
        rendezvous_id,
        data.get("status"),
    )
    return rendezvous, 200


@rendezvous_bp.get("/<rendezvous_id>")
@token_required
def get_rendezvous(rendezvous_id):
    rendezvous = rendezvous_service.get_rendezvous_by_id(rendezvous_id)
    return rendezvous, 200


@rendezvous_bp.put("/<rendezvous_id>")
@token_required
@roles_required("secretaire")
def update_rendezvous(rendezvous_id):
    data = request.get_json(silent=True) or {}
    rendezvous = rendezvous_service.update_rendezvous(rendezvous_id, data)
    return rendezvous, 200


@rendezvous_bp.delete("/<rendezvous_id>")
@token_required
@roles_required("secretaire")
def delete_rendezvous(rendezvous_id):
    result = rendezvous_service.delete_rendezvous(rendezvous_id)
    return result, 200
