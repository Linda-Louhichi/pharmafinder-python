from fastapi import FastAPI, File, HTTPException, UploadFile

from cleaning import nettoyer_stock

app = FastAPI(title="PharmaFinder - Service Python")


@app.get("/")
def accueil():
    return {"message": "Service Python PharmaFinder OK"}


@app.post("/stock/import")
def importer_stock(fichier: UploadFile = File(...)):
    """Reçoit un fichier CSV ou Excel de stock, le nettoie et renvoie le résultat."""
    if not fichier.filename.lower().endswith((".csv", ".xlsx")):
        raise HTTPException(status_code=400, detail="Le fichier doit être un .csv ou .xlsx")

    try:
        propre, messages = nettoyer_stock(fichier.file, fichier.filename)
    except ValueError as erreur:
        raise HTTPException(status_code=400, detail=str(erreur))

    return {
        "nombre_lignes_valides": len(propre),
        "nombre_messages": len(messages),
        "lignes": propre.to_dict(orient="records"),
        "messages": messages,
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)