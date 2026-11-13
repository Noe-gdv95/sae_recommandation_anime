from datetime import datetime
from pydantic import Field, RootModel
from typing import Dict
from app.blueprints.validation import BaseSchema

class MesureResponse(BaseSchema):
    id: int
    methode: str
    anime_id: int
    temps_ms: float
    nb_resultats: int
    date_mesure: datetime

class StatsMethode(BaseSchema):
    nb_appels: int
    temps_min_ms: float
    temps_max_ms: float
    temps_moyen_ms: float

class MesureResumeResponse(RootModel):
    
    root: Dict[str, StatsMethode]