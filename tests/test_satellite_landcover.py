import unittest
import numpy as np
from ai_engine.satellite.landcover import summarize_landcover

class LandcoverTests(unittest.TestCase):
    def test_distribution(self):
        r=summarize_landcover([[10,50,50,0]])
        self.assertEqual(r["valid_pixels"],3)
        self.assertEqual(r["dominant_codes"],[50])
        self.assertAlmostEqual(sum(x["fraction"] for x in r["distribution"]),1)
    def test_tie(self):
        self.assertEqual(summarize_landcover([[10,50]])["dominant_codes"],[10,50])
    def test_mask(self):
        r=summarize_landcover(np.ma.array([[10,50]],mask=[[True,False]]))
        self.assertEqual(r["valid_fraction"],.5)
    def test_unknown(self):
        with self.assertRaises(ValueError):
            summarize_landcover([[99]])
    def test_empty(self):
        with self.assertRaises(ValueError):
            summarize_landcover([[0]])
    def test_noninteger(self):
        with self.assertRaises(ValueError):
            summarize_landcover([[10.5]])
