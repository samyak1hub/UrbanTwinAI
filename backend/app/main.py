from pathlib import Path
from fastapi.staticfiles import StaticFiles
from backend.app.routers.traffic_ai import router as traffic_ai_router
from datetime import datetime, timezone
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="UrbanTwin AI",
    description="AI-powered Smart City Digital Twin Platform",
    version="0.1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=False,
    allow_methods=["GET"],
    allow_headers=["*"],
)


@app.get("/api/v1/info")
def home():
    return {
        "project": "UrbanTwin AI",
        "version": "0.1.0",
        "status": "Operational",
        "message": "Welcome to UrbanTwin AI"
    }


@app.get("/api/v1/health")
def health():
    return {
        "status": "healthy",
        "service": "UrbanTwin AI Backend",
        "timestamp": datetime.now(timezone.utc).isoformat()
    }


@app.get("/api/v1/city")
def city():
    return {
        "name": "Nagpur",
        "state": "Maharashtra",
        "country": "India",
        "latitude": 21.1458,
        "longitude": 79.0882,
        "timezone": "Asia/Kolkata"
    }


@app.get("/api/v1/modules")
def modules():
    return {
        "modules": [
            {"name": "3D Digital Twin", "status": "research prototype"},
            {"name": "Traffic Intelligence", "status": "research prototype"},
            {"name": "Environmental AI", "status": "research prototype"},
            {"name": "Flood Risk Prediction", "status": "research prototype"},
            {"name": "Energy Intelligence", "status": "research prototype"},
            {"name": "Satellite Intelligence", "status": "research prototype"},
            {"name": "Emergency Response", "status": "research prototype"},
            {"name": "Agentic AI", "status": "research prototype"}
        ]
    }


app.include_router(traffic_ai_router)
from backend.app.routers.urban_intelligence import router as urban_intelligence_router
app.include_router(urban_intelligence_router)
from backend.app.routers.flood import router as flood_router
app.include_router(flood_router)
from backend.app.routers.environment import router as environment_router
app.include_router(environment_router)


from backend.app.routers.energy import router as energy_router
app.include_router(energy_router, prefix="/api/v1")

from backend.app.routers.emergency import router as emergency_router
app.include_router(emergency_router)

from backend.app.routers.agentic import router as agentic_router
app.include_router(agentic_router)

# Serve the production React frontend.
FRONTEND_DIST = (
    Path(__file__).resolve().parents[2]
    / "frontend"
    / "dist"
)

if FRONTEND_DIST.is_dir():
    app.mount(
        "/",
        StaticFiles(
            directory=str(FRONTEND_DIST),
            html=True
        ),
        name="frontend"
    )
