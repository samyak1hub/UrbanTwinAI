"""Landsat Collection 2 Level 2 surface temperature."""
import numpy as np

def surface_temperature(dn, qa_pixel):
    values = np.ma.asarray(dn,dtype=np.float64).filled(np.nan)
    qa = np.ma.asarray(qa_pixel).filled(1)
    if values.shape != qa.shape or values.ndim != 2:
        raise ValueError("Temperature and QA must share a two-dimensional grid")
    if not np.issubdtype(qa.dtype,np.integer):
        raise ValueError("QA must contain integer bit flags")
    # Exclude fill, dilated cloud, cirrus, cloud, shadow and snow.
    valid = np.isfinite(values) & (values > 0) & ((qa & 63) == 0)
    return np.where(valid,values*0.00341802+149-273.15,np.nan)

def summarize_temperature(temperature):
    values = np.asarray(temperature,dtype=float)
    valid = values[np.isfinite(values)]
    if not valid.size:
        raise ValueError("No valid surface temperatures")
    threshold = float(np.percentile(valid,90))
    return {"valid_pixels":int(valid.size),"total_pixels":int(values.size),
            "valid_fraction":float(valid.size/values.size),
            "mean_c":float(valid.mean()),"min_c":float(valid.min()),
            "max_c":float(valid.max()),"p90_c":threshold,
            "hotspot_fraction":float(np.mean(valid>=threshold))}
