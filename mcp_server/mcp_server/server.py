"""
server.py — Serveur MCP médical

Ce serveur expose un outil get_medical_info que les agents
peuvent appeler via le protocole MCP.

C'est un mini-serveur HTTP indépendant qui tourne sur le port 8001.
Il est séparé du backend FastAPI (port 8000).
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn

app = FastAPI(
    title="MCP Medical Server",
    description="Serveur MCP — outils médicaux pour les agents",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Base de connaissances médicales générales ─────────────────────────────────
# En production : connecté à une vraie base de données médicale
MEDICAL_KNOWLEDGE = {
    "fievre": {
        "description": "Élévation de la température corporelle au-dessus de 38°C",
        "causes_communes": ["infection virale", "infection bactérienne", "inflammation"],
        "signes_alarme": ["fièvre > 40°C", "raideur de nuque", "difficultés respiratoires"],
        "soins_generaux": ["repos", "hydratation abondante", "paracétamol si > 38.5°C"],
    },
    "maux_de_tete": {
        "description": "Douleur localisée dans la région de la tête",
        "causes_communes": ["tension", "migraine", "infection", "déshydratation"],
        "signes_alarme": ["céphalée en coup de tonnerre", "fièvre associée", "raideur nuque"],
        "soins_generaux": ["repos dans endroit calme", "hydratation", "antalgiques si nécessaire"],
    },
    "toux": {
        "description": "Réflexe d'expulsion d'air des poumons",
        "causes_communes": ["infection respiratoire", "allergie", "asthme"],
        "signes_alarme": ["sang dans les crachats", "difficultés respiratoires", "fièvre > 39°C"],
        "soins_generaux": ["hydratation", "air humidifié", "repos"],
    },
    "douleur_abdominale": {
        "description": "Douleur localisée dans l'abdomen",
        "causes_communes": ["gastro-entérite", "appendicite", "ulcère"],
        "signes_alarme": ["douleur intense soudaine", "vomissements répétés", "fièvre associée"],
        "soins_generaux": ["repos", "hydratation légère", "éviter les aliments solides"],
    },
    "default": {
        "description": "Symptôme non répertorié",
        "causes_communes": ["à évaluer par un médecin"],
        "signes_alarme": ["aggravation rapide", "fièvre élevée", "difficultés respiratoires"],
        "soins_generaux": ["repos", "hydratation", "consultation médicale recommandée"],
    }
}


# ── Modèles Pydantic ──────────────────────────────────────────────────────────
class MedicalInfoRequest(BaseModel):
    symptom: str


class MedicalInfoResponse(BaseModel):
    symptom: str
    description: str
    causes_communes: list
    signes_alarme: list
    soins_generaux: list
    disclaimer: str


# ── Endpoint MCP — outil get_medical_info ────────────────────────────────────
@app.post("/tools/get_medical_info", response_model=MedicalInfoResponse)
async def get_medical_info(request: MedicalInfoRequest):
    """
    Outil MCP : retourne des informations médicales générales
    sur un symptôme donné.

    Cet outil est appelé par le DiagnosticAgent via mcp_client.py
    pour enrichir son analyse avec des données médicales de référence.
    """

    symptom = request.symptom.lower().strip()

    # Recherche dans la base de connaissances
    info = None
    for key in MEDICAL_KNOWLEDGE:
        if key in symptom or symptom in key:
            info = MEDICAL_KNOWLEDGE[key]
            break

    if not info:
        info = MEDICAL_KNOWLEDGE["default"]

    return MedicalInfoResponse(
        symptom=request.symptom,
        description=info["description"],
        causes_communes=info["causes_communes"],
        signes_alarme=info["signes_alarme"],
        soins_generaux=info["soins_generaux"],
        disclaimer="Ces informations sont générales et ne remplacent pas un avis médical."
    )


# ── Liste des outils disponibles ─────────────────────────────────────────────
@app.get("/tools")
async def list_tools():
    """Liste tous les outils MCP disponibles."""
    return {
        "tools": [
            {
                "name": "get_medical_info",
                "description": "Retourne des informations médicales générales sur un symptôme",
                "input": {"symptom": "string"},
            }
        ]
    }


@app.get("/health")
async def health():
    return {"status": "ok", "server": "MCP Medical Server"}


if __name__ == "__main__":
    uvicorn.run("server:app", host="0.0.0.0", port=8001, reload=True)