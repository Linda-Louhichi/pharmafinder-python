from pathlib import Path

import pandas as pd

COLONNES = ["code_medicament", "nom", "quantite", "statut"]
STATUTS_VALIDES = ["en stock", "stock faible", "rupture"]


def texte(valeur):
    """Transforme une valeur en texte sans espaces inutiles ('' si vide)."""
    if pd.isna(valeur):
        return ""
    return str(valeur).strip()


def lire_fichier(fichier, nom_fichier):
    """Lit un fichier CSV ou Excel (.xlsx) et renvoie un tableau pandas."""
    nom = str(nom_fichier).lower()
    if nom.endswith(".csv"):
        return pd.read_csv(fichier, dtype=str, encoding="utf-8-sig")
    if nom.endswith(".xlsx"):
        return pd.read_excel(fichier, dtype=str)
    raise ValueError("Format non supporté : utilisez un fichier .csv ou .xlsx")


def nettoyer_stock(chemin_fichier, nom_fichier=None):
    """Lit un fichier de stock (CSV ou Excel) et renvoie (tableau_propre, messages)."""
    df = lire_fichier(chemin_fichier, nom_fichier or chemin_fichier)
    df.columns = df.columns.str.strip().str.lower()

    # 1. Vérifier que toutes les colonnes attendues sont là
    manquantes = [c for c in COLONNES if c not in df.columns]
    if manquantes:
        raise ValueError(f"Colonnes manquantes : {manquantes}")

    messages = []
    lignes_propres = {}  # clé = code du médicament (évite les doublons)

    for index, ligne in df.iterrows():
        numero = index + 2  # la ligne 1 du fichier est l'en-tête

        code = texte(ligne["code_medicament"]).upper()
        nom = texte(ligne["nom"]).title()
        quantite_texte = texte(ligne["quantite"])
        statut = texte(ligne["statut"]).lower()

        # 2. Code et nom obligatoires
        if code == "" or nom == "":
            messages.append(f"Ligne {numero} : rejetée (code ou nom manquant)")
            continue

        # 3. Quantité : vide = 0, sinon doit être un nombre positif
        if quantite_texte == "":
            quantite = 0
        else:
            try:
                quantite = int(float(quantite_texte))
            except ValueError:
                messages.append(f"Ligne {numero} : {code} rejetée (quantité non numérique)")
                continue
        if quantite < 0:
            messages.append(f"Ligne {numero} : {code} rejetée (quantité négative : {quantite})")
            continue

        # 4. Statut : seulement les 3 valeurs autorisées
        if statut not in STATUTS_VALIDES:
            messages.append(f"Ligne {numero} : {code} rejetée (statut invalide : '{statut}')")
            continue

        # 5. Doublon : on garde la dernière version
        if code in lignes_propres:
            messages.append(f"Ligne {numero} : doublon de {code} (ancienne ligne remplacée)")

        lignes_propres[code] = {
            "code_medicament": code,
            "nom": nom,
            "quantite": quantite,
            "statut": statut,
        }

    if lignes_propres:
        propre = pd.DataFrame(list(lignes_propres.values()))
    else:
        propre = pd.DataFrame(columns=COLONNES)
    return propre, messages


if __name__ == "__main__":
    # Test rapide avec le fichier de démonstration
    fichier = Path(__file__).resolve().parent.parent / "data" / "stock.csv"
    propre, messages = nettoyer_stock(fichier)

    print("--- Tableau propre ---")
    print(propre.to_string(index=False))
    print("\n--- Messages ---")
    for m in messages:
        print(m)