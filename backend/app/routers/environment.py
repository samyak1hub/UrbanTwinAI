from fastapi import APIRouter, Response
from ai_engine.environment.air_quality import AirQualityService

router = APIRouter(prefix='/api/v1/environment', tags=['environment'])
service = AirQualityService()

@router.get('/air-quality')
def air_quality(response: Response):
    result = service.get()
    response.headers['Cache-Control'] = 'no-store'
    if result['status'] == 'unavailable':
        response.status_code = 503
        response.headers['Retry-After'] = '60'
    return result


@router.get('/forecast/replay')
def forecast_replay():
    return {
        'mode': 'historical_replay', 'source': 'CAMS EAC4',
        'operational_validated': False, 'observed': False,
        'issue_time_utc': '2024-12-30T00:00:00+00:00',
        'grid': {'latitude': 21, 'longitude': 78.75},
        'unit': 'μg/m³',
        'predictions': [
            {'pollutant':'pm2_5','horizon_hours':3,'prediction':116.8872,'reference':111.2037,'persistence':118.7086},
            {'pollutant':'pm2_5','horizon_hours':6,'prediction':60.4073,'reference':78.226,'persistence':118.7086},
            {'pollutant':'pm10','horizon_hours':3,'prediction':171.2108,'reference':157.3012,'persistence':167.9714},
            {'pollutant':'pm10','horizon_hours':6,'prediction':84.4831,'reference':110.7061,'persistence':167.9714},
        ],
        'limitations': 'Precomputed single historical example; reference is reanalysis, not station observations. No live inference.'
    }
