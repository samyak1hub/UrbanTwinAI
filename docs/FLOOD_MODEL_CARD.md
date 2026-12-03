# Experimental flood intelligence

Status as of 2026-12-03: development branch, not deployed.

## Data and methods
Central Nagpur pilot: 2,811 road segments, 2,810 available terrain indicator records, one unavailable geometry. Copernicus GLO-30 DSM (30 m metric resampling) and 116 OpenStreetMap waterway segments. Priority-flood geometric depression and conditioned contributing area are terrain indicators, not hydraulic depth or observed inundation. The limited raster extent does not represent a complete watershed.

Uniform rainfall balance subtracts effective drainage from runoff, bounded at zero. Terrain index weights are depression 0.40, contributing area 0.35, waterway proximity 0.25. Normalization scales are 2 m geometric fill, log-scaled contributing area (900 m² cells, 1000-cell reference), 250 m proximity. Scenario forcing is 1-exp(-residual_mm/100). All scales and weights are uncalibrated research assumptions.

## Evidence
- Rainfall and indicator persistence: run 47121694605, passed.
- Initial susceptibility: run 47122004402, passed.
- Sensitivity: run 47122204117, passed. Top-decile agreement across alternative weights 70.46–92.17%; smooth forcing adopted to avoid abrupt saturation.
- Revised index: run 47122464816, passed.
- API integration: run 47124089916, all three jobs passed.
- Dashboard baseline regression: run 47125968790, all three jobs passed. Dedicated flood browser coverage added subsequently; results pending.

## Limitations
No observed flood labels, calibrated probability, hydraulic routing, bridge clearance, surveyed drainage capacity or safe-travel validation. Color bands are exploratory index ranges only. Future traffic disruption and routing must be explicitly hypothetical and must not imply actual closures or safe routes.

## Next gate
Dedicated production-container flood API and dashboard interaction tests, then hypothetical traffic coupling. Preserve existing production until all checks pass.
