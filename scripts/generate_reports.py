import sys
from pathlib import Path

import pandas as pd

# Permet d'importer api_client depuis le dossier app
RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "app"))

import api_client  # noqa: E402

SEUIL_TENSION = 20         # recherches par pharmacie en stock
SEUIL_SOUS_COUVERTE = 40   # % de recherches sans pharmacie en stock


def medicaments_en_tension(stats):
    """Médicaments très recherchés mais peu disponibles."""
    df = pd.DataFrame(stats)
    par_med = df.groupby("medicament").agg(
        recherches=("recherches", "sum"),
        pharmacies=("pharmacies_en_stock", "sum"),
        quantite=("quantite_totale", "sum"),
    ).reset_index()

    # clip(lower=1) évite la division par zéro quand aucune pharmacie n'a le médicament
    par_med["recherches_par_pharmacie"] = (
        par_med["recherches"] / par_med["pharmacies"].clip(lower=1)
    ).round(1)

    tension = par_med[par_med["recherches_par_pharmacie"] >= SEUIL_TENSION]
    return tension.sort_values("recherches_par_pharmacie", ascending=False)


def zones_sous_couvertes(stats):
    """Zones où beaucoup de recherches ne trouvent aucune pharmacie avec du stock."""
    df = pd.DataFrame(stats)
    df["sans_stock"] = df["recherches"].where(df["pharmacies_en_stock"] == 0, 0)

    par_zone = df.groupby("zone").agg(
        recherches=("recherches", "sum"),
        sans_stock=("sans_stock", "sum"),
    ).reset_index()

    par_zone["pourcentage_sans_resultat"] = (
        par_zone["sans_stock"] / par_zone["recherches"] * 100
    ).round(1)

    sous_couvertes = par_zone[par_zone["pourcentage_sans_resultat"] >= SEUIL_SOUS_COUVERTE]
    return sous_couvertes.sort_values("pourcentage_sans_resultat", ascending=False)


def generer_rapports():
    token = api_client.se_connecter()
    stats = api_client.recuperer_statistiques(token)

    tension = medicaments_en_tension(stats)
    zones = zones_sous_couvertes(stats)

    print("=== Médicaments en tension ===")
    print(tension.to_string(index=False) if not tension.empty else "Aucun")
    print("\n=== Zones sous-couvertes ===")
    print(zones.to_string(index=False) if not zones.empty else "Aucune")

    # Sauvegarde des rapports (utf-8-sig pour que Excel affiche bien les accents)
    dossier = RACINE / "data"
    tension.to_csv(dossier / "rapport_medicaments_en_tension.csv", index=False, encoding="utf-8-sig")
    zones.to_csv(dossier / "rapport_zones_sous_couvertes.csv", index=False, encoding="utf-8-sig")
    print("\nRapports enregistrés dans le dossier data.")


if __name__ == "__main__":
    generer_rapports()