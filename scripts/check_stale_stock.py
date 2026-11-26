import sys
from datetime import datetime, timedelta
from pathlib import Path

# Permet d'importer api_client depuis le dossier app
RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "app"))

import api_client  # noqa: E402

SEUIL_HEURES = 24


def trouver_stocks_perimes(stocks, maintenant=None, seuil_heures=SEUIL_HEURES):
    """Renvoie les stocks dont la dernière mise à jour dépasse le seuil."""
    maintenant = maintenant or datetime.now()
    limite = maintenant - timedelta(hours=seuil_heures)

    perimes = []
    for stock in stocks:
        date_maj = datetime.fromisoformat(stock["date_mise_a_jour"])
        if date_maj < limite:
            heures = int((maintenant - date_maj).total_seconds() // 3600)
            perimes.append({**stock, "heures_depuis_maj": heures})
    return perimes


def grouper_par_pharmacie(perimes):
    """Regroupe les stocks périmés par pharmacie (une relance par pharmacie)."""
    groupes = {}
    for stock in perimes:
        pid = stock["pharmacie_id"]
        if pid not in groupes:
            groupes[pid] = {"pharmacie": stock["pharmacie"], "medicaments": []}
        groupes[pid]["medicaments"].append(
            f"{stock['medicament']} ({stock['heures_depuis_maj']} h)"
        )
    return groupes


def verifier_et_relancer():
    token = api_client.se_connecter()
    stocks = api_client.recuperer_stocks(token)

    perimes = trouver_stocks_perimes(stocks)
    groupes = grouper_par_pharmacie(perimes)

    print(f"{len(stocks)} stock(s) vérifié(s), {len(perimes)} non mis à jour depuis plus de {SEUIL_HEURES} h.\n")

    for pid, infos in groupes.items():
        liste = ", ".join(infos["medicaments"])
        message = f"Merci de mettre à jour votre stock. Médicaments concernés : {liste}."
        print(f"{infos['pharmacie']} -> {liste}")
        try:
            api_client.relancer_pharmacie(token, pid, message)
        except api_client.ErreurAPI as erreur:
            print(f"  Échec de la relance : {erreur}")


if __name__ == "__main__":
    verifier_et_relancer()