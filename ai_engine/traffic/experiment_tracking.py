"""Optional MLflow logging for completed traffic validation experiments."""
import logging
import os

logger = logging.getLogger(__name__)


def track_validation(name, model, metrics, baseline, features, train_rows, val_rows, path):
    if os.getenv("TRAFFIC_MLFLOW") != "1":
        return
    try:
        from mlflow import MlflowClient
        from mlflow.entities import Param

        client = MlflowClient()
        experiment = os.getenv("MLFLOW_EXPERIMENT_NAME") or "UrbanTwinAI-traffic"
        existing = client.get_experiment_by_name(experiment)
        eid = existing.experiment_id if existing else client.create_experiment(experiment)
        run = client.create_run(eid, run_name=name, tags={"split": "validation"})
        rid = run.info.run_id
        try:
            params = dict(model.get_params(deep=False), algorithm=name,
                          train_rows=train_rows, validation_rows=val_rows,
                          feature_count=len(features), sample_weight="balanced")
            client.log_batch(rid, params=[Param(k, str(v)) for k, v in params.items()])
            for key, value in metrics.items():
                client.log_metric(rid, key, float(value))
            client.log_metric(rid, "persistence_macro_f1", baseline["macro_f1"])
            client.log_metric(rid, "macro_f1_gain_pp",
                              100 * (metrics["macro_f1"] - baseline["macro_f1"]))
            client.log_dict(rid, {"features": list(features), "persistence": baseline,
                                  "validation": metrics}, "validation.json")
            if path is not None and os.getenv("TRAFFIC_MLFLOW_MODEL") == "1":
                client.log_artifact(rid, str(path))
        except Exception:
            client.set_terminated(rid, status="FAILED")
            raise
        client.set_terminated(rid)
        logger.info("MLflow run %s for %s", rid, name)
    except Exception as exc:
        logger.warning("MLflow logging skipped for %s (%s)", name, type(exc).__name__)
