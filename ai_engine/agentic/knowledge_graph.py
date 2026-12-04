"""Scenario evidence graph; relationships are hypotheses, not causal findings."""
from .coordinator import MODULES

RELATIONSHIPS = (
    ("flood", "traffic", "hypothetical mobility stress"),
    ("traffic", "emergency", "hypothetical response delay"),
    ("traffic", "environment", "potential emissions relationship"),
    ("flood", "energy", "potential infrastructure exposure"),
)

def build_graph(result: dict) -> dict:
    evidence = {row["module"]: row for row in result["evidence"]}
    nodes = [
        {"id": module, "availability": evidence.get(module, {}).get("availability", "missing"),
         "metric": evidence.get(module, {}).get("metric"),
         "value": evidence.get(module, {}).get("value"),
         "unit": evidence.get(module, {}).get("unit"),
         "source": evidence.get(module, {}).get("source")}
        for module in MODULES
    ]
    edges = [
        {"source": source, "target": target, "relationship": label,
         "kind": "research_hypothesis",
         "both_available": all(evidence.get(m, {}).get("availability") == "available"
                               for m in (source, target)),
         "causal_validated": False}
        for source, target, label in RELATIONSHIPS
    ]
    return {"nodes": nodes, "edges": edges,
            "limitation": "Availability does not establish spatial overlap or causation."}
