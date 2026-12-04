import unittest
from ai_engine.energy.demand import hourly_demand, summarize_demand, PROFILES

class DemandTests(unittest.TestCase):
    def test_profiles(self):
        self.assertAlmostEqual(hourly_demand(18,26),5)
        self.assertAlmostEqual(hourly_demand(12,26,scenario="commercial"),5)
        self.assertGreater(hourly_demand(18,26),hourly_demand(3,26))
    def test_cooling(self):
        self.assertAlmostEqual(hourly_demand(18,36),6)
        self.assertEqual(hourly_demand(18,20),hourly_demand(18,26))
        self.assertEqual(hourly_demand(18,36,cooling_sensitivity=0),5)
    def test_summary(self):
        result=summarize_demand(list(range(24)),[26]*24)
        self.assertAlmostEqual(result["total_kwh"],5*sum(PROFILES["residential"]))
        self.assertTrue(result["hypothetical"])
    def test_missing(self):
        result=summarize_demand(list(range(24)),[26]*23+[None])
        self.assertIsNone(result["total_kwh"])
        self.assertFalse(result["complete"])
    def test_invalid(self):
        for args in [(-1,26),(24,26),(True,26),(1,100),(1,float("nan")),(1,26,0),(1,26,5,"unknown"),(1,26,5,"residential",.1)]:
            with self.subTest(args=args), self.assertRaises(ValueError):
                hourly_demand(*args)
        with self.assertRaises(ValueError):
            summarize_demand([0]*24,[26]*24)
    def test_midnight_wrap(self):
        hours=list(range(5,24))+list(range(5))
        self.assertTrue(summarize_demand(hours,[26]*24)["complete"])
