# UrbanTwinAI Deployment Guide

## Technology Stack

- Frontend: React, TypeScript, Vite, MapLibre
- Backend: FastAPI and Python
- Machine learning: scikit-learn Random Forest (`2.0.0-candidate`) for the current API; LightGBM is a prior baseline
- Data storage: Apache Parquet
- Containerization: Docker
- Cloud hosting: Render
- Continuous integration: GitHub Actions

## Repository

https://github.com/samyak1hub/UrbanTwinAI

## Clone the Project

    git clone https://github.com/samyak1hub/UrbanTwinAI.git
    cd UrbanTwinAI

## Docker Deployment

Build the application:

    docker build -t urbantwinai:latest .

Start the container:

    docker run -d --name urbantwinai-demo --memory=512m --cpus=1 -p 8080:8000 urbantwinai:latest

Open the dashboard:

http://localhost:8080

Check service health:

    curl http://localhost:8080/api/v1/health

Inspect container resources:

    docker stats urbantwinai-demo --no-stream

View application logs:

    docker logs urbantwinai-demo

Stop and remove the demo container when finished:

    docker stop urbantwinai-demo
    docker rm urbantwinai-demo

## Production Architecture

The multi-stage Docker build compiles the React
frontend and packages it with the FastAPI backend.

The production container runs as a non-root user.

The application supports configurable PORT values
and includes a Docker health check.

## Render Configuration

- Service type: Web Service
- Runtime: Docker
- Production branch: main
- Dockerfile: ./Dockerfile
- Docker build context: .
- Health check path: /api/v1/health

Public deployment:

https://urbantwinai.onrender.com

## Deployment Verification

After deployment, verify:

- Dashboard loading
- Service health
- Model readiness
- All six traffic scenarios
- Individual road predictions
- Timeline controls
- Forecast visualization
- Congestion hotspots

## Resource Requirements

The optimized engine was benchmarked locally with:

- 1 CPU
- 512 MiB memory
- 10 concurrent workers

These results do not guarantee equivalent cloud
hosting performance.

## Continuous Integration

GitHub Actions runs automated regression tests.

Changes should pass regression testing before
being merged into the production branch.

## Rollback

If a production deployment fails, redeploy the
previous known-good commit through Render.

## Limitations

- Traffic forecasts use simulation replay.
- Real-world forecasting validation is pending.
- Public production load testing is pending.
- Hosting availability depends on the selected plan.
