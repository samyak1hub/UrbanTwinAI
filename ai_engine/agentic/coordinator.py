"""Evidence-backed research scenario coordination, without autonomous actions."""
from dataclasses import asdict
from .contracts import Observation

MODULES = ("traffic", "flood", "environment", "energy", "emergency")

def coordinate(observations: list[Observation]) -> dict:
    by_module = {}
    for obs in observations:
        if obs.module not in MODULES or obs.module in by_module:
            raise ValueError("Unexpected or duplicate module")
        by_module[obs.module] = obs
    available = {m: o for m, o in by_module.items() if o.availability == "available"}
    missing = [m for m in MODULES if m not in available]
    experiments = []
    def positive(module, metric, unit):
        o = available.get(module)
        return o is not None and o.metric == metric and o.unit == unit and o.value > 0
    if positive("traffic", "predicted_severe_roads", "roads") and positive("flood", "mean_susceptibility", "index 0-100"):
        experiments.append({"id":"mobility_stress", "evidence":["traffic","flood"],
                            "proposal":"Compare baseline and hypothetical flood-stressed mobility on matched roads.",
                            "limitation":"Aggregate signals do not establish spatial overlap or causal impact."})
    if positive("emergency", "critical_open_scenarios", "scenarios") and "traffic" in available:
        experiments.append({"id":"response_replay", "evidence":["emergency","traffic"],
                            "proposal":"Review simulated response routing under the selected traffic replay.",
                            "limitation":"No dispatch, actual incident verification or safe-route guarantee."})
    if positive("energy", "scenario_deficit", "kWh"):
        experiments.append({"id":"energy_balance", "evidence":["energy"],
                            "proposal":"Compare hypothetical PV capacity and demand profiles.",
                            "limitation":"Not an outage prediction."})
    evidence = []
    for m in MODULES:
        if m in by_module:
            row = asdict(by_module[m])
            row["observed_at"] = row["observed_at"].isoformat() if row["observed_at"] else None
            evidence.append(row)
    return {"mode":"research_simulation", "human_review_required":True,
            "real_world_validated":False, "coverage":{"available":len(available),"expected":len(MODULES)},
            "unavailable_modules":missing,"evidence":evidence,"experiments":experiments,
            "limitations":["No autonomous actions.", "Module evidence may have different spatial and temporal scopes."]}
