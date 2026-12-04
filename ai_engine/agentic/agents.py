"""Deterministic specialist agents; no external actions or LLM claims."""
from dataclasses import dataclass
from .contracts import Observation
from .knowledge_graph import build_graph
from .coordinator import MODULES, coordinate

@dataclass(frozen=True)
class EvidenceMessage:
    sender: str
    recipient: str
    observation: Observation

@dataclass(frozen=True)
class SpecialistAgent:
    module: str

    def publish(self, observation: Observation) -> EvidenceMessage:
        if observation.module != self.module:
            raise ValueError("Evidence belongs to another specialist")
        return EvidenceMessage(self.module, "coordinator", observation)

def run_agents(observations: list[Observation]) -> dict:
    agents = {module: SpecialistAgent(module) for module in MODULES}
    messages = []
    for observation in observations:
        if observation.module not in agents:
            raise ValueError("Unknown specialist")
        messages.append(agents[observation.module].publish(observation))
    result = coordinate([message.observation for message in messages])
    result["agent_trace"] = [
        {"sender": message.sender, "recipient": message.recipient,
         "metric": message.observation.metric,
         "availability": message.observation.availability}
        for message in messages
    ]
    result["agent_mode"] = "deterministic_evidence_exchange"
    result["knowledge_graph"] = build_graph(result)
    return result
