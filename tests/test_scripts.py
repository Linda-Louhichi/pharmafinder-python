from datetime import datetime, timedelta

from check_stale_stock import grouper_par_pharmacie, trouver_stocks_perimes
from generate_reports import medicaments_en_tension, zones_sous_couvertes

MAINTENANT = datetime(2026, 11, 26, 12, 0, 0)


def il_y_a(heures):
    return (MAINTENANT - timedelta(hours=heures)).isoformat()


def test_stocks_perimes():
    stocks = [
        {"pharmacie_id": 1, "pharmacie": "A", "medicament": "M1", "date_mise_a_jour": il_y_a(2)},
        {"pharmacie_id": 1, "pharmacie": "A", "medicament": "M2", "date_mise_a_jour": il_y_a(30)},
    ]

    perimes = trouver_stocks_perimes(stocks, maintenant=MAINTENANT)

    assert len(perimes) == 1
    assert perimes[0]["medicament"] == "M2"
    assert perimes[0]["heures_depuis_maj"] == 30


def test_grouper_par_pharmacie():
    perimes = [
        {"pharmacie_id": 1, "pharmacie": "A", "medicament": "M1", "heures_depuis_maj": 30},
        {"pharmacie_id": 1, "pharmacie": "A", "medicament": "M2", "heures_depuis_maj": 40},
        {"pharmacie_id": 2, "pharmacie": "B", "medicament": "M1", "heures_depuis_maj": 26},
    ]

    groupes = grouper_par_pharmacie(perimes)

    assert len(groupes) == 2
    assert len(groupes[1]["medicaments"]) == 2


def test_medicaments_en_tension():
    stats = [
        {"zone": "Z1", "medicament": "A", "recherches": 100, "pharmacies_en_stock": 1, "quantite_totale": 5},
        {"zone": "Z1", "medicament": "B", "recherches": 30, "pharmacies_en_stock": 3, "quantite_totale": 50},
    ]

    tension = medicaments_en_tension(stats)

    assert list(tension["medicament"]) == ["A"]


def test_zones_sous_couvertes():
    stats = [
        {"zone": "Z1", "medicament": "A", "recherches": 100, "pharmacies_en_stock": 0, "quantite_totale": 0},
        {"zone": "Z2", "medicament": "A", "recherches": 100, "pharmacies_en_stock": 2, "quantite_totale": 20},
    ]

    zones = zones_sous_couvertes(stats)

    assert list(zones["zone"]) == ["Z1"]