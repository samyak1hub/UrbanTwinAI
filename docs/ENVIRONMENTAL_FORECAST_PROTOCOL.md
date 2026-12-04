# Phase 9E: Environmental forecasting protocol

Phase 9D container and browser validation passed: https://github.com/samyak1hub/UrbanTwinAI/actions/runs/47283492346 (commit e0f7977c51934436d02adfccd526d3f4470c79f9).

Before training, acquire legally reusable historical hourly pollutant data with explicit source, grid, units, valid time and retrieval time. Distinguish retrospective modeled concentrations from station observations and archived forecasts. Do not train on overlapping future forecasts as though they were observations.

Initial design: predict PM2.5 and PM10 at 1, 3 and 6 hour horizons. Compare persistence against a lag-only regression baseline. Use chronological train/validation/test partitions with horizon gaps, fit preprocessing on training only, and report MAE/RMSE per horizon, missingness and sample counts. No observed accuracy claims without independent station data. Weather covariates require separate source audit and availability-at-prediction-time checks.

Gate: audit historical coverage and provenance before dataset collection or training. If adequate chronological data is unavailable, retain provider-modeled timeline and mark local forecasting unavailable. No production changes until regression checks pass.
