import io

import pandas as pd
import pytest

pytest.importorskip("httpx")

from fastapi.testclient import TestClient  # noqa: E402

from main import app  # noqa: E402

client = TestClient(app)

CSV = (
    b"code_medicament,nom,quantite,statut\n"
    b"D001, doliprane 500 ,20,en stock\n"
    b"A002,AMOXIL,-5,rupture\n"
)


def test_accueil():
    reponse = client.get("/")
    assert reponse.status_code == 200
    assert reponse.json()["message"] == "Service Python PharmaFinder OK"


def test_import_csv():
    reponse = client.post(
        "/stock/import",
        files={"fichier": ("stock.csv", CSV, "text/csv")},
    )
    assert reponse.status_code == 200
    donnees = reponse.json()
    assert donnees["nombre_lignes_valides"] == 1
    assert donnees["nombre_messages"] == 1


def test_mauvaise_extension():
    reponse = client.post(
        "/stock/import",
        files={"fichier": ("stock.txt", b"abc", "text/plain")},
    )
    assert reponse.status_code == 400


def test_import_excel():
    df = pd.DataFrame({
        "code_medicament": ["D001"],
        "nom": ["doliprane"],
        "quantite": [10],
        "statut": ["en stock"],
    })
    tampon = io.BytesIO()
    df.to_excel(tampon, index=False)

    reponse = client.post(
        "/stock/import",
        files={"fichier": ("stock.xlsx", tampon.getvalue(),
                           "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")},
    )
    assert reponse.status_code == 200
    assert reponse.json()["nombre_lignes_valides"] == 1