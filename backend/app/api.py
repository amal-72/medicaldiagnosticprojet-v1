"""
api.py — API FastAPI du système médical

C'est notre propre API qui encapsule LangGraph.
Le frontend parlera avec ces endpoints, pas directement avec LangGraph.

4 endpoints :
- POST /consultation/start   → démarrer une consultation
- POST /consultation/resume  → médecin envoie son traitement
- GET  /consultation/{id}    → voir l'état en cours
- GET  /consultation/{id}/report → récupérer le rapport final
"""

import uuid
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List

from app.graph import builder
from langgraph.checkpoint.memory import MemorySaver

# ── Initialisation FastAPI ────────────────────────────────────────────────────
app = FastAPI(
    title="Système de Diagnostic Médical",
    description="API multi-agents LangGraph — Pr. Mohamed YOUSSFI",
    version="1.0.0"
)

# ── CORS — permet au frontend de communiquer avec l'API ──────────────────────
# Sans ça, le navigateur bloque les requêtes du frontend vers l'API.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # En production : mettre l'URL du frontend
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Initialisation du graphe avec MemorySaver ─────────────────────────────────
# On recompile le graphe avec MemorySaver pour la persistance entre requêtes.
memory = MemorySaver()
graph = builder.compile(
    checkpointer=memory,
    interrupt_before=["physician_review"],
)


# ── Modèles Pydantic ──────────────────────────────────────────────────────────
# Pydantic valide automatiquement les données reçues dans les requêtes.
# Si un champ obligatoire manque → FastAPI retourne une erreur 422 claire.

class StartConsultationRequest(BaseModel):
    """Données envoyées par le patient pour démarrer une consultation."""
    initial_message: str
    patient_responses: Optional[List[str]] = None


class ResumeConsultationRequest(BaseModel):
    """Données envoyées par le médecin pour reprendre la consultation."""
    physician_treatment: str


# ── Endpoint 1 : Démarrer une consultation ───────────────────────────────────
@app.post("/consultation/start")
async def start_consultation(request: StartConsultationRequest):
    """
    Le patient décrit son cas et envoie ses réponses aux 5 questions.
    Le graphe tourne jusqu'à l'interruption physician_review.
    Retourne le thread_id pour suivre la consultation.
    """

    # Génère un identifiant unique pour cette consultation
    thread_id = str(uuid.uuid4())
    config = {"configurable": {"thread_id": thread_id}}

    # Construit l'état initial
    initial_state = {
        "messages": [
            {"role": "user", "content": request.initial_message}
        ],
        "patient_responses": request.patient_responses or [
            request.initial_message,
            "Durée non précisée.",
            "Température non précisée.",
            "Pas d'antécédent connu.",
            "Aucun médicament.",
        ]
    }

    # Lance le graphe — il s'arrête automatiquement avant physician_review
    try:
        for _ in graph.stream(initial_state, config=config, stream_mode="updates"):
            pass  # On laisse tourner jusqu'à l'interruption
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    # Récupère l'état après l'interruption
    state = graph.get_state(config=config)

    return {
        "thread_id": thread_id,
        "status": "waiting_for_physician",
        "diagnostic_summary": state.values.get("diagnostic_summary", ""),
        "interim_care": state.values.get("interim_care", ""),
        "question_count": state.values.get("question_count", 0),
    }


# ── Endpoint 2 : Reprendre après le médecin ──────────────────────────────────
@app.post("/consultation/{thread_id}/resume")
async def resume_consultation(
    thread_id: str,
    request: ResumeConsultationRequest
):
    """
    Le médecin envoie son traitement.
    Le graphe reprend et génère le rapport final.
    """

    config = {"configurable": {"thread_id": thread_id}}

    # Vérifie que la consultation existe
    try:
        state = graph.get_state(config=config)
    except Exception:
        raise HTTPException(status_code=404, detail="Consultation non trouvée.")

    # Injecte le traitement du médecin dans l'état
    graph.update_state(
        config=config,
        values={"physician_treatment": request.physician_treatment},
        as_node="physician_review",
    )

    # Reprend le graphe depuis physician_review → ReportAgent → FIN
    try:
        for _ in graph.stream(None, config=config, stream_mode="updates"):
            pass
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    # Récupère l'état final
    final_state = graph.get_state(config=config)

    return {
        "thread_id": thread_id,
        "status": "completed",
        "final_report": final_state.values.get("final_report", ""),
    }


# ── Endpoint 3 : Voir l'état d'une consultation ──────────────────────────────
@app.get("/consultation/{thread_id}")
async def get_consultation(thread_id: str):
    """
    Retourne l'état complet d'une consultation.
    Utile pour le frontend pour afficher la progression.
    """

    config = {"configurable": {"thread_id": thread_id}}

    try:
        state = graph.get_state(config=config)
    except Exception:
        raise HTTPException(status_code=404, detail="Consultation non trouvée.")

    return {
        "thread_id": thread_id,
        "status": "completed" if state.values.get("final_report") else "waiting_for_physician",
        "diagnostic_summary":  state.values.get("diagnostic_summary", ""),
        "interim_care":        state.values.get("interim_care", ""),
        "physician_treatment": state.values.get("physician_treatment", ""),
        "final_report":        state.values.get("final_report", ""),
        "question_count":      state.values.get("question_count", 0),
    }


# ── Endpoint 4 : Récupérer le rapport final ──────────────────────────────────
@app.get("/consultation/{thread_id}/report")
async def get_report(thread_id: str):
    """
    Retourne uniquement le rapport final.
    Appelé par le frontend pour afficher l'écran 4 (rapport).
    """

    config = {"configurable": {"thread_id": thread_id}}

    try:
        state = graph.get_state(config=config)
    except Exception:
        raise HTTPException(status_code=404, detail="Consultation non trouvée.")

    final_report = state.values.get("final_report", "")

    if not final_report:
        raise HTTPException(
            status_code=400,
            detail="Rapport pas encore généré. Le médecin doit d'abord valider."
        )

    return {
        "thread_id": thread_id,
        "final_report": final_report,
    }


# ── Point d'entrée ────────────────────────────────────────────────────────────
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.api:app", host="0.0.0.0", port=8000, reload=True)