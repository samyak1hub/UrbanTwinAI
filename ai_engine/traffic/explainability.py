"""Global model importance; not local attribution or causal evidence."""
import math


def rank_importance(features, weights):
    names = list(features)
    values = [float(w) for w in weights]
    if not names or len(names) != len(values) or len(set(names)) != len(names):
        raise ValueError('Invalid feature alignment')
    if any(not math.isfinite(w) or w < 0 for w in values):
        raise ValueError('Invalid importance weights')
    total = math.fsum(values)
    if total <= 0 or not math.isfinite(total):
        raise ValueError('Importance weights must have positive finite sum')
    return sorted(({'feature': n, 'importance': w / total} for n, w in zip(names, values)), key=lambda row: (-row['importance'], row['feature']))


def global_importance():
    from .inference import load_model, PREDICTION_LOCK
    model, features, manifest = load_model()
    with PREDICTION_LOCK:
        if manifest.get('model_file') == 'random_forest.joblib':
            weights = model.feature_importances_
            method = 'mean_decrease_impurity'
        else:
            weights = model.feature_importance(importance_type='gain')
            method = 'split_gain'
    return {'model': manifest['model_name'], 'version': manifest['model_version'], 'model_sha256': manifest['sha256'], 'method': method, 'scope': 'global', 'features': rank_importance(features, weights), 'real_world_validated': False, 'limitations': ['Training-derived importance, not held-out permutation importance.', 'Correlated features can share or distort importance.', 'Not local SHAP attribution or causal evidence.', 'SUMO simulation model; not independently validated against real traffic.']}
