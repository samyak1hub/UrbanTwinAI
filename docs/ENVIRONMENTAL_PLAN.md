# Phase 9: Environmental intelligence

Baseline: main acdbf87fe3b51459fb8a11c50db4faa6705f602a. GitHub Actions run 47174639649 completed successfully (backend, frontend, Docker/browser). Render reports deployment dep-dc8ramcipgvc739lv6r0 live on that commit, free plan. This verifies deployment status, not a fresh endpoint probe or real-world model accuracy.

## Sequential implementation gates

1. Audit Nagpur coverage and terms for candidate free air-quality and weather sources (Open-Meteo/CAMS modeled products; CPCB station observations where legally and technically accessible). Record coordinates, timestamps, units, spatial resolution, missingness, licensing and attribution. Do not represent modeled grid values as station observations.
2. Implement a bounded, cached environmental API with explicit source and freshness metadata, timeouts, missing-data responses and mocked offline tests. No credentials in repository; no paid service.
3. Add dashboard with source labels, units, timestamps and unavailable states; verify production-container API and browser interactions.
4. Evaluate forecasting only after sufficient chronological data exists; use temporal holdout and persistence baseline. Do not claim local observed accuracy without independent observations.
5. Assess heat and green-cover data coverage before implementation; distinguish satellite surface temperature from air temperature.
6. Integrate cross-module scenarios with explicit hypothetical labels. Preserve Phase 8 limitations: no observed flood prediction or safe-route claims.

## Release gates

Use isolated branches and PRs. New workflows must allow at most two concurrent jobs. Inspect actual CI results and failure logs before advancing; do not duplicate pending runs. Preserve main and free Render production until checks pass. Record source audit, test results, commits and deployment verification. No data source has yet been approved or validated for this phase.
