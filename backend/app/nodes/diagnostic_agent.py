import os
from dotenv import load_dotenv
from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage, SystemMessage

from app.state import MedicalState
from app.tools.care_tools import recommend_interim_care
from app.tools.mcp_client import get_medical_info
load_dotenv()

llm = ChatOllama(model=os.getenv("OLLAMA_MODEL", "llama3.1"))

QUESTIONS = [
    "Quels sont vos symptômes principaux ?",
    "Depuis combien de temps avez-vous ces symptômes ?",
    "Avez-vous de la fièvre ? Si oui, combien de degrés ?",
    "Avez-vous des antécédents médicaux importants ?",
    "Prenez-vous des médicaments actuellement ?",
]


def diagnostic_agent_node(state: MedicalState) -> dict:
    """
    Version compatible Studio + API + terminal.
    Les réponses patient viennent soit :
    - De state["patient_responses"] (Studio / API)
    - Du message initial du patient (fallback)
    """

    print("\n[DiagnosticAgent] Démarrage...")

    # ── Récupère les réponses patient depuis l'état ──
    # En Studio : on passe les réponses directement dans l'input
    # En terminal : test_graph.py injecte les réponses
    patient_responses = state.get("patient_responses", [])

    # Si pas de réponses dans l'état, on prend le message initial
    if not patient_responses:
        initial_case = ""
        for msg in state.get("messages", []):
            if isinstance(msg, dict) and msg.get("role") == "user":
                initial_case = msg.get("content", "")
            elif hasattr(msg, "content"):
                initial_case = msg.content

        # On simule 5 réponses à partir du cas initial
        patient_responses = [
            initial_case if initial_case else "Symptômes non précisés.",
            "Durée non précisée.",
            "Température non précisée.",
            "Pas d'antécédent connu.",
            "Aucun médicament.",
        ]

    print(f"[DiagnosticAgent] {len(patient_responses)} réponses disponibles.")

    # ── Construction du contexte pour Ollama ──
    qa_text = "\n".join([
        f"Q{i+1}: {QUESTIONS[i]}\nR{i+1}: {patient_responses[i]}"
        for i in range(min(len(QUESTIONS), len(patient_responses)))
    ])

    # ── Synthèse clinique via Ollama ──
    print("[DiagnosticAgent] Génération de la synthèse clinique...")
    messages = [
        SystemMessage(content=(
            "Tu es un assistant médical académique. "
            "Tu produis uniquement des orientations cliniques préliminaires. "
            "Tu ne poses jamais de diagnostic définitif. "
            "Réponds toujours en français, en 3-4 phrases maximum."
        )),
        HumanMessage(content=(
            f"Voici les réponses d'un patient :\n\n{qa_text}\n\n"
            "Produis une synthèse clinique préliminaire concise."
        )),
    ]
    response = llm.invoke(messages)
    diagnostic_summary = response.content
    print(f"[DiagnosticAgent] Synthèse : {diagnostic_summary[:60]}...")

    # ── Recommandation intermédiaire ──
    print("[DiagnosticAgent] Génération de la recommandation...")
    interim_care = recommend_interim_care.invoke({
        "diagnostic_summary": diagnostic_summary
    })
    print(f"[DiagnosticAgent] Recommandation : {interim_care[:60]}...")

    print("[DiagnosticAgent] Terminé.")

    return {
        "question_count":     len(QUESTIONS),
        "patient_responses":  patient_responses,
        "diagnostic_summary": diagnostic_summary,
        "interim_care":       interim_care,
    }