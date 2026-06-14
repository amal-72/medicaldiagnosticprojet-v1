"""
care_tools.py — Tool qui génère la recommandation intermédiaire

Ce tool prend la synthèse clinique et demande à Ollama
de produire une recommandation prudente et générale.
"""

import os
from langchain_core.tools import tool
from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage, SystemMessage
from dotenv import load_dotenv

load_dotenv()

llm = ChatOllama(model=os.getenv("OLLAMA_MODEL", "llama3.1"))


@tool
def recommend_interim_care(diagnostic_summary: str) -> str:
    """
    Génère une recommandation intermédiaire prudente
    à partir de la synthèse clinique.
    """

    messages = [
        SystemMessage(content=(
            "Tu es un assistant médical académique. "
            "Tu proposes uniquement des recommandations générales et prudentes. "
            "Jamais de prescription médicamenteuse. "
            "Réponds en français, en 3-4 phrases maximum."
        )),
        HumanMessage(content=(
            f"Sur la base de cette synthèse clinique :\n{diagnostic_summary}\n\n"
            "Propose une recommandation intermédiaire prudente : "
            "repos, hydratation, surveillance, quand consulter en urgence."
        )),
    ]

    response = llm.invoke(messages)
    return response.content