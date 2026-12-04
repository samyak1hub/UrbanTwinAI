# Environmental source audit (documentation gate)

Target: Nagpur, 21.1458 N, 79.0882 E. Reviewed 2026-12-04.

Open-Meteo air quality: https://open-meteo.com/en/docs/air-quality-api
CAMS global domain covers India in principle; native grid approximately 0.4 degrees (45 km), native temporal resolution 3 hours, updated every 12 hours. Hourly API values are modeled, not station observations. Candidate fields pm2_5, pm10, carbon_monoxide, nitrogen_dioxide, sulphur_dioxide, ozone (micrograms/m3). Do not label US or European AQI as Indian CPCB AQI.

Terms: https://open-meteo.com/en/pricing and https://creativecommons.org/licenses/by/4.0/ . Free hosted API is non-commercial, up to 10,000 calls/day, no uptime guarantee. Attribute Open-Meteo and CAMS and identify transformations. No paid subscription authorized.

Pending empirical gate: request Nagpur coordinates with domains=cams_global, timezone=GMT, hourly fields above, forecast_days=1; verify HTTP status, returned coordinates, units, ordered timestamps, missingness and finite nonnegative concentrations. Record actual retrieval timestamp and distinguish forecast valid time from model initialization time. Weather provider and CPCB station access remain pending separate audit. Do not infer neighborhood gradients or observed local accuracy from coarse modeled values. No live payload was verified in this documentation review.
