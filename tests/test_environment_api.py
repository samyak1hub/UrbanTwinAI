import unittest
from unittest.mock import patch
from fastapi.testclient import TestClient
from backend.app.main import app

class EnvironmentApiTests(unittest.TestCase):
    def test_available(self):
        payload = {'status':'available','source_type':'modeled','observed':False,'pollutants':{'pm2_5':[12]}}
        with patch('backend.app.routers.environment.service.get', return_value=payload):
            response = TestClient(app).get('/api/v1/environment/air-quality')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), payload)
        self.assertEqual(response.headers['cache-control'], 'no-store')

    def test_unavailable(self):
        with patch('backend.app.routers.environment.service.get', return_value={'status':'unavailable','pollutants':{}}):
            response = TestClient(app).get('/api/v1/environment/air-quality')
        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.headers['retry-after'], '60')
        self.assertEqual(response.json()['pollutants'], {})
