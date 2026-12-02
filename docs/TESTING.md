# UrbanTwinAI Automated Testing

## Testing Framework

UrbanTwinAI uses pytest for automated unit and
FastAPI integration testing.

## Test Coverage Areas

- Model integrity and metadata
- Traffic scenario predictions
- Prediction probabilities
- Individual road forecasts
- Missing road handling
- Input validation
- Forecast boundaries
- Cache correctness
- Concurrent cache access
- Numerical safety
- API endpoint integration

## Regression Results

| Environment | Passed | Duration |
|---|---:|---:|
| Local regression | 53/53 | 5.99 seconds |
| Local CI simulation | 53/53 | 5.86 seconds |
| Remote GitHub Actions | 53/53 | 3.59 seconds |
| Docker Python 3.14.10 | 53/53 | 10.75 seconds |

Remote failures: 0
Remote errors: 0
Remote skipped tests: 0

## Continuous Integration

Workflow:
.github/workflows/traffic-regression.yml

Verified commit: 914b3c5

Verified branch: phase6-ci-validation

GitHub Actions run:
https://github.com/samyak1hub/UrbanTwinAI/actions/runs/46866168442

## Running Tests

Install development dependencies:

    python -m pip install -r requirements-dev.txt

Run regression tests:

    python -m pytest -v

Generate a machine-readable test report:

    python -m pytest --junitxml=regression-results.xml

## Evidence

Original test reports are available in:

docs/benchmarks/testing/

## Known Limitations

- Python 3.12 regression testing is verified.
- Python 3.14.10 inference regression testing is verified.
- Full model training compatibility is not established.
- Starlette reports a non-blocking httpx deprecation warning.
- GitHub Actions reports a Node.js runtime deprecation warning.
- Local automated Chromium browser testing is established.
- Browser testing is not yet integrated into remote CI.
- Passing regression tests does not establish real-world
  forecasting accuracy.


## Automated Browser Testing

Browser tests are maintained in `tests/browser/`.

Install dependencies:

    cd tests/browser
    npm ci
    npx playwright install chromium

Linux environments may additionally require:

    npx playwright install-deps chromium

Start the application separately on port 8081.

Run all browser tests:

    npm test

Use a different application URL:

    URBANTWINAI_BASE_URL=http://127.0.0.1:8000 npm test

The suite includes smoke, AI interaction, 3D map
and responsive layout tests.

The responsive script fails when horizontal page overflow
or JavaScript errors are detected.

See [Frontend Performance](FRONTEND_PERFORMANCE.md)
for results, evidence and known limitations.
