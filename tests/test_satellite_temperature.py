import unittest
import numpy as np
from ai_engine.satellite.temperature import surface_temperature, summarize_temperature

class TemperatureTests(unittest.TestCase):
    def test_conversion(self):
        np.testing.assert_allclose(surface_temperature([[45000]],np.array([[0]],dtype=np.uint16)),[[29.6609]])
    def test_quality_bits(self):
        qa=np.array([[0,1,2,4,8,16,32,128]],dtype=np.uint16)
        result=surface_temperature(np.full(qa.shape,45000),qa)
        self.assertTrue(np.isnan(result[0,1:7]).all())
        self.assertTrue(np.isfinite(result[0,[0,7]]).all())
    def test_missing(self):
        result=surface_temperature(np.ma.array([[0,45000,45000]],mask=[[False,True,False]]),np.ma.array([[0,0,0]],mask=[[False,False,True]]))
        self.assertTrue(np.isnan(result).all())
    def test_shape(self):
        with self.assertRaises(ValueError):
            surface_temperature([[45000]],np.zeros((2,2),dtype=int))
    def test_summary(self):
        result=summarize_temperature([[10,20,30,40,np.nan]])
        self.assertEqual(result["mean_c"],25)
        self.assertEqual(result["valid_fraction"],.8)
        self.assertEqual(result["p90_c"],37)
        self.assertEqual(result["hotspot_fraction"],.25)
    def test_empty(self):
        with self.assertRaises(ValueError):
            summarize_temperature([[np.nan]])
