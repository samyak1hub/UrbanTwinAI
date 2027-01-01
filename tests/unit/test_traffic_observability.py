from concurrent.futures import ThreadPoolExecutor
import sys

import pytest

from ai_engine.traffic import monitoring as m
from ai_engine.traffic.experiment_tracking import track_validation


def frame(speed=15, predicted=1, scenario="day"):
    return dict(status="ready", scenario=scenario, inference_ms=3,
                predictions=[dict(speed_kmh=speed, current_class=1,
                                  predicted_class=predicted, prediction_source="model")])


def test_reference_shift_and_recovery(caplog):
    monitor = m.Monitor()
    for _ in range(m.WINDOW):
        monitor.observe(frame())
        monitor.observe(frame(None, 2, "night"))
    for _ in range(m.WINDOW):
        monitor.observe(frame(90, 3))
    groups = monitor.snapshot()["scenarios"]
    assert groups["night"]["latest"] is None
    assert groups["day"]["latest"]["tv"] == {
        "speed_kmh": 1, "current_class": 0, "predicted_class": 1}
    assert "Traffic drift" in caplog.text
    for _ in range(m.WINDOW):
        monitor.observe(frame())
    assert monitor.snapshot()["scenarios"]["day"]["latest"]["alerts"] == []


def test_concurrent_updates():
    monitor = m.Monitor()
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(monitor.observe, [frame()] * 100))
    group = monitor.snapshot()["scenarios"]["day"]
    assert group["frames"] == 100
    assert group["mean_inference_ms"] == 3
    assert group["latest"]["alerts"] == []


def test_disabled_and_fail_open(monkeypatch):
    response = frame()

    def compute(scenario, minute, road_id=None):
        if minute < 0:
            raise RuntimeError("forecast failed")
        return response

    monkeypatch.setattr(m, "monitor", None)
    assert m.monitored(compute) is compute
    monitor = m.Monitor()
    monkeypatch.setattr(m, "monitor", monitor)
    wrapped = m.monitored(compute)
    assert wrapped("day", 1, "road") is response
    assert not monitor.groups
    monkeypatch.setattr(monitor, "observe", lambda result: 1 / 0)
    assert wrapped("day", 1) is response
    with pytest.raises(RuntimeError):
        wrapped("day", -1)
    assert monitor.errors == 1


def test_missing_mlflow(monkeypatch, caplog):
    monkeypatch.setitem(sys.modules, "mlflow", None)
    monkeypatch.delenv("TRAFFIC_MLFLOW", raising=False)
    track_validation("rf", None, {}, {}, [], 1, 1, None)
    assert "logging skipped" not in caplog.text
    monkeypatch.setenv("TRAFFIC_MLFLOW", "1")
    track_validation("rf", None, {}, {}, [], 1, 1, None)
    assert "logging skipped" in caplog.text


def test_mlflow_local_store(tmp_path, monkeypatch):
    mlflow = pytest.importorskip("mlflow")
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("MLFLOW_TRACKING_URI", f"sqlite:///{tmp_path}/runs.db")
    monkeypatch.setenv("MLFLOW_EXPERIMENT_NAME", "test-traffic")
    monkeypatch.setenv("TRAFFIC_MLFLOW", "1")
    monkeypatch.setenv("TRAFFIC_MLFLOW_MODEL", "1")
    from sklearn.ensemble import RandomForestClassifier
    path = tmp_path / "test.joblib"
    path.write_bytes(b"fixture")
    track_validation("rf", RandomForestClassifier(random_state=42),
                     {"macro_f1": .7}, {"macro_f1": .6}, ["speed"], 9, 3, path)
    client = mlflow.MlflowClient()
    experiment = client.get_experiment_by_name("test-traffic")
    run, = client.search_runs([experiment.experiment_id])
    assert run.info.status == "FINISHED"
    assert run.data.params["random_state"] == "42"
    assert run.data.metrics["macro_f1_gain_pp"] == pytest.approx(10)
    assert {a.path for a in client.list_artifacts(run.info.run_id)} == {
        "validation.json", "test.joblib"}


def test_render_monitoring_defaults(monkeypatch):
    monkeypatch.delenv("TRAFFIC_MONITORING", raising=False)
    monkeypatch.delenv("RENDER_EXTERNAL_HOSTNAME", raising=False)
    assert not m.monitoring_enabled()
    monkeypatch.setenv("RENDER_EXTERNAL_HOSTNAME", "urbantwinai-preview.onrender.com")
    assert not m.monitoring_enabled()
    monkeypatch.setenv("RENDER_EXTERNAL_HOSTNAME", "urbantwinai.onrender.com")
    assert m.monitoring_enabled()
    monkeypatch.setenv("TRAFFIC_MONITORING", "0")
    assert not m.monitoring_enabled()
    monkeypatch.delenv("RENDER_EXTERNAL_HOSTNAME")
    monkeypatch.setenv("TRAFFIC_MONITORING", "1")
    assert m.monitoring_enabled()
