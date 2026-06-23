import mongomock
import pytest
from unittest.mock import patch

from app import create_app


@pytest.fixture
def app():
    mock_client = mongomock.MongoClient("mongodb://localhost/medical_appointments")
    application = create_app(
        {
            "TESTING": True,
            "MONGO_CLIENT": mock_client,
            "JWT_SECRET": "test_secret",
            "SECRETAIRE_USERNAME": "secretaire",
            "SECRETAIRE_PASSWORD": "secret123",
            "MEDECIN_USERNAME": "medecin",
            "MEDECIN_PASSWORD": "med123",
        }
    )
    return application


@pytest.fixture
def client(app):
    return app.test_client()


def _login(client, username="secretaire", password="secret123"):
    response = client.post(
        "/api/auth/login",
        json={"username": username, "password": password},
    )
    assert response.status_code == 200
    return response.get_json()["token"]


def test_health_check(client):
    response = client.get("/")
    assert response.status_code == 200
    assert response.get_json()["message"] == "API gestion rendez-vous active"


def test_login_requires_credentials(client):
    response = client.post("/api/auth/login", json={})
    assert response.status_code == 400
    assert "requis" in response.get_json()["message"]


def test_login_invalid_credentials(client):
    response = client.post(
        "/api/auth/login",
        json={"username": "secretaire", "password": "wrong"},
    )
    assert response.status_code == 401


def test_protected_route_requires_token(client):
    response = client.get("/api/patients")
    assert response.status_code == 401


def test_patient_crud_flow(client):
    token = _login(client)
    headers = {"Authorization": f"Bearer {token}"}

    create_response = client.post(
        "/api/patients",
        headers=headers,
        json={
            "firstName": "Jean",
            "lastName": "Dupont",
            "birthDate": "1990-05-15",
            "phone": "0600000000",
            "email": "jean.dupont@example.com",
        },
    )
    assert create_response.status_code == 201
    patient = create_response.get_json()
    patient_id = patient["_id"]

    list_response = client.get("/api/patients?search=Jean", headers=headers)
    assert list_response.status_code == 200
    assert len(list_response.get_json()) == 1

    get_response = client.get(f"/api/patients/{patient_id}", headers=headers)
    assert get_response.status_code == 200

    delete_response = client.delete(f"/api/patients/{patient_id}", headers=headers)
    assert delete_response.status_code == 200


def test_rendezvous_role_restriction(client):
    token = _login(client, "medecin", "med123")
    headers = {"Authorization": f"Bearer {token}"}

    response = client.post(
        "/api/rendezvous",
        headers=headers,
        json={
            "patientId": "507f1f77bcf86cd799439011",
            "doctorName": "Dr Martin",
            "dateTime": "2026-06-20T10:00:00",
            "reason": "Consultation",
        },
    )
    assert response.status_code == 403


@patch(
    "app.services.holiday_service._fetch_holidays",
    return_value={"2026-05-01": "Fete du Travail", "2026-12-25": "Noel"},
)
def test_holiday_check_uses_external_api(mock_fetch, client):
    token = _login(client)
    headers = {"Authorization": f"Bearer {token}"}

    response = client.get("/api/holidays/check?date=2026-05-01", headers=headers)
    assert response.status_code == 200
    payload = response.get_json()
    assert payload["isHoliday"] is True
    assert payload["name"] == "Fete du Travail"
    assert payload["source"] == "calendrier.api.gouv.fr"
    mock_fetch.assert_called_once_with(2026)


@patch(
    "app.services.holiday_service._fetch_holidays",
    return_value={"2026-05-01": "Fete du Travail"},
)
def test_holiday_list_by_year(mock_fetch, client):
    token = _login(client)
    headers = {"Authorization": f"Bearer {token}"}

    response = client.get("/api/holidays/2026", headers=headers)
    assert response.status_code == 200
    payload = response.get_json()
    assert payload["year"] == 2026
    assert len(payload["holidays"]) == 1
    mock_fetch.assert_called_once_with(2026)
