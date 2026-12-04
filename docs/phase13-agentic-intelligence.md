# Phase 13: Agentic and cross-module intelligence

## Scope
Research-only decision support. No autonomous dispatch, infrastructure control, or claims of validated predictions.

## Implementation sequence
1. Typed observations with provenance, timestamps, units, availability and spatial scope.
2. Read-only adapters for traffic, flood, environment, energy and emergency modules.
3. Deterministic scenario coordinator with explicit evidence and missing-data handling.
4. Cross-module scenario dashboard and explainable recommendations for simulation experiments.
5. Optional language-model interface restricted to evidence-backed summaries; no fabricated observations or external actions.
6. Regression, missing-data, stale-data, integration and production tests.

## Acceptance gates
Unknown data must remain unknown. Distinguish simulated traffic, modeled air quality and heuristic flood susceptibility. Never treat these as verified real-time conditions. Report coverage and limitations. Human review is required before any real-world action. No secrets in frontend bundles.
