# UrbanTwinAI

### AI-Powered Urban Digital Twin

UrbanTwinAI is an intelligent urban simulation and
predictive analytics platform designed to support
data-driven city planning and sustainable urban
development.

Nagpur, Maharashtra, India serves as the pilot city.

## Live Demonstration

[Open UrbanTwinAI](https://urbantwinai.onrender.com)

## Project Overview

UrbanTwinAI combines geospatial visualization,
traffic simulation, machine learning and scalable
backend services within a unified digital twin.

The implemented traffic intelligence module
predicts road-level congestion five minutes ahead
using simulated traffic observations.

## Key Features

- Interactive urban road network visualization
- Six configurable traffic scenarios
- Five-minute AI congestion forecasting
- Road-level congestion classification
- Emerging congestion hotspot detection
- Interactive simulation timeline
- Model probability visualization
- Model performance analytics
- Optimized inference and response caching
- REST API integration
- Automated regression testing
- Containerized cloud deployment

## Engineering Highlights (Traffic Module)

| Metric | Result |
|---|---:|
| Consolidated traffic records | 1,247,287 |
| Supervised learning records | 676,479 |
| Replay records | 603,301 |
| Simulation runs | 13 |
| Simulation hours | 50 |
| Traffic scenarios | 6 |
| AI input features | 56 |
| Forecast horizon | 5 minutes |
| Independent simulation test accuracy | 83.86% |
| Independent test Macro F1 | 70.46% |
| Automated regression tests | 53/53 |

## Historical Traffic Performance Benchmarks

Controlled local Docker environment:

- CPU allocation: 1 CPU
- Memory allocation: 512 MiB
- Tested concurrency: 10 workers
- Mixed workload throughput: 35.23 requests/second
- Mixed workload average latency: 275 ms
- Uncached average latency: approximately 791 ms
- Recorded peak memory: 394.43 MiB
- Request success rate: 100% in final validation runs

See the performance report for methodology
and benchmark limitations.

## Technology Stack

| Layer | Technologies |
|---|---|
| Frontend | React, TypeScript, Vite |
| Geospatial visualization | MapLibre |
| Backend | Python, FastAPI |
| Machine learning | LightGBM, scikit-learn |
| Simulation | Eclipse SUMO |
| Data processing | NumPy, Pandas, PyArrow |
| Storage | Apache Parquet |
| Deployment | Docker, Render |
| Testing | pytest, Playwright, GitHub Actions |
| CI | GitHub Actions |

## System Architecture

Urban road network
    -> SUMO traffic simulation
    -> Data preprocessing
    -> Feature engineering
    -> LightGBM model
    -> Optimized inference engine
    -> FastAPI services
    -> Interactive digital twin dashboard

## Quick Start

Clone the repository:

    git clone https://github.com/samyak1hub/UrbanTwinAI.git
    cd UrbanTwinAI

Build the Docker image:

    docker build -t urbantwinai:latest .

Run the application:

    docker run --rm -p 8080:8000 urbantwinai:latest

Open:

http://localhost:8080

## API Documentation

Interactive Swagger documentation:

http://localhost:8080/docs

## Automated Testing

Install development dependencies:

    python -m pip install -r requirements-dev.txt

Execute regression tests:

    python -m pytest -v

The regression suite includes 30 unit tests and
23 API integration tests.

Final remote CI validation:

- 106/106 backend test executions across Python 3.12 and 3.14.
- Four automated Playwright browser test suites.
- 30 responsive layout assertions across five viewport widths.
- Frontend lint, TypeScript and production build validation.
- Docker validation under a 512 MiB memory limit and one CPU.

[View successful GitHub Actions run](https://github.com/samyak1hub/UrbanTwinAI/actions/runs/46909569902)

[View detailed testing evidence](docs/TESTING.md)

[Earlier CI validation run](https://github.com/samyak1hub/UrbanTwinAI/actions/runs/46866168442)

## Technical Documentation

- [Traffic Architecture](docs/TRAFFIC_ARCHITECTURE.md)
- [AI Model Card](docs/TRAFFIC_MODEL_CARD.md)
- [Performance Report](docs/TRAFFIC_PERFORMANCE.md)
- [Frontend Performance](docs/FRONTEND_PERFORMANCE.md)
- [API Reference](docs/TRAFFIC_API.md)
- [External Benchmark Study](docs/TRAFFIC_EXTERNAL_BENCHMARK.md)
- [Automated Testing](docs/TESTING.md)
- [Deployment Guide](docs/DEPLOYMENT.md)
- [Benchmark Evidence](docs/benchmarks/)

## Implemented Modules and Validation Scope

| Module | Status |
|---|---|
| Urban digital twin foundation | Implemented |
| Traffic AI intelligence | Implemented |
| Environmental AI intelligence | Implemented: modeled air quality |
| Flood susceptibility intelligence | Implemented: heuristic scenarios |
| Energy intelligence | Implemented: hypothetical demand and PV balance |
| Satellite intelligence | Implemented: vegetation change analysis |
| Emergency response intelligence | Implemented: simulated incidents and routing |
| Agentic intelligence | Implemented: deterministic research coordinator |

## Cross-module Research

The agentic command centre combines traffic, flood, environmental and energy evidence with explicit provenance and availability. Private emergency records are excluded from the public scenario endpoint. Recommendations are deterministic research experiments, not autonomous actions. Historical replay, modeled air quality and heuristic flood scores are not verified current conditions.

The traffic benchmark and regression counts above describe earlier traffic validation milestones, not the entire expanded system. Phase 13 adds dedicated evidence, API and production integration checks.

## Research and Validation

An external benchmarking study using published
Nagpur traffic measurements has been completed.

The model is trained and evaluated using SUMO
simulated traffic. Real-world forecasting accuracy
has not been established.

Simulation calibration and further external
validation remain future research objectives.

UrbanTwinAI is a research and engineering prototype,
not an operational traffic control system.

## Developer

Samyak Dhawale

AI/ML and software development project.

[GitHub Profile](https://github.com/samyak1hub)
