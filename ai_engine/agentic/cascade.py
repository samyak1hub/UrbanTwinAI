"""Dimensionless sensitivity experiment, not a calibrated impact forecast."""
from math import isfinite
from .knowledge_graph import RELATIONSHIPS
from .coordinator import MODULES

def simulate_cascade(origin: str, stress: float, transfer: float = 0.5) -> dict:
    if origin not in MODULES:
        raise ValueError("Unknown origin")
    if not all(isfinite(v) and 0 <= v <= 1 for v in (stress, transfer)):
        raise ValueError("Stress and transfer must be within 0–1")
    scores = {m: 0.0 for m in MODULES}
    scores[origin] = stress
    paths = []
    # Current graph is acyclic; bounded rounds also prevent unbounded traversal.
    for _ in range(len(MODULES)-1):
        previous = scores.copy()
        for source, target, _ in RELATIONSHIPS:
            scores[target] = max(scores[target], previous[source] * transfer)
        if scores == previous:
            break
    for source, target, label in RELATIONSHIPS:
        if scores[source] > 0 and transfer > 0:
            paths.append({"source": source, "target": target, "relationship": label,
                          "transferred_stress": scores[source] * transfer})
    return {"origin": origin, "input_stress": stress, "transfer": transfer,
            "scores": scores, "paths": paths, "real_world_validated": False,
            "limitation": "User-assumed dimensionless stress and uniform transfer; not probability, measured impact or calibrated causal prediction."}
