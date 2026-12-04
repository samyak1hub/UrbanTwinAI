import unittest
from ai_engine.energy.solar import hourly_yield, summarize_yield

class SolarTests(unittest.TestCase):
    def test_reference(self):
        self.assertAlmostEqual(hourly_yield(701), 2.804)
        self.assertEqual(hourly_yield(0), 0)
        self.assertAlmostEqual(hourly_yield(1000, 10, 0.9), 9)

    def test_invalid(self):
        for value in (-1, 1501, float("nan"), float("inf"), True, "500"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                hourly_yield(value)
        for capacity, ratio in [(0, .8), (10001, .8), (5, 0), (5, 1.1)]:
            with self.assertRaises(ValueError):
                hourly_yield(500, capacity, ratio)

    def test_summary(self):
        result = summarize_yield([500]*24)
        self.assertAlmostEqual(result["total_kwh"], 48)
        self.assertTrue(result["complete"])
        self.assertEqual(result["timestamp_semantics"], "preceding_hour")

    def test_missing(self):
        result = summarize_yield([500]*23+[None])
        self.assertIsNone(result["total_kwh"])
        self.assertIsNone(result["hourly_kwh"][-1])
        self.assertFalse(result["complete"])
        with self.assertRaises(ValueError):
            summarize_yield([500]*23)

if __name__ == "__main__":
    unittest.main()
