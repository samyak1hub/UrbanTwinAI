import copy
import unittest
from ai_engine.environment.air_quality import AirQualityService, FIELDS


def payload():
    return dict(latitude=21.1, longitude=79.1, utc_offset_seconds=0, hourly_units={f:'μg/m³' for f in FIELDS}, hourly={'time':['2026-12-04T00:00','2026-12-04T01:00'], **{f:[10, None] for f in FIELDS}})


class AirQualityTests(unittest.TestCase):
    def test_normalization(self):
        result = AirQualityService.normalize(payload())
        self.assertFalse(result['observed'])
        self.assertEqual(result['pollutants']['pm2_5'], [10,None])
        self.assertTrue(result['times'][0].endswith('+00:00'))
        self.assertIsNone(result['model_initialized_at'])

    def test_invalid_payloads(self):
        for value in (-1, float('nan'), True, '10'):
            with self.subTest(value=value):
                data = payload()
                data['hourly']['pm10'][0] = value
                with self.assertRaises(ValueError):
                    AirQualityService.normalize(data)
        for key, value in [('latitude', 0), ('utc_offset_seconds', 3600)]:
            data = payload()
            data[key] = value
            with self.assertRaises(ValueError):
                AirQualityService.normalize(data)
        data = payload()
        data['hourly']['time'].reverse()
        with self.assertRaises(ValueError):
            AirQualityService.normalize(data)
        data = payload()
        data['hourly_units']['pm10'] = 'mg/m³'
        with self.assertRaises(ValueError):
            AirQualityService.normalize(data)
        data = payload()
        for f in FIELDS:
            data['hourly'][f] = [None,None]
        with self.assertRaises(ValueError):
            AirQualityService.normalize(data)

    def test_cache_expiry_and_isolation(self):
        now = [0]
        calls = []
        def fetch():
            calls.append(1)
            return payload()
        service = AirQualityService(fetch, lambda: now[0])
        result = service.get()
        result['pollutants']['pm10'][0] = 999
        now[0] = 899
        self.assertEqual(service.get()['pollutants']['pm10'][0], 10)
        self.assertEqual(len(calls), 1)
        now[0] = 900
        service.get()
        self.assertEqual(len(calls), 2)

    def test_failure_backoff_and_recovery(self):
        now = [0]
        calls = []
        def fetch():
            calls.append(1)
            if len(calls) == 1:
                raise TimeoutError('offline')
            return payload()
        service = AirQualityService(fetch, lambda: now[0])
        self.assertEqual(service.get()['status'], 'unavailable')
        now[0] = 59
        self.assertEqual(service.get()['status'], 'unavailable')
        self.assertEqual(len(calls), 1)
        now[0] = 60
        self.assertEqual(service.get()['status'], 'available')
        self.assertEqual(len(calls), 2)

    def test_missing_payload(self):
        self.assertEqual(AirQualityService(lambda: {}).get()['status'], 'unavailable')
