"""L'API de l'équipe Data/IA. Swagger : http://localhost:8000/docs"""

import os
from typing import Annotated

import httpx
from fastapi import Depends, FastAPI, Header, HTTPException
from pydantic import BaseModel

from reco.routes import router as reco_router

# Configuration dans .env (uvicorn --env-file .env). Sans clé, le service refuse de démarrer.
API_KEY = os.environ["API_KEY"]
OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://localhost:11434")
# Un seul modèle pour tout le service (voir propositions/modele-unique/)
MODEL = os.environ.get("MODEL", "qwen2.5:3b")

app = FastAPI(title="IA de l'équipe Data/IA", version="1.1.0")


def verifier_cle(x_api_key: Annotated[str, Header()] = "") -> None:
    if x_api_key != API_KEY:
        raise HTTPException(status_code=401, detail="Clé d'API invalide")


# Recommandation de fragrances pour boutiques (dossier reco/, voir ai/README.md)
app.include_router(reco_router, dependencies=[Depends(verifier_cle)])


class Question(BaseModel):
    question: str


class Answer(BaseModel):
    answer: str
    model: str


@app.post("/answer", responses={502: {"description": "Ollama injoignable ou modèle absent."}})
def answer(body: Question, x_api_key: Annotated[str, Header()] = "") -> Answer:
    """Répond à une question. Exige l'en-tête X-API-Key."""
    if x_api_key != API_KEY:
        raise HTTPException(status_code=401, detail="Clé d'API invalide")
    # Le travail de l'équipe Data/IA : prompt, RAG, modèle affiné… Ici, Ollama en local.
    try:
        response = httpx.post(
            f"{OLLAMA_URL}/api/chat",
            json={
                "model": MODEL,
                "messages": [{"role": "user", "content": body.question}],
                "stream": False,
            },
            timeout=60,
        )
        response.raise_for_status()
    except httpx.HTTPError as exc:
        # Erreur claire plutôt qu'une erreur 500 quand Ollama est arrêté
        raise HTTPException(status_code=502, detail=f"Ollama injoignable : {exc}") from exc
    return Answer(answer=response.json()["message"]["content"], model=MODEL)