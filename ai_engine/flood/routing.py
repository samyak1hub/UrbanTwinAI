"""Experimental route comparison, not safe travel guidance."""
import heapq
import math
import xml.etree.ElementTree as ET

def load_graph(path):
    root = ET.parse(path).getroot()
    costs = {}
    for edge in root.findall("edge"):
        if edge.get("function") == "internal" or edge.get("id","").startswith(":"):
            continue
        lanes = [lane for lane in edge.findall("lane") if ("passenger" in lane.get("allow","passenger").split() or "all" in lane.get("allow","").split()) and not {"passenger","all"}.intersection(lane.get("disallow","").split())]
        if lanes:
            costs[edge.attrib["id"]] = min(float(l.attrib["length"])/float(l.attrib["speed"]) for l in lanes if float(l.attrib["speed"])>0)
    graph = {k:set() for k in costs}
    for c in root.findall("connection"):
        a,b=c.get("from"),c.get("to")
        if a in graph and b in graph:
            graph[a].add(b)
    return graph,costs

def shortest_path(graph,costs,start,end):
    if start not in costs or end not in costs:
        raise ValueError("Unknown route endpoint")
    if any(not math.isfinite(v) or v<0 for v in costs.values()):
        raise ValueError("Invalid travel cost")
    queue=[(costs[start],start)]
    best={start:costs[start]}
    parent={}
    while queue:
        cost,node=heapq.heappop(queue)
        if cost!=best[node]:
            continue
        if node==end:
            route=[end]
            while route[-1]!=start:
                route.append(parent[route[-1]])
            return {"edges":route[::-1],"cost_seconds":cost}
        for nxt in sorted(graph.get(node,())):
            if nxt not in costs:
                continue
            candidate=cost+costs[nxt]
            if candidate<best.get(nxt,math.inf):
                best[nxt]=candidate
                parent[nxt]=node
                heapq.heappush(queue,(candidate,nxt))
    return None

def compare_routes(graph,costs,scores,start,end,maximum_reduction=.5):
    if not math.isfinite(maximum_reduction) or not 0<=maximum_reduction<=.9:
        raise ValueError("Invalid reduction")
    adjusted={}
    for k,v in costs.items():
        score=scores.get(k)
        if score is not None and math.isfinite(score) and 0<=score<=100:
            adjusted[k]=v/(1-maximum_reduction*score/100)
    # Compare only roads with available indicators in both scenarios.
    baseline={k:costs[k] for k in adjusted}
    return {"baseline":shortest_path(graph,baseline,start,end),
            "scenario":shortest_path(graph,adjusted,start,end),
            "excluded_unknown_edges":len(costs)-len(adjusted),
            "real_world_validated":False,
            "limitations":"Static reference travel costs; no traffic redistribution or safety guarantee."}
