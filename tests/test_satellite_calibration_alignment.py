import unittest
import numpy as np
from rasterio.transform import from_origin
from ai_engine.satellite.calibration import calibrate_reflectance
from ai_engine.satellite.alignment import align_classification

class CalibrationAlignmentTests(unittest.TestCase):
    def test_offset(self):
        np.testing.assert_allclose(calibrate_reflectance([1000,2000,5000],10000,-1000),[0,.1,.4])
    def test_nodata(self):
        result = calibrate_reflectance(np.ma.array([0,2000,3000],mask=[False,True,False]),10000,-1000)
        self.assertTrue(np.isnan(result[:2]).all())
        self.assertAlmostEqual(result[2],.2)
    def test_invalid_quantification(self):
        with self.assertRaises(ValueError):
            calibrate_reflectance([2000],0,-1000)
    def test_alignment(self):
        source = np.array([[4,5],[6,9]])
        result = align_classification(source,from_origin(300000,2400000,20,20),"EPSG:32644",(4,4),from_origin(300000,2400000,10,10),"EPSG:32644")
        np.testing.assert_array_equal(result,np.repeat(np.repeat(source,2,axis=0),2,axis=1))
    def test_invalid_class(self):
        with self.assertRaises(ValueError):
            align_classification([[99]],from_origin(0,20,20,20),"EPSG:32644",(2,2),from_origin(0,20,10,10),"EPSG:32644")
