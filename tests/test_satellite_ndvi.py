import unittest
import numpy as np
from ai_engine.satellite.ndvi import calculate_ndvi, summarize_ndvi

class NDVITests(unittest.TestCase):
    def test_reflectance(self):
        result = calculate_ndvi([[0.1,0.2]], [[0.5,0.2]], [[4,5]])
        np.testing.assert_allclose(result, [[2/3,0]])
    def test_mask(self):
        result = calculate_ndvi([[0.1,0,0.2,-0.1]], [[0.5,0,0.4,0.3]], [[9,4,4,4]])
        self.assertTrue(np.isnan(result[0,[0,1,3]]).all())
        self.assertAlmostEqual(result[0,2],1/3)
    def test_summary(self):
        summary = summarize_ndvi([[0.5,0.1,np.nan]])
        self.assertEqual(summary["valid_pixels"],2)
        self.assertAlmostEqual(summary["valid_fraction"],2/3)
        self.assertEqual(summary["ndvi_above_0_3_fraction"],0.5)
    def test_invalid_shape(self):
        with self.assertRaises(ValueError):
            calculate_ndvi([[1]],[[1,2]],[[4]])
    def test_empty(self):
        with self.assertRaises(ValueError):
            summarize_ndvi([[np.nan]])
