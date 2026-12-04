import unittest
from ai_engine.energy.balance import energy_balance

class BalanceTests(unittest.TestCase):
    def setUp(self):
        self.weather = {"timezone":"UTC","time":[f"2026-12-04T{h:02}:00" for h in range(24)],
                        "shortwave_radiation":[500]*24,"temperature_2m":[26]*24}
    def test_conservation(self):
        result=energy_balance(self.weather)
        for r in [*result["rows"],result["totals"]]:
            self.assertAlmostEqual(r["generation_kwh"],r["self_consumed_kwh"]+r["surplus_kwh"])
            self.assertAlmostEqual(r["demand_kwh"],r["self_consumed_kwh"]+r["deficit_kwh"])
        self.assertTrue(result["complete"])
    def test_alignment(self):
        r=energy_balance(self.weather)["rows"][0]
        self.assertEqual(r["interval_end_utc"],"2026-12-04T00:00:00Z")
        self.assertAlmostEqual(r["demand_kwh"],2.75)
    def test_missing(self):
        self.weather["shortwave_radiation"][0]=None
        r=energy_balance(self.weather)
        self.assertFalse(r["complete"])
        self.assertIsNone(r["totals"]["generation_kwh"])
        self.assertIsNone(r["rows"][0]["surplus_kwh"])
    def test_invalid_time(self):
        self.weather["time"][1]=self.weather["time"][0]
        with self.assertRaises(ValueError):
            energy_balance(self.weather)
    def test_no_solar(self):
        self.weather["shortwave_radiation"]=[0]*24
        r=energy_balance(self.weather)["totals"]
        self.assertEqual(r["generation_kwh"],0)
        self.assertAlmostEqual(r["deficit_kwh"],r["demand_kwh"])
