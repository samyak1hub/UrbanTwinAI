# Flood and mobility scenario coupling

December 3, 2026: dedicated flood dashboard regression at a96ddff passed all three jobs, including production-container API, dry scenario, map and waterway toggle. Container healthy, no OOM or restarts. Run: https://github.com/samyak1hub/UrbanTwinAI/actions/runs/47128502762

New GET /api/v1/flood/mobility joins road IDs from the SUMO replay forecast with terrain susceptibility. Scenario speed = baseline speed × (1 − maximum assumed reduction × index / 100). Default maximum reduction 0.5, adjustable 0–0.9. Missing matches and missing speeds remain unavailable. Zero speed is valid. This is an uncalibrated stress overlay, not a rerun of SUMO, a flood depth model, or a prediction of actual road speed. No closures or safe routes inferred.

Gate: verify full regression including dry identity, wet monotonicity, positive matched coverage and missing data before dashboard integration. No production deployment yet.
