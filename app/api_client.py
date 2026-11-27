import requests

import config


class ErreurAPI(Exception):
    """Erreur quand l'API Spring Boot ne répond pas comme prévu."""


def se_connecter():
    """Se connecte à l'API (POST /api/auth/login) et renvoie le token JWT."""
    if config.MODE_SIMULATION:
        return "faux-token-de-test"
    if not config.AUTHENTIFICATION:
        return ""

    try:
        reponse = requests.post(
            f"{config.API_URL}/api/auth/login",
            json={"email": config.EMAIL, "password": config.MOT_DE_PASSE},
            timeout=config.DELAI_SECONDES,
        )
        reponse.raise_for_status()
    except requests.RequestException as erreur:
        raise ErreurAPI(f"Connexion impossible : {erreur}")

    donnees = reponse.json()
    token = donnees.get("token") or donnees.get("accessToken")
    if not token:
        raise ErreurAPI(f"Token introuvable dans la réponse : {donnees}")
    return token


def rechercher_medicaments(token, texte):
    """Cherche des médicaments (GET /api/medicaments?q=...)."""
    if config.MODE_SIMULATION:
        catalogue = [
            {"id": 1, "nom": "Doliprane 500"},
            {"id": 2, "nom": "Paracétamol"},
            {"id": 3, "nom": "Amoxil"},
        ]
        return [m for m in catalogue if texte.lower() in m["nom"].lower()]

    try:
        reponse = requests.get(
            f"{config.API_URL}/api/medicaments",
            params={"q": texte},
            headers={"Authorization": f"Bearer {token}"},
            timeout=config.DELAI_SECONDES,
        )
        reponse.raise_for_status()
    except requests.RequestException as erreur:
        raise ErreurAPI(f"Recherche impossible : {erreur}")
    return reponse.json()


def ajouter_medicament(token, medicament):
    """Ajoute un médicament au catalogue (POST /api/medicaments)."""
    if config.MODE_SIMULATION:
        print(f"[SIMULATION] Envoi de : {medicament}")
        return {"id": 0, **medicament}

    try:
        reponse = requests.post(
            f"{config.API_URL}/api/medicaments",
            json=medicament,
            headers={"Authorization": f"Bearer {token}"},
            timeout=config.DELAI_SECONDES,
        )
        reponse.raise_for_status()
    except requests.RequestException as erreur:
        raise ErreurAPI(f"Ajout impossible : {erreur}")
    return reponse.json()


def recuperer_stocks(token):
    """Récupère tous les stocks (GET /api/stock) avec leur date de mise à jour."""
    if config.MODE_SIMULATION:
        from datetime import datetime, timedelta

        maintenant = datetime.now()

        def il_y_a(heures):
            return (maintenant - timedelta(hours=heures)).isoformat()

        return [
            {"pharmacie_id": 1, "pharmacie": "Pharmacie Centrale", "medicament": "Doliprane 500", "date_mise_a_jour": il_y_a(2)},
            {"pharmacie_id": 1, "pharmacie": "Pharmacie Centrale", "medicament": "Amoxil", "date_mise_a_jour": il_y_a(30)},
            {"pharmacie_id": 2, "pharmacie": "Pharmacie du Nord", "medicament": "Panadol", "date_mise_a_jour": il_y_a(50)},
            {"pharmacie_id": 2, "pharmacie": "Pharmacie du Nord", "medicament": "Doliprane 500", "date_mise_a_jour": il_y_a(26)},
            {"pharmacie_id": 3, "pharmacie": "Pharmacie Sidi Bouzid", "medicament": "Panadol", "date_mise_a_jour": il_y_a(5)},
        ]

    try:
        reponse = requests.get(
            f"{config.API_URL}/api/stock",
            headers={"Authorization": f"Bearer {token}"},
            timeout=config.DELAI_SECONDES,
        )
        reponse.raise_for_status()
    except requests.RequestException as erreur:
        raise ErreurAPI(f"Lecture des stocks impossible : {erreur}")
    return reponse.json()


def relancer_pharmacie(token, pharmacie_id, message):
    """Envoie une relance à une pharmacie (POST /api/pharmacies/{id}/relance)."""
    if config.MODE_SIMULATION:
        print(f"[SIMULATION] Relance envoyée à la pharmacie {pharmacie_id} : {message}")
        return {"envoye": True}

    try:
        reponse = requests.post(
            f"{config.API_URL}/api/pharmacies/{pharmacie_id}/relance",
            json={"message": message},
            headers={"Authorization": f"Bearer {token}"},
            timeout=config.DELAI_SECONDES,
        )
        reponse.raise_for_status()
    except requests.RequestException as erreur:
        raise ErreurAPI(f"Relance impossible : {erreur}")
    return reponse.json()


def recuperer_statistiques(token):
    """Récupère les statistiques de recherche (GET /api/admin/stats)."""
    if config.MODE_SIMULATION:
        return [
            {"zone": "Sidi Bouzid", "medicament": "Doliprane 500", "recherches": 120, "pharmacies_en_stock": 3, "quantite_totale": 80},
            {"zone": "Sidi Bouzid", "medicament": "Amoxil", "recherches": 60, "pharmacies_en_stock": 0, "quantite_totale": 0},
            {"zone": "Sidi Bouzid", "medicament": "Panadol", "recherches": 30, "pharmacies_en_stock": 2, "quantite_totale": 25},
            {"zone": "Regueb", "medicament": "Doliprane 500", "recherches": 45, "pharmacies_en_stock": 0, "quantite_totale": 0},
            {"zone": "Regueb", "medicament": "Amoxil", "recherches": 20, "pharmacies_en_stock": 1, "quantite_totale": 5},
            {"zone": "Regueb", "medicament": "Panadol", "recherches": 10, "pharmacies_en_stock": 1, "quantite_totale": 12},
            {"zone": "Meknassy", "medicament": "Doliprane 500", "recherches": 15, "pharmacies_en_stock": 1, "quantite_totale": 10},
            {"zone": "Meknassy", "medicament": "Amoxil", "recherches": 25, "pharmacies_en_stock": 0, "quantite_totale": 0},
        ]

    try:
        reponse = requests.get(
            f"{config.API_URL}/api/admin/stats",
            headers={"Authorization": f"Bearer {token}"},
            timeout=config.DELAI_SECONDES,
        )
        reponse.raise_for_status()
    except requests.RequestException as erreur:
        raise ErreurAPI(f"Lecture des statistiques impossible : {erreur}")
    return reponse.json()


def trouver_id_medicament(token, code):
    """Trouve l'id d'un médicament à partir de son code (champ 'code')."""
    if config.MODE_SIMULATION:
        return {"D001": 1, "A002": 2, "P003": 3}.get(code)

    for medicament in rechercher_medicaments(token, code):
        if str(medicament.get("code", "")).upper() == code.upper():
            return medicament.get("id")
    return None


def mettre_a_jour_stock(token, pharmacie_id, medicament_id, quantite):
    """Met à jour un stock (PUT /api/pharmacies/{id}/stock/{medId}?quantity=...)."""
    if config.MODE_SIMULATION:
        print(f"[SIMULATION] Stock pharmacie {pharmacie_id}, médicament {medicament_id} -> {quantite}")
        return {"ok": True}

    try:
        reponse = requests.put(
            f"{config.API_URL}/api/pharmacies/{pharmacie_id}/stock/{medicament_id}",
            params={"quantity": quantite},
            headers={"Authorization": f"Bearer {token}"},
            timeout=config.DELAI_SECONDES,
        )
        reponse.raise_for_status()
    except requests.RequestException as erreur:
        raise ErreurAPI(f"Mise à jour du stock impossible : {erreur}")
    return reponse.json()


if __name__ == "__main__":
    # Petit test : connexion puis recherche
    token = se_connecter()
    print("Token reçu :", repr(token))
    print("Résultats pour 'para' :", rechercher_medicaments(token, "para"))