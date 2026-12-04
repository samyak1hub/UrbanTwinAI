# Phase 15: Explainable AI and real-world validation

## Validation protocol

Separate software verification, simulation holdout evaluation, and independent real-world validation. Passing CI or a held-out SUMO seed does not establish real-world accuracy.

| Module | Evidence required | Evaluation |
|---|---|---|
| Traffic | Independent timestamped road speeds/counts matched to directed road IDs | MAE, RMSE, macro F1 for documented congestion labels, coverage by road and time |
| Flood | Independent georeferenced inundation observations matched to event rainfall | Spatial overlap and ranking metrics; do not interpret susceptibility as probability or depth |
| Environment | Quality-controlled station observations matched to modeled time and spatial support | Bias, MAE, RMSE, sample coverage; distinguish station from grid |
| Energy | Authorized measured load and generation for a comparable system | MAE, RMSE and energy balance; synthetic system is not utility demand |
| Satellite | Independent reference observations and documented cloud masks and boundaries | Valid pixel coverage and agreement by date and area |
| Emergency | Authorized de-identified exercise records | Route and travel-time comparison; no operational dispatch claims |
| Multi-agent | Documented scenario assumptions and independent evidence of relationships | Reproducibility, evidence traceability and sensitivity; no causal claims from graph edges |

## Explainability

Use the exact deployed traffic model and feature order. Report global feature importance separately from local attribution. If SHAP is supported, document output space, background data, class, baseline and additivity checks. Never present attribution as causation. Use held-out data without leakage. Record model version, dataset provenance, timestamps and limitations.

## Acceptance gates

1. Inventory existing artifacts and establish explicit validation status per module.
2. Implement reproducible traffic explanations and test feature alignment and numerical consistency.
3. Expose evidence-backed recommendation rationale and missing-data limitations.
4. Compare against independent observations only when lawful, compatible data is available; record exclusions and sample counts. Otherwise mark not validated.
5. Present validation scope and metrics in the dashboard, without fabricated scores.
6. Run backend, frontend and production regression checks before merge and verify deployed UI.

No external actions, autonomous infrastructure control or private incident disclosure. Independent datasets are not assumed to exist. Phase 16 remains final deployment and research documentation.
