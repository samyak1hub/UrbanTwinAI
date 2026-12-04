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
