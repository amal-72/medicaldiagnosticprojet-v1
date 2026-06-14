"""
patient_tools.py — Tool qui gère le dialogue avec le patient

Un "tool" dans LangChain c'est une fonction que le LLM peut décider
d'appeler lui-même. On la décore avec @tool pour que LangChain
la reconnaisse et puisse l'utiliser.
"""

from langchain_core.tools import tool


QUESTIONS = [
    "Quels sont vos symptômes principaux ?",
    "Depuis combien de temps avez-vous ces symptômes ?",
    "Avez-vous de la fièvre ? Si oui, combien de degrés ?",
    "Avez-vous des antécédents médicaux importants ?",
    "Prenez-vous des médicaments actuellement ?",
]


@tool
def ask_patient(question_index: int) -> str:
    """
    Pose une question au patient et retourne sa réponse.
    question_index : numéro de la question (0 à 4)
    """

    if question_index >= len(QUESTIONS):
        return "Toutes les questions ont été posées."

    question = QUESTIONS[question_index]

    # Affiche la question et attend la vraie réponse du patient
    print(f"\n❓ Question {question_index + 1}/5 : {question}")
    reponse = input("   Votre réponse : ")

    return reponse