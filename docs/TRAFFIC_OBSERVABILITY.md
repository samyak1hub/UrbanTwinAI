# Traffic experiment tracking and drift monitoring

MLflow defaults to off everywhere. Monitoring defaults to on only when Render
sets RENDER_EXTERNAL_HOSTNAME to urbantwinai.onrender.com. Set TRAFFIC_MONITORING=0
and restart to disable it there. Other deployments default to off. Enable independently, before starting the process.
The forecast service never imports MLflow or sends observations to a tracking server.

## Track offline training

Use a separate Python 3.12 training environment with the existing processed splits
and traffic_features.json under data/processed/traffic. Run from the repo root.

```sh
python -m pip install -r ai_engine/requirements.txt -r ai_engine/requirements-tracking.txt
export TRAFFIC_MLFLOW=1
export MLFLOW_TRACKING_URI="sqlite:///$PWD/mlflow.db"
python -m ai_engine.traffic.train_models
python -m ai_engine.traffic.advanced_validation
mlflow ui --backend-store-uri "$MLFLOW_TRACKING_URI" --host 127.0.0.1
```

Open http://127.0.0.1:5000 and select UrbanTwinAI-traffic (override with
MLFLOW_EXPERIMENT_NAME). Compare candidate validation runs or individual
leave-one-scenario-out runs. Each completed evaluation logs estimator parameters,
row counts, feature names, validation scores, timing, persistence macro F1 and
the gain in percentage points. These are validation results, separate from
the deployed model's held-out evaluation. Set TRAFFIC_MLFLOW_MODEL=1 to
also upload the candidate joblib files from train_models to a trusted store.
Leave it unset for metrics and validation JSON only. No automatic model promotion.
Logging failures produce warnings and preserve existing local outputs. A remote
tracking server may introduce retry delays during training.

To verify the local store without training data, install pytest in this environment
and run `python -m pytest tests/unit/test_traffic_observability.py`.

## Observe the running traffic model

With the standard backend dependencies:

```sh
TRAFFIC_MONITORING=1 python -m uvicorn backend.app.main:app --port 8000
```

In another terminal, request distinct frames on the local server:

```sh
for minute in $(seq 40 59); do
  curl -fsS "http://localhost:8000/api/v1/traffic/ai/forecast?scenario=morning_rush&minute=$minute" -o /dev/null
done
curl -fsS http://localhost:8000/api/v1/traffic/ai/monitoring
```

The optional public endpoint exposes only aggregates. Each process tracks full
forecast computations by scenario, excluding cache hits, individual road lookups
and empty frames. Mean inference time includes model lock wait and excludes HTTP
and serialization. Fallback rate is per road prediction. Errors count full-frame
exceptions other than ValueError. Counters reset on restart. Use one worker for
a consistent view. Set TRAFFIC_MONITORING=0 and restart to disable the endpoint.

The first 10 computed frames per scenario form a fixed local reference.
Each subsequent non-overlapping batch of 10 frames is compared against it.
The latest field is null until 20 frames. Each road contributes one observation.
Speed uses 10 km/h bins (0 through 10, with 10 covering 100+ and missing
separate). Current and predicted classes use their integer IDs.
For each histogram, total variation is half the sum of absolute differences
between normalized bin frequencies. Scores range from 0 to 1. A score of at
least 0.20 triggers a warning log and a signal in latest.alerts. Inspect the
reference and latest counts, simulation minutes and fallback rate before acting.
The next batch replaces the latest result, including clearing recovered alerts.

This heuristic detects changes in requested simulation frames. Different replay
times or cache eviction can change the sample mix. It does not measure changes
in accuracy, compare against a training population, or establish real-world
drift. Calibrate thresholds on representative replays before paging operators.
For persistent monitoring, collect logs externally. No raw road IDs are retained.

Run `python -m pytest -q` and `TRAFFIC_MONITORING=1 python -m pytest -q`
in separate processes to exercise both startup configurations.
