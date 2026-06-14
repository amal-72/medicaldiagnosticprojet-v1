from app.state import MedicalState


def physician_review_node(state: MedicalState) -> dict:
    physician_treatment = state.get("physician_treatment")

    if not physician_treatment:
        # Simulation Phase 1 uniquement
        print("[PhysicianReview] Simulation traitement médecin.")
        physician_treatment = (
            "Paracétamol 1g toutes les 6h si fièvre > 38.5°C. "
            "Repos 48h. Consultation de suivi dans 5 jours."
        )
    else:
        print("[PhysicianReview] Traitement médecin reçu.")

    return {"physician_treatment": physician_treatment}