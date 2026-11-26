import pandas as pd
import pytest

from cleaning import nettoyer_stock

CONTENU_CSV = """code_medicament,nom,quantite,statut
D001, doliprane 500 ,20,en stock
D001, doliprane 500 ,20,en stock
A002,AMOXIL,-5,rupture
P003,Paracétamol,,stock faible
"""


def test_nettoyage_complet(tmp_path):
    fichier = tmp_path / "stock.csv"
    fichier.write_text(CONTENU_CSV, encoding="utf-8")

    propre, messages = nettoyer_stock(fichier)

    assert list(propre["code_medicament"]) == ["D001", "P003"]
    assert propre.iloc[0]["nom"] == "Doliprane 500"
    assert propre.iloc[1]["quantite"] == 0
    assert len(messages) == 2


def test_statut_invalide(tmp_path):
    fichier = tmp_path / "stock.csv"
    fichier.write_text(
        "code_medicament,nom,quantite,statut\nX1,Test,5,inconnu\n",
        encoding="utf-8",
    )

    propre, messages = nettoyer_stock(fichier)

    assert propre.empty
    assert "statut invalide" in messages[0]


def test_colonnes_manquantes(tmp_path):
    fichier = tmp_path / "stock.csv"
    fichier.write_text("code,nom\nD1,Test\n", encoding="utf-8")

    with pytest.raises(ValueError):
        nettoyer_stock(fichier)


def test_lecture_excel(tmp_path):
    df = pd.DataFrame({
        "code_medicament": ["D001"],
        "nom": ["doliprane"],
        "quantite": [10],
        "statut": ["en stock"],
    })
    fichier = tmp_path / "stock.xlsx"
    df.to_excel(fichier, index=False)

    propre, messages = nettoyer_stock(fichier)

    assert len(propre) == 1
    assert propre.iloc[0]["quantite"] == 10