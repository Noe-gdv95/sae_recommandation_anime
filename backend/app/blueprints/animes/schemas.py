from typing import List, Optional
from pydantic import Field
from app.blueprints.validation import BaseSchema

class GenreSummary(BaseSchema):
    nom: str

class AnimeResponse(BaseSchema):
    id: int
    nom: str
    type: Optional[str] = None
    nb_episodes: Optional[int] = None
    note_moyenne: Optional[float] = None
    nb_membres: Optional[int] = None
    genres: List[GenreSummary] = [] 

class AnimeSearchQuery(BaseSchema):
    q: Optional[str] = None
    genre_id: Optional[int] = None
    type_anime: Optional[str] = None
    limit: int = Field(default=20, ge=1, le=100)