"""Research-only evidence contracts. No operational control."""
from dataclasses import dataclass
from datetime import datetime
from math import isfinite
from typing import Literal

SourceKind = Literal["simulation", "modeled", "heuristic", "mapped"]
Availability = Literal["available", "missing", "stale"]

@dataclass(frozen=True)
class Observation:
    module: str
    metric: str
    value: float | None
    unit: str
    source: str
    source_kind: SourceKind
    observed_at: datetime | None
    spatial_scope: str
    availability: Availability
    limitations: tuple[str, ...] = ()

    def __post_init__(self):
        if not all(s.strip() for s in (self.module, self.metric, self.unit, self.source, self.spatial_scope)):
            raise ValueError("Evidence metadata is required")
        if self.source_kind not in ("simulation", "modeled", "heuristic", "mapped"):
            raise ValueError("Unknown source kind")
        if self.availability not in ("available", "missing", "stale"):
            raise ValueError("Unknown availability")
        if self.observed_at is not None and self.observed_at.utcoffset() is None:
            raise ValueError("Timestamp must be timezone-aware")
        if self.value is not None and (isinstance(self.value, bool) or not isfinite(self.value)):
            raise ValueError("Value must be finite")
        if self.availability == "missing" and self.value is not None:
            raise ValueError("Missing observations cannot contain values")
        if self.availability != "missing" and (self.value is None or self.observed_at is None):
            raise ValueError("Available or stale evidence requires value and timestamp")
