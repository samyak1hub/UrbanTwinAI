# Energy Intelligence: source feasibility

Status: proposed sources, not yet live validated.

Study location: Nagpur, 21.1458 N, 79.0882 E. Candidate solar/weather source: Open-Meteo forecast API, hourly shortwave_radiation (W/m²), temperature_2m (°C), UTC timestamps. Verify documentation, attribution, licensing, spatial resolution, units, interval semantics and live response before implementation. Candidate historical source: NASA POWER, subject to equivalent checks. Do not equate horizontal irradiance with tilted panel irradiance.

Initial solar scenario: explicitly hypothetical horizontal PV array, user-selected rated capacity, bounded performance ratio, hourly interval energy computed from interval-average irradiance and duration. No rooftop-specific or investment-grade claims. Missing values unavailable, not zero. Validate nighttime, bounds, units and interval integration.

Demand: no verified city utility load dataset currently established. Use normalized synthetic residential/commercial profiles and explicit assumptions; never claim measured Nagpur load, grid capacity, outage risk or actual emissions savings. Seek public utility data separately.

Integration: align timestamps and provenance, keep weather modeled data distinct from historical CAMS replay and SUMO simulation. No causal pollution claims. Use bounded cached requests, source labels and unavailable states. Release only after unit, API, frontend and container regression checks.
