# UrbanTwinAI Frontend Performance

## Optimization Strategy

- Route-independent component code splitting.
- Viewport-triggered deferred component rendering.
- On-demand 3D digital twin loading.
- Deferred MapLibre initialization.
- Debounced AI forecasting requests.
- Cancellation of obsolete forecast requests.

## Production Bundle Results

| Metric | Before | After | Reduction |
|---|---:|---:|---:|
| Entry JavaScript | 820.05 kB | 393.96 kB | 51.96% |
| Gzipped entry JavaScript | 241.67 kB | 121.04 kB | 49.92% |

These measurements describe the entry bundle, not
the complete application or total network transfer.

## Browser Validation

Environment:

- Playwright 1.65.2
- Headless Chromium
- Docker image urbantwinai:1.7
- Container memory limit: 512 MiB
- Container CPU limit: 1 CPU

Validated functionality:

- Dashboard initialization
- Analytics and traffic navigation
- Mobility Command Centre
- AI scenario switching
- Simulation timeline updates
- Five-minute forecasting horizon
- Forecast display controls
- Hotspot selection
- Road forecast inspector
- 2D and 3D map switching
- Camera control interactions
- Building visibility controls
- Building height filter
- 3D canvas cleanup

## Responsive Validation

| Viewport | Horizontal page overflow | JavaScript errors |
|---|---|---:|
| 1440 px | None detected | 0 |
| 1024 px | None detected | 0 |
| 768 px | None detected | 0 |
| 390 px | None detected | 0 |
| 320 px | None detected | 0 |

Six application sections were measured at each viewport.

## Container Resource Snapshots

| Stage | Memory |
|---|---:|
| Initial startup | 98.15 MiB |
| Browser smoke test | 146.2 MiB |
| AI interaction test | 157.2 MiB |
| 3D and responsive tests | 160.5 MiB |

Final container health: healthy.

Final memory utilization: 31.35%.

OOM killed: false.

Container restarts: 0.

## Screenshot Evidence

- [Dashboard](benchmarks/frontend/01-dashboard.png)
- [AI interaction](benchmarks/frontend/03-ai-interaction.png)
- [3D digital twin](benchmarks/frontend/04-city-3d.png)
- [Mobile viewport](benchmarks/frontend/responsive-390.png)

## Limitations

- Recharts loaded during initial desktop rendering.
- MapLibre and the 3D component were loaded on demand.
- Ten external OpenStreetMap tile requests were aborted
  during smoke testing; their cause was not established.
- Entry bundle reduction does not establish equivalent
  page-load or network-transfer improvements.
- Memory values are snapshots, not peak measurements.
- Responsive measurements do not establish complete
  visual correctness or accessibility.
- Camera controls were exercised without independently
  measuring the resulting camera coordinates.
- Building search and selection require further testing.
- Screenshot evidence has not been independently
  visually reviewed.
- Forecasts remain simulation-based research outputs.
