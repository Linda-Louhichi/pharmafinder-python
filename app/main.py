from fastapi import FastAPI, File, HTTPException, UploadFile

import api_client
from cleaning import nettoyer_stock

app = FastAPI(title="PharmaFinder - Service Python")


@app.get("/")
def accueil():
    return {"message": "Service Python PharmaFinder OK"}


@app.post("/stock/import")
def importer_stock(
    pharmacie_id: int | None = None,
    envoyer: bool = False,
    fichier: UploadFile = File(...),
):
    """Nettoie un fichier de stock (CSV ou Excel), puis l'envoie au backend si demandé."""
    if not fichier.filename.lower().endswith((".csv", ".xlsx")):
        raise HTTPException(status_code=400, detail="Le fichier doit être un .csv ou .xlsx")
    if envoyer and pharmacie_id is None:
        raise HTTPException(status_code=400, detail="pharmacie_id est obligatoire pour envoyer")

    try:
        propre, messages = nettoyer_stock(fichier.file, fichier.filename)
    except ValueError as erreur:
        raise HTTPException(status_code=400, detail=str(erreur))

    envoyes = 0
    if envoyer:
        try:
            token = api_client.se_connecter()
            for ligne in propre.to_dict(orient="records"):
                med_id = api_client.trouver_id_medicament(token, ligne["code_medicament"])
                if med_id is None:
                    messages.append(f"{ligne['code_medicament']} : introuvable dans le catalogue")
                    continue
                api_client.mettre_a_jour_stock(token, pharmacie_id, med_id, ligne["quantite"])
                envoyes += 1
        except api_client.ErreurAPI as erreur:
            raise HTTPException(status_code=502, detail=str(erreur))

    return {
        "nombre_lignes_valides": len(propre),
        "nombre_envoyes_au_backend": envoyes,
        "nombre_messages": len(messages),
        "lignes": propre.to_dict(orient="records"),
        "messages": messages,
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)