"""Vegetation index from calibrated surface reflectance."""
import numpy as np

def calculate_ndvi(red, nir, scl):
    red = np.asarray(red, dtype=np.float64)
    nir = np.asarray(nir, dtype=np.float64)
    scl = np.asarray(scl)
    if red.shape != nir.shape or red.shape != scl.shape or red.ndim != 2:
        raise ValueError("Expected aligned two-dimensional raster arrays")
    denominator = nir + red
    # Retain vegetation, bare surfaces and water; exclude shadows, clouds,
    # snow, saturated, unclassified and missing pixels.
    valid = (np.isin(scl, [4, 5, 6]) & np.isfinite(red)
             & np.isfinite(nir) & (red >= 0) & (nir >= 0)
             & (denominator > 0))
    result = np.full(red.shape, np.nan)
    np.divide(nir - red, denominator, out=result, where=valid)
    return result

def summarize_ndvi(values):
    values = np.asarray(values, dtype=np.float64)
    valid = values[np.isfinite(values)]
    if not valid.size:
        raise ValueError("No valid vegetation index pixels")
    if np.any(np.abs(valid) > 1):
        raise ValueError("NDVI outside physical range")
    return {
        "valid_pixels": int(valid.size),
        "total_pixels": int(values.size),
        "valid_fraction": float(valid.size / values.size),
        "mean_ndvi": float(valid.mean()),
        "median_ndvi": float(np.median(valid)),
        "ndvi_above_0_3_fraction": float(np.mean(valid > 0.3)),
    }
