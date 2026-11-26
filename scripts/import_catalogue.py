import sys
from pathlib import Path

import pandas as pd

# Permet d'importer api_client depuis le dossier app
RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "app"))

import api_client  # noqa: E402

COLONNES = ["code", "nom", "dci", "forme", "dosage", "laboratoire"]


def lire_catalogue(chemin):
    """Lit et nettoie le catalogue. Renvoie (liste_de_medicaments, messages)."""
    df = pd.read_csv(chemin, dtype=str, encoding="utf-8-sig").fillna("")
    df.columns = df.columns.str.strip().str.lower()

    manquantes = [c for c in COLONNES if c not in df.columns]
    if manquantes:
        raise ValueError(f"Colonnes manquantes : {manquantes}")

    medicaments = []
    messages = []
    codes_vus = set()

    for index, ligne in df.iterrows():
        numero = index + 2
        med = {c: str(ligne[c]).strip() for c in COLONNES}
        med["code"] = med["code"].upper()
        med["nom"] = med["nom"].title()

        if med["code"] == "" or med["nom"] == "":
            messages.append(f"Ligne {numero} : rejetée (code ou nom manquant)")
            continue
        if med["code"] in codes_vus:
            messages.append(f"Ligne {numero} : doublon de {med['code']} ignoré")
            continue

        codes_vus.add(med["code"])
        medicaments.append(med)

    return medicaments, messages


def importer_catalogue(chemin):
    """Envoie chaque médicament à l'API. Renvoie (nombre_envoyés, messages)."""
    medicaments, messages = lire_catalogue(chemin)
    token = api_client.se_connecter()

    envoyes = 0
    for med in medicaments:
        try:
            api_client.ajouter_medicament(token, med)
            envoyes += 1
        except api_client.ErreurAPI as erreur:
            messages.append(f"{med['code']} : échec ({erreur})")

    return envoyes, messages


if __name__ == "__main__":
    fichier = RACINE / "data" / "catalogue.csv"
    envoyes, messages = importer_catalogue(fichier)

    print(f"\n{envoyes} médicament(s) envoyé(s).")
    print("--- Messages ---")
    for m in messages:
        print(m)