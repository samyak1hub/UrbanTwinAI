"""Hypothetical dispatch planning, not operational emergency guidance."""
from ai_engine.flood.routing import compare_routes

def compare_dispatch(graph,costs,scores,origins,destination,maximum_reduction=.5):
    origins=list(dict.fromkeys(origins))
    if not 1<=len(origins)<=10:
        raise ValueError("Select one to ten distinct hypothetical origins")
    candidates=[]
    for origin in origins:
        result=compare_routes(graph,costs,scores,origin,destination,maximum_reduction)
        baseline,scenario=result["baseline"],result["scenario"]
        candidates.append({"origin":origin,"baseline":baseline,"scenario":scenario,
                           "status":"reachable" if scenario is not None else "unreachable"})
    def rank(key):
        return [c["origin"] for c in sorted((c for c in candidates if c[key] is not None),
                 key=lambda c:(c[key]["cost_seconds"],c["origin"]))]
    return {"destination":destination,"candidates":candidates,
            "baseline_order":rank("baseline"),"scenario_order":rank("scenario"),
            "real_world_validated":False,
            "mode":"hypothetical_dispatch_comparison",
            "limitations":"User-selected hypothetical origins, passenger-accessible static road costs, no emergency priority, actual vehicle availability, dispatch authority or safe travel guarantee."}
