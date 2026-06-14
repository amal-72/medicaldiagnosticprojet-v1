"""
mcp_client.py — Client MCP pour les agents

Ce client permet aux agents de communiquer avec le serveur MCP.
Il expose une fonction get_medical_info utilisable comme tool LangChain.
"""

import requests
from langchain_core.tools import tool

MCP_SERVER_URL = "http://localhost:8001"


@tool
def get_medical_info(symptom: str) -> str:
    """
    Appelle le serveur MCP pour obtenir des informations
    médicales générales sur un symptôme.

    Utilisé par le DiagnosticAgent pour enrichir son analyse.
    """
    try:
        response = requests.post(
            f"{MCP_SERVER_URL}/tools/get_medical_info",
            json={"symptom": symptom},
            timeout=10
        )
        data = response.json()

        return (
            f"Symptôme : {data['symptom']}\n"
            f"Description : {data['description']}\n"
            f"Causes communes : {', '.join(data['causes_communes'])}\n"
            f"Signes d'alarme : {', '.join(data['signes_alarme'])}\n"
            f"Soins généraux : {', '.join(data['soins_generaux'])}\n"
            f"⚠️ {data['disclaimer']}"
        )
    except Exception as e:
        return f"MCP non disponible : {e}"