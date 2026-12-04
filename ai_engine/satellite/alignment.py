"""Spatial alignment for Sentinel-2 classification masks."""
import numpy as np
from rasterio.warp import reproject, Resampling

def align_classification(source, source_transform, source_crs,
                         target_shape, target_transform, target_crs):
    if len(target_shape) != 2 or any(n <= 0 for n in target_shape):
        raise ValueError("Invalid target grid")
    source = np.ma.asarray(source).filled(0)
    if source.ndim != 2 or not np.isin(source, np.arange(12)).all():
        raise ValueError("Invalid Sentinel-2 classification raster")
    destination = np.zeros(target_shape, dtype=np.uint8)
    reproject(source=source.astype(np.uint8), destination=destination,
              src_transform=source_transform, src_crs=source_crs,
              dst_transform=target_transform, dst_crs=target_crs,
              src_nodata=0, dst_nodata=0,
              resampling=Resampling.nearest)
    return destination
