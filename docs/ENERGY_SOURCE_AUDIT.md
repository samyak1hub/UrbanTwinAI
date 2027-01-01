# Energy Intelligence: source feasibility

Status: proposed sources, not yet live validated.

Study location: Nagpur, 21.1458 N, 79.0882 E. Candidate solar/weather source: Open-Meteo forecast API, hourly shortwave_radiation (W/m²), temperature_2m (°C), UTC timestamps. Verify documentation, attribution, licensing, spatial resolution, units, interval semantics and live response before implementation. Candidate historical source: NASA POWER, subject to equivalent checks. Do not equate horizontal irradiance with tilted panel irradiance.

Initial solar scenario: explicitly hypothetical horizontal PV array, user-selected rated capacity, bounded performance ratio, hourly interval energy computed from interval-average irradiance and duration. No rooftop-specific or investment-grade claims. Missing values unavailable, not zero. Validate nighttime, bounds, units and interval integration.

Demand: no verified city utility load dataset currently established. Use normalized synthetic residential/commercial profiles and explicit assumptions; never claim measured Nagpur load, grid capacity, outage risk or actual emissions savings. Seek public utility data separately.

Integration: align timestamps and provenance, keep weather modeled data distinct from historical CAMS replay and SUMO simulation. No causal pollution claims. Use bounded cached requests, source labels and unavailable states. Release only after unit, API, frontend and container regression checks.

## Verification (2026-12-04)
Official terms: https://open-meteo.com/en/terms . Free hosted API is non-commercial only, under 10,000 calls/day, 5,000/hour and 600/minute; shared Render IPs may be limited earlier. Data attribution under CC BY 4.0: https://creativecommons.org/licenses/by/4.0/ . Intended deployment is a non-commercial educational research demo, not a commercial service. No paid plan authorized.
Source audit run https://github.com/samyak1hub/UrbanTwinAI/actions/runs/47296710542 succeeded: 24 hourly timestamps, 48 valid weather values, radiation 0–701 W/m², grid 21.124779, 79.11585. Radiation is a preceding-hour mean; temperature is sampled at interval end. Synthetic demand is not measured utility load.

## Live forecast grid

The energy service accepts a model grid point up to 0.5° from the requested city on each axis, taking the shorter longitude distance across ±180°. This check allows for a nearby grid cell and cannot establish street-level accuracy. A rejected response leaves the last valid forecast in the cache.
