# PharmaFinder - Partie Python

Service d'import des stocks et scripts utilitaires (FastAPI, requests, pandas).

## Installation
pip install fastapi uvicorn requests pandas openpyxl python-multipart pytest httpx

## Configuration
Modifier `app/config.py` :
- `API_URL` : adresse de l'API Spring Boot
- `EMAIL` / `MOT_DE_PASSE` : compte de test
- `MODE_SIMULATION` : True pour tester sans le backend

## Lancer le service d'import
Exécuter `app/main.py`, puis ouvrir http://127.0.0.1:8000/docs

## Scripts
- `scripts/import_catalogue.py` : import du catalogue de médicaments
- `scripts/check_stale_stock.py` : détection des stocks non mis à jour depuis 24 h
- `scripts/generate_reports.py` : rapports (médicaments en tension, zones sous-couvertes)

## Tests
Exécuter `tests/lancer_tests.py`