from app.state import MedicalState


def supervisor_node(state: MedicalState) -> dict:
    if not state.get("diagnostic_summary"):
        print("[Supervisor] → DiagnosticAgent")
        return {"next": "diagnostic_agent"}

    if not state.get("physician_treatment"):
        print("[Supervisor] → PhysicianReview")
        return {"next": "physician_review"}

    if not state.get("final_report"):
        print("[Supervisor] → ReportAgent")
        return {"next": "report_agent"}

    print("[Supervisor] → FINISH")
    return {"next": "FINISH"}