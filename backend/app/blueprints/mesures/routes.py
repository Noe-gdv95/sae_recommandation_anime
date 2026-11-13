from apiflask import APIBlueprint
from app.services.MesureService import MesureService
from .schemas import MesureResponse, MesureResumeResponse

mesures_bp = APIBlueprint('mesures', __name__)
mesure_service = MesureService()

@mesures_bp.get('/api/mesures')
@mesures_bp.output(MesureResponse(many=True))
def get_mesures():
    return mesure_service.get_dernieres_mesures()

@mesures_bp.get('/api/mesures/resume')
@mesures_bp.output(MesureResumeResponse)
def get_resume():
    return mesure_service.get_resume()