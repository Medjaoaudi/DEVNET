# Gestion de rendez-vous medicaux

Application web de gestion de rendez-vous medicaux conforme au cahier des charges DevNet.

## Stack technique

| Couche | Technologie |
|--------|-------------|
| Backend | **Flask** (Python) + PyMongo |
| Frontend | **Angular 17** |
| Base de donnees | **MongoDB** |
| Conteneurisation | **Docker** + **Docker Compose** |
| Automatisation | Script Bash `scripts/deploy.sh` |
| CI/CD | **GitHub Actions** (bonus) |

## Architecture backend Flask

```
backend/
├── app/
│   ├── __init__.py          # Application factory + gestion globale des erreurs
│   ├── config.py            # Configuration via variables d'environnement
│   ├── extensions.py        # Connexion MongoDB
│   ├── exceptions.py        # Erreurs metier (400, 401, 403, 404)
│   ├── middleware/auth.py   # JWT + controle des roles
│   ├── routes/              # Blueprints REST
│   ├── services/            # Logique metier
│   └── utils/               # Validation ObjectId, serialisation JSON
├── tests/                   # Tests automatises (pytest)
├── run.py                   # Point d'entree
├── Dockerfile
└── requirements.txt
```

## Installation locale

### Prerequis

- Python 3.12+
- Node.js 20+
- MongoDB (local ou Atlas)

### Backend Flask

```bash
cd backend
python -m venv .venv

# Windows
.venv\Scripts\activate

# Linux / macOS
source .venv/bin/activate

pip install -r requirements.txt
copy .env.example .env
python run.py
```

### Frontend Angular

```bash
cd frontend
npm install
npm start
```

- Frontend : http://localhost:4200
- Backend : http://localhost:5000

### Comptes de demonstration

| Role | Utilisateur | Mot de passe |
|------|-------------|--------------|
| Secretaire | `secretaire` | `secret123` |
| Medecin | `medecin` | `med123` |

## Deploiement Docker (zero intervention manuelle)

```bash
# Linux / macOS / Git Bash
bash scripts/deploy.sh

# Ou directement
docker compose up -d --build
```

Services demarres :
- MongoDB : port `27017`
- API Flask : port `5000`
- Frontend Angular : port `4200`

## API REST

### Authentification

- `POST /api/auth/login` — Connexion JWT (8h)

### Patients (JWT requis)

- `GET /api/patients` — Liste (`?search=`)
- `POST /api/patients` — Creation
- `GET /api/patients/:id` — Detail
- `PUT /api/patients/:id` — Modification
- `DELETE /api/patients/:id` — Suppression
- `PATCH /api/patients/:id/photo` — Upload photo

### Rendez-vous (JWT requis)

- `GET /api/rendezvous` — Liste avec filtres
- `POST /api/rendezvous` — Creation (**secretaire**)
- `GET /api/rendezvous/:id` — Detail
- `PUT /api/rendezvous/:id` — Modification (**secretaire**)
- `DELETE /api/rendezvous/:id` — Suppression (**secretaire**)
- `PATCH /api/rendezvous/:id/status` — Changement statut (**medecin**)
- `GET /api/rendezvous/history/:patientId` — Historique patient

## Integration API externe

L'application consomme l'API gouvernementale des jours feries :

- **Source :** `https://calendrier.api.gouv.fr/jours-feries/metropole/{annee}.json`
- **Backend :** `GET /api/holidays/check?date=YYYY-MM-DD`
- **Backend :** `GET /api/holidays/{year}`
- **Frontend :** alerte a la creation d'un RDV + calendrier mensuel avec jours feries en surbrillance

## Documentation API (Swagger UI)

Interface interactive pour tester tous les endpoints :

- **Swagger UI :** http://localhost:5000/docs/
- **Spec JSON :** http://localhost:5000/apispec.json

1. Ouvrir `/docs/`
2. Tester `POST /api/auth/login` avec `secretaire` / `secret123`
3. Copier le `token` retourne
4. Cliquer **Authorize** en haut a droite → entrer `Bearer <token>`
5. Tester les autres endpoints

## Tests

```bash
cd backend
pytest -q
```

## Gestion des erreurs

L'API renvoie des reponses JSON coherentes :

```json
{ "message": "Description de l'erreur" }
```

| Code | Cas |
|------|-----|
| 400 | Validation, donnees invalides |
| 401 | Token manquant ou expire |
| 403 | Role non autorise |
| 404 | Ressource introuvable |
| 500 | Erreur interne |
