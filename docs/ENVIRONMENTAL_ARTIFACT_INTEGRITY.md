# Environmental artifact integrity

SHA-256 hashes measured directly from workspace files:

| Artifact | SHA-256 |
|---|---|
| nagpur_cams_2022_2024.csv | 9e1bfa6aedae9b796e9f414af245954a2ccbb74f76d789c11529ffcc7bc95cec |
| environment_models.zip | 3c8cd5182f0d9f34d4c78a1b05a1bf02896bbe36a8f013c9562219e8785c00cc |
| pm10_ug_m3_3h.joblib | 20bb1436526b00648ae2d5af02ecdb8d3dfd65ba3cbca0eab8c0e8929de4d320 |
| pm10_ug_m3_6h.joblib | 2b7b1c266d90b1a040c021297047915c847729e855dd21b4068bfcf9bfb3ed84 |
| pm2_5_ug_m3_3h.joblib | a25ed0ecacc712f16fa8caddff14842f5a14370daeee9326763fc51d93d6da0e |
| pm2_5_ug_m3_6h.joblib | 01bd229c8011df17c513c7fa9f9d9bdcfc846456f7b75d0886747d77c950006a |

Hashes establish file identity, not scientific validity. The CSV and ZIP are distinct artifacts. This audit did not independently reproduce model metrics or verify the raw-to-processed transformation. The artifacts are workspace files, not bundled production models. Historical replay examples require provenance verification before release; no live pollution forecasting or real-world accuracy claim is supported.

## Independent reproduction

Workspace SHA-256 checks matched all six hashes above. The original NetCDF contains 8768 timestamps and a 3x3 grid; the selected grid point (21 N, 78.75 E) concentrations match the processed CSV within 0.000015 micrograms/m3. Saved models loaded with scikit-learn 1.8.0. Recomputed July–December 2024 MAE/RMSE: PM2.5 3h 7.603485/10.936688; PM2.5 6h 11.673458/15.652344; PM10 3h 10.505829/15.325563; PM10 6h 16.411219/22.040628. These are retrospective modeled-data results, not independent station validation. Replay API examples still require direct comparison against model outputs.

## Replay verification

All seven dates in the router REPLAY mapping were independently recomputed using the workspace CSV and four saved joblib models with scikit-learn 1.8.0. All 84 values (28 predictions, 28 reanalysis references, 28 persistence values) matched the router values to four decimal places. This verifies the precomputed examples, not operational forecast skill.
