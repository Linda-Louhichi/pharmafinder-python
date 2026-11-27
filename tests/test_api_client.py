import pytest
import requests

import api_client
import config


def test_token_simulation(monkeypatch):
    monkeypatch.setattr(config, "MODE_SIMULATION", True)
    assert api_client.se_connecter() == "faux-token-de-test"


def test_recherche_simulation(monkeypatch):
    monkeypatch.setattr(config, "MODE_SIMULATION", True)
    resultats = api_client.rechercher_medicaments("token", "para")
    assert [m["nom"] for m in resultats] == ["Paracétamol"]


def test_connexion_impossible(monkeypatch):
    monkeypatch.setattr(config, "MODE_SIMULATION", False)
    monkeypatch.setattr(config, "AUTHENTIFICATION", True)

    def faux_post(*args, **kwargs):
        raise requests.ConnectionError("serveur éteint")

    monkeypatch.setattr(api_client.requests, "post", faux_post)

    with pytest.raises(api_client.ErreurAPI):
        api_client.se_connecter()