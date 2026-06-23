"""Swagger / OpenAPI configuration for the API documentation UI."""

SWAGGER_CONFIG = {
    "headers": [],
    "specs": [
        {
            "endpoint": "apispec",
            "route": "/apispec.json",
            "rule_filter": lambda rule: True,
            "model_filter": lambda tag: True,
        }
    ],
    "static_url_path": "/flasgger_static",
    "swagger_ui": True,
    "specs_route": "/docs/",
}

SWAGGER_TEMPLATE = {
    "swagger": "2.0",
    "info": {
        "title": "API Gestion Rendez-vous Medicaux",
        "description": (
            "API REST pour la gestion des patients et des rendez-vous medicaux. "
            "Authentification JWT requise pour la plupart des endpoints."
        ),
        "version": "1.0.0",
        "contact": {
            "name": "DevNet - Gestion RDV",
        },
    },
    "host": "localhost:5000",
    "basePath": "/",
    "schemes": ["http"],
    "securityDefinitions": {
        "Bearer": {
            "type": "apiKey",
            "name": "Authorization",
            "in": "header",
            "description": "JWT token. Format: Bearer <token>",
        }
    },
    "security": [{"Bearer": []}],
    "tags": [
        {"name": "Health", "description": "Verification de l'API"},
        {"name": "Auth", "description": "Authentification"},
        {"name": "Patients", "description": "Gestion des patients"},
        {"name": "Rendez-vous", "description": "Gestion des rendez-vous"},
        {"name": "Jours feries", "description": "API externe calendrier.api.gouv.fr"},
    ],
    "paths": {
        "/": {
            "get": {
                "tags": ["Health"],
                "summary": "Verifier que l'API est active",
                "security": [],
                "responses": {
                    "200": {
                        "description": "API active",
                        "schema": {
                            "type": "object",
                            "properties": {
                                "message": {"type": "string", "example": "API gestion rendez-vous active"}
                            },
                        },
                    }
                },
            }
        },
        "/api/auth/login": {
            "post": {
                "tags": ["Auth"],
                "summary": "Connexion utilisateur",
                "security": [],
                "parameters": [
                    {
                        "in": "body",
                        "name": "body",
                        "required": True,
                        "schema": {
                            "type": "object",
                            "required": ["username", "password"],
                            "properties": {
                                "username": {"type": "string", "example": "secretaire"},
                                "password": {"type": "string", "example": "secret123"},
                            },
                        },
                    }
                ],
                "responses": {
                    "200": {
                        "description": "Connexion reussie",
                        "schema": {
                            "type": "object",
                            "properties": {
                                "token": {"type": "string"},
                                "user": {
                                    "type": "object",
                                    "properties": {
                                        "username": {"type": "string"},
                                        "role": {"type": "string", "enum": ["secretaire", "medecin"]},
                                    },
                                },
                            },
                        },
                    },
                    "400": {"description": "Champs manquants"},
                    "401": {"description": "Identifiants invalides"},
                },
            }
        },
        "/api/patients": {
            "get": {
                "tags": ["Patients"],
                "summary": "Lister les patients",
                "parameters": [
                    {
                        "in": "query",
                        "name": "search",
                        "type": "string",
                        "required": False,
                        "description": "Recherche par nom ou prenom",
                    }
                ],
                "responses": {
                    "200": {"description": "Liste des patients"},
                    "401": {"description": "Token manquant ou invalide"},
                },
            },
            "post": {
                "tags": ["Patients"],
                "summary": "Creer un patient",
                "parameters": [
                    {
                        "in": "body",
                        "name": "body",
                        "required": True,
                        "schema": {"$ref": "#/definitions/PatientInput"},
                    }
                ],
                "responses": {
                    "201": {"description": "Patient cree"},
                    "400": {"description": "Donnees invalides"},
                    "401": {"description": "Non authentifie"},
                },
            },
        },
        "/api/patients/{patient_id}": {
            "get": {
                "tags": ["Patients"],
                "summary": "Obtenir un patient par ID",
                "parameters": [
                    {
                        "in": "path",
                        "name": "patient_id",
                        "type": "string",
                        "required": True,
                        "description": "Identifiant MongoDB du patient",
                    }
                ],
                "responses": {
                    "200": {"description": "Detail du patient"},
                    "404": {"description": "Patient introuvable"},
                },
            },
            "put": {
                "tags": ["Patients"],
                "summary": "Modifier un patient",
                "parameters": [
                    {"in": "path", "name": "patient_id", "type": "string", "required": True},
                    {"in": "body", "name": "body", "schema": {"$ref": "#/definitions/PatientInput"}},
                ],
                "responses": {
                    "200": {"description": "Patient mis a jour"},
                    "404": {"description": "Patient introuvable"},
                },
            },
            "delete": {
                "tags": ["Patients"],
                "summary": "Supprimer un patient",
                "parameters": [
                    {"in": "path", "name": "patient_id", "type": "string", "required": True}
                ],
                "responses": {
                    "200": {"description": "Patient supprime"},
                    "404": {"description": "Patient introuvable"},
                },
            },
        },
        "/api/patients/{patient_id}/photo": {
            "patch": {
                "tags": ["Patients"],
                "summary": "Uploader une photo patient",
                "consumes": ["multipart/form-data"],
                "parameters": [
                    {"in": "path", "name": "patient_id", "type": "string", "required": True},
                    {
                        "in": "formData",
                        "name": "photo",
                        "type": "file",
                        "required": True,
                        "description": "Image (png, jpg, jpeg, gif, webp)",
                    },
                ],
                "responses": {
                    "200": {"description": "Photo mise a jour"},
                    "400": {"description": "Fichier manquant ou format invalide"},
                    "404": {"description": "Patient introuvable"},
                },
            }
        },
        "/api/rendezvous": {
            "get": {
                "tags": ["Rendez-vous"],
                "summary": "Lister les rendez-vous",
                "parameters": [
                    {"in": "query", "name": "date", "type": "string", "format": "date"},
                    {"in": "query", "name": "doctor", "type": "string"},
                    {"in": "query", "name": "status", "type": "string", "enum": ["planifie", "confirme", "termine", "annule"]},
                    {"in": "query", "name": "patientId", "type": "string"},
                    {"in": "query", "name": "startDate", "type": "string", "format": "date-time"},
                    {"in": "query", "name": "endDate", "type": "string", "format": "date-time"},
                ],
                "responses": {"200": {"description": "Liste des rendez-vous"}},
            },
            "post": {
                "tags": ["Rendez-vous"],
                "summary": "Creer un rendez-vous (role: secretaire)",
                "parameters": [
                    {
                        "in": "body",
                        "name": "body",
                        "required": True,
                        "schema": {"$ref": "#/definitions/RendezVousInput"},
                    }
                ],
                "responses": {
                    "201": {"description": "Rendez-vous cree"},
                    "403": {"description": "Role non autorise"},
                },
            },
        },
        "/api/rendezvous/history/{patient_id}": {
            "get": {
                "tags": ["Rendez-vous"],
                "summary": "Historique des rendez-vous d'un patient",
                "parameters": [
                    {"in": "path", "name": "patient_id", "type": "string", "required": True}
                ],
                "responses": {"200": {"description": "Historique du patient"}},
            }
        },
        "/api/rendezvous/{rendezvous_id}": {
            "get": {
                "tags": ["Rendez-vous"],
                "summary": "Obtenir un rendez-vous par ID",
                "parameters": [
                    {"in": "path", "name": "rendezvous_id", "type": "string", "required": True}
                ],
                "responses": {
                    "200": {"description": "Detail du rendez-vous"},
                    "404": {"description": "Rendez-vous introuvable"},
                },
            },
            "put": {
                "tags": ["Rendez-vous"],
                "summary": "Modifier un rendez-vous (role: secretaire)",
                "parameters": [
                    {"in": "path", "name": "rendezvous_id", "type": "string", "required": True},
                    {"in": "body", "name": "body", "schema": {"$ref": "#/definitions/RendezVousInput"}},
                ],
                "responses": {
                    "200": {"description": "Rendez-vous mis a jour"},
                    "403": {"description": "Role non autorise"},
                },
            },
            "delete": {
                "tags": ["Rendez-vous"],
                "summary": "Supprimer un rendez-vous (role: secretaire)",
                "parameters": [
                    {"in": "path", "name": "rendezvous_id", "type": "string", "required": True}
                ],
                "responses": {
                    "200": {"description": "Rendez-vous supprime"},
                    "403": {"description": "Role non autorise"},
                },
            },
        },
        "/api/rendezvous/{rendezvous_id}/status": {
            "patch": {
                "tags": ["Rendez-vous"],
                "summary": "Changer le statut (role: medecin)",
                "parameters": [
                    {"in": "path", "name": "rendezvous_id", "type": "string", "required": True},
                    {
                        "in": "body",
                        "name": "body",
                        "required": True,
                        "schema": {
                            "type": "object",
                            "required": ["status"],
                            "properties": {
                                "status": {
                                    "type": "string",
                                    "enum": ["planifie", "confirme", "termine", "annule"],
                                }
                            },
                        },
                    },
                ],
                "responses": {
                    "200": {"description": "Statut mis a jour"},
                    "403": {"description": "Role non autorise"},
                },
            }
        },
        "/api/holidays/check": {
            "get": {
                "tags": ["Jours feries"],
                "summary": "Verifier si une date est un jour ferie (API externe gouv.fr)",
                "parameters": [
                    {
                        "in": "query",
                        "name": "date",
                        "type": "string",
                        "format": "date",
                        "required": True,
                        "example": "2026-05-01",
                    }
                ],
                "responses": {
                    "200": {
                        "description": "Resultat de verification",
                        "schema": {
                            "type": "object",
                            "properties": {
                                "date": {"type": "string"},
                                "isHoliday": {"type": "boolean"},
                                "name": {"type": "string"},
                                "source": {"type": "string"},
                            },
                        },
                    }
                },
            }
        },
        "/api/holidays/{year}": {
            "get": {
                "tags": ["Jours feries"],
                "summary": "Lister les jours feries d'une annee (API externe gouv.fr)",
                "parameters": [
                    {"in": "path", "name": "year", "type": "integer", "required": True, "example": 2026}
                ],
                "responses": {
                    "200": {"description": "Jours feries de l'annee"},
                    "502": {"description": "API externe indisponible"},
                },
            }
        },
    },
    "definitions": {
        "PatientInput": {
            "type": "object",
            "required": ["firstName", "lastName", "birthDate", "phone"],
            "properties": {
                "firstName": {"type": "string", "example": "Jean"},
                "lastName": {"type": "string", "example": "Dupont"},
                "birthDate": {"type": "string", "format": "date", "example": "1990-05-15"},
                "phone": {"type": "string", "example": "0600000000"},
                "email": {"type": "string", "example": "jean.dupont@example.com"},
                "address": {"type": "string", "example": "12 rue de Paris"},
            },
        },
        "RendezVousInput": {
            "type": "object",
            "required": ["patientId", "doctorName", "dateTime", "reason"],
            "properties": {
                "patientId": {"type": "string", "example": "507f1f77bcf86cd799439011"},
                "doctorName": {"type": "string", "example": "Dr Martin"},
                "dateTime": {"type": "string", "format": "date-time", "example": "2026-06-20T10:00:00"},
                "reason": {"type": "string", "example": "Consultation generale"},
                "status": {
                    "type": "string",
                    "enum": ["planifie", "confirme", "termine", "annule"],
                    "example": "planifie",
                },
            },
        },
        "Error": {
            "type": "object",
            "properties": {
                "message": {"type": "string", "example": "Description de l'erreur"}
            },
        },
    },
}
