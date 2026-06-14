"""
app.py — Frontend Streamlit du système médical

4 écrans :
1. Saisie du cas patient
2. Synthèse clinique + recommandation
3. Médecin saisit son traitement
4. Rapport final
"""

import streamlit as st
import requests

API_URL = "http://localhost:8000"

# ── Configuration de la page ─────────────────────────────────────────────────
st.set_page_config(
    page_title="Système de Diagnostic Médical",
    page_icon="🏥",
    layout="centered"
)

st.title("🏥 Système de Diagnostic Médical")
st.caption("Projet académique — Pr. Mohamed YOUSSFI | Ce système ne remplace pas une consultation médicale.")

# ── Gestion de l'état Streamlit ──────────────────────────────────────────────
# st.session_state = mémoire de Streamlit entre les interactions
# Sans ça, chaque clic recharge la page et perd les données
if "screen" not in st.session_state:
    st.session_state.screen = 1          # écran actuel (1 à 4)
if "thread_id" not in st.session_state:
    st.session_state.thread_id = None    # ID de la consultation
if "diagnostic_summary" not in st.session_state:
    st.session_state.diagnostic_summary = ""
if "interim_care" not in st.session_state:
    st.session_state.interim_care = ""
if "final_report" not in st.session_state:
    st.session_state.final_report = ""


# ════════════════════════════════════════════════════════════════════════════
# ÉCRAN 1 — Saisie du cas patient
# ════════════════════════════════════════════════════════════════════════════
if st.session_state.screen == 1:

    st.header("📋 Écran 1 — Saisie du cas patient")
    st.write("Décrivez votre cas et répondez aux 5 questions.")

    initial_message = st.text_area(
        "Décrivez votre problème de santé principal :",
        placeholder="Ex: J'ai de la fièvre depuis 3 jours...",
        height=100
    )

    st.subheader("Questions médicales")

    q1 = st.text_input("1. Quels sont vos symptômes principaux ?")
    q2 = st.text_input("2. Depuis combien de temps avez-vous ces symptômes ?")
    q3 = st.text_input("3. Avez-vous de la fièvre ? Si oui, combien de degrés ?")
    q4 = st.text_input("4. Avez-vous des antécédents médicaux importants ?")
    q5 = st.text_input("5. Prenez-vous des médicaments actuellement ?")

    if st.button("🚀 Démarrer la consultation", type="primary"):
        if not initial_message or not q1 or not q2 or not q3 or not q4 or not q5:
            st.error("Veuillez remplir tous les champs.")
        else:
            with st.spinner("Analyse en cours... (30-60 secondes)"):
                try:
                    response = requests.post(
                        f"{API_URL}/consultation/start",
                        json={
                            "initial_message": initial_message,
                            "patient_responses": [q1, q2, q3, q4, q5]
                        },
                        timeout=120
                    )
                    data = response.json()

                    # Sauvegarde dans session_state
                    st.session_state.thread_id = data["thread_id"]
                    st.session_state.diagnostic_summary = data["diagnostic_summary"]
                    st.session_state.interim_care = data["interim_care"]
                    st.session_state.screen = 2
                    st.rerun()

                except Exception as e:
                    st.error(f"Erreur : {e}")


# ════════════════════════════════════════════════════════════════════════════
# ÉCRAN 2 — Synthèse clinique + recommandation
# ════════════════════════════════════════════════════════════════════════════
elif st.session_state.screen == 2:

    st.header("🩺 Écran 2 — Synthèse clinique préliminaire")

    st.info(f"**Consultation ID :** {st.session_state.thread_id}")

    st.subheader("📋 Synthèse clinique")
    st.write(st.session_state.diagnostic_summary)

    st.subheader("💊 Recommandation intermédiaire")
    st.write(st.session_state.interim_care)

    st.warning("⏳ En attente de la validation du médecin traitant...")

    if st.button("➡️ Passer à la revue médecin", type="primary"):
        st.session_state.screen = 3
        st.rerun()


# ════════════════════════════════════════════════════════════════════════════
# ÉCRAN 3 — Revue du médecin
# ════════════════════════════════════════════════════════════════════════════
elif st.session_state.screen == 3:

    st.header("👨‍⚕️ Écran 3 — Revue du médecin traitant")

    st.subheader("Synthèse reçue")
    st.write(st.session_state.diagnostic_summary)

    st.subheader("Recommandation intermédiaire")
    st.write(st.session_state.interim_care)

    st.divider()

    st.subheader("✍️ Votre traitement / conduite à tenir")
    physician_treatment = st.text_area(
        "Saisissez votre traitement :",
        placeholder="Ex: Paracétamol 1g toutes les 6h. Repos 48h...",
        height=150
    )

    if st.button("✅ Valider et générer le rapport", type="primary"):
        if not physician_treatment:
            st.error("Veuillez saisir un traitement.")
        else:
            with st.spinner("Génération du rapport final... (30-60 secondes)"):
                try:
                    response = requests.post(
                        f"{API_URL}/consultation/{st.session_state.thread_id}/resume",
                        json={"physician_treatment": physician_treatment},
                        timeout=120
                    )
                    data = response.json()
                    st.session_state.final_report = data["final_report"]
                    st.session_state.screen = 4
                    st.rerun()

                except Exception as e:
                    st.error(f"Erreur : {e}")


# ════════════════════════════════════════════════════════════════════════════
# ÉCRAN 4 — Rapport final
# ════════════════════════════════════════════════════════════════════════════
elif st.session_state.screen == 4:

    st.header("📄 Écran 4 — Rapport final")

    st.success("✅ Consultation terminée !")

    st.subheader("Rapport de consultation")
    st.markdown(st.session_state.final_report)

    st.error("⚠️ Ce système ne remplace pas une consultation médicale.")

    st.divider()

    if st.button("🔄 Nouvelle consultation"):
        # Réinitialise tout
        st.session_state.screen = 1
        st.session_state.thread_id = None
        st.session_state.diagnostic_summary = ""
        st.session_state.interim_care = ""
        st.session_state.final_report = ""
        st.rerun()