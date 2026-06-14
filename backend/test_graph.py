import uuid
from dotenv import load_dotenv
from langgraph.checkpoint.memory import MemorySaver
from app.graph import builder

memory = MemorySaver()
graph = builder.compile(
    checkpointer=memory,
    interrupt_before=["physician_review"],
)
load_dotenv()

thread_id = str(uuid.uuid4())
config = {"configurable": {"thread_id": thread_id}}

print("="*60)
print("🏥 DÉMARRAGE DE LA CONSULTATION")
print(f"   thread_id : {thread_id}")
print("="*60)

# ── ÉTAPE 1 : lancement jusqu'à l'interruption médecin ──
print("\n📋 ÉTAPE 1 — Lancement du graphe...")

initial_state = {
    "messages": [{"role": "user", "content": "J'ai de la fièvre depuis 3 jours."}]
}

for step in graph.stream(initial_state, config=config, stream_mode="updates"):
    node_name = list(step.keys())[0]
    print(f"\n  ▶ [{node_name}]")

print("\n⏸️  GRAPHE INTERROMPU — En attente du médecin.")

# ── ÉTAPE 2 : injection du traitement médecin ──
print("\n👨‍⚕️ ÉTAPE 2 — Intervention du médecin...")

graph.update_state(
    config=config,
    values={"physician_treatment": "Paracétamol 1g/6h. Repos 48h. Suivi dans 5 jours."},
    as_node="physician_review",
)

# ── ÉTAPE 3 : reprise du graphe ──
print("\n▶️  ÉTAPE 3 — Reprise...")

for step in graph.stream(None, config=config, stream_mode="updates"):
    node_name = list(step.keys())[0]
    print(f"\n  ▶ [{node_name}]")

# ── ÉTAPE 4 : affichage du rapport ──
print("\n" + "="*60)
print("📄 RAPPORT FINAL")
print("="*60)
final_state = graph.get_state(config=config)
print(final_state.values.get("final_report", "Rapport non trouvé."))
print("\n✅ TEST TERMINÉ")