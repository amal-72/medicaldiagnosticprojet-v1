import os
from datetime import datetime
from dotenv import load_dotenv
from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage, SystemMessage
from app.state import MedicalState

load_dotenv()

llm = ChatOllama(model=os.getenv("OLLAMA_MODEL", "llama3.1"))


def report_agent_node(state: MedicalState) -> dict:
    print("[ReportAgent] Génération du rapport...")

    timestamp           = datetime.now().strftime("%d/%m/%Y à %H:%M")
    diagnostic_summary  = state.get("diagnostic_summary",  "")
    interim_care        = state.get("interim_care",        "")
    physician_treatment = state.get("physician_treatment", "")
    question_count      = state.get("question_count",      0)

    messages = [
        SystemMessage(content=(
            "Tu es un assistant médical académique. "
            "Tu génères des rapports cliniques préliminaires structurés. "
            "Réponds uniquement en français."
        )),
        HumanMessage(content=(
            f"Génère un rapport final structuré à partir de ces informations :\n\n"
            f"Synthèse clinique ({question_count} questions) :\n{diagnostic_summary}\n\n"
            f"Recommandation intermédiaire :\n{interim_care}\n\n"
            f"Traitement médecin :\n{physician_treatment}\n\n"
            f"Le rapport doit avoir 3 sections claires et se terminer par : "
            f"'Ce système ne remplace pas une consultation médicale.'"
        )),
    ]

    print("[ReportAgent] Appel LLM...")
    response = llm.invoke(messages)

    final_report = f"""
RAPPORT DE CONSULTATION — {timestamp}
{"="*60}
{response.content}
{"="*60}
⚠️ Ce système ne remplace pas une consultation médicale.
""".strip()

    print("[ReportAgent] Rapport généré.")
    return {"final_report": final_report}