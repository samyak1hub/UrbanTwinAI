"""Calibrate original Sentinel-2 L2A digital numbers."""
import numpy as np

def calibrate_reflectance(dn, quantification, offset):
    if not np.isfinite(quantification) or quantification <= 0 or not np.isfinite(offset):
        raise ValueError("Invalid calibration coefficients")
    values = np.ma.asarray(dn, dtype=np.float64).filled(np.nan)
    valid = np.isfinite(values) & (values > 0)
    return np.where(valid, (values + offset) / quantification, np.nan)
