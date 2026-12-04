# Historical pollution source audit

Official catalogue: https://ads.atmosphere.copernicus.eu/datasets/cams-global-reanalysis-eac4?tab=overview
EAC4 catalogue lists 2003–2025, global coverage, three-hourly PM2.5 and PM10 in kg/m³, approximately 80 km grid, GRIB or NetCDF. Convert concentrations to μg/m³ by multiplying by 1e9. Start with 2022–2024 (three complete calendar years); expected 8768 timestamps at eight per day, not yet retrieved. Use 3h and 6h horizons, not interpolated 1h labels. Reanalysis is retrospective modeled data, not operational observations; assimilation may use information unavailable at issue time. Evaluation is retrospective only.

Alternative: https://ads.atmosphere.copernicus.eu/datasets/cams-global-atmospheric-composition-forecasts?tab=overview — archived forecast products, 0.4 degree grid, hourly single-level outputs; preserve initialization and lead time, never treat forecasts as observations. Do not transfer EAC4 model to live CAMS grid without separate validation.

Access via ADS requires checking account, licence acceptance and API credentials. No credentials committed. Actual Nagpur grid extraction, completeness, licence acceptance and independent station data remain unverified. No model training until data gate passes.
