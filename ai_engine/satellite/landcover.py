"""Summarize ESA WorldCover categorical pixels without interpolating classes."""
import numpy as np

CLASSES = {10:"Tree cover",20:"Shrubland",30:"Grassland",40:"Cropland",50:"Built-up",60:"Bare / sparse vegetation",70:"Snow and ice",80:"Permanent water bodies",90:"Herbaceous wetland",95:"Mangroves",100:"Moss and lichen"}

def summarize_landcover(data):
    raster = np.ma.asarray(data)
    if raster.ndim != 2 or not np.issubdtype(raster.dtype,np.integer):
        raise ValueError("Expected two-dimensional integer class raster")
    pixels = raster.compressed()
    pixels = pixels[pixels != 0]
    if not pixels.size:
        raise ValueError("No valid land-cover pixels")
    codes, counts = np.unique(pixels,return_counts=True)
    if any(int(code) not in CLASSES for code in codes):
        raise ValueError("Unknown WorldCover class")
    distribution = [{"code":int(code),"label":CLASSES[int(code)],"pixels":int(count),"fraction":float(count/pixels.size)} for code,count in zip(codes,counts)]
    maximum = counts.max()
    dominant = [int(code) for code,count in zip(codes,counts) if count == maximum]
    return {"valid_pixels":int(pixels.size),"total_pixels":int(raster.size),"valid_fraction":float(pixels.size/raster.size),"distribution":distribution,"dominant_codes":dominant}
