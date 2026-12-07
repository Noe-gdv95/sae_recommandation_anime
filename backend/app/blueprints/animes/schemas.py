from typing import List, Optional, Literal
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

class RecommandationQuery(BaseSchema):
    methode: Literal["contenu", "collaboratif"] = "contenu"
    limit: int = Field(default=10, ge=1, le=50)


class RecommandationItem(BaseSchema):
    anime: AnimeResponse
    score: float
    genres_communs: Optional[List[str]] = None
    fans_communs: Optional[int] = None


class RecommandationResponse(BaseSchema):
    methode: str
    anime_id: int
    temps_ms: float
    recommandations: List[RecommandationItem]


class ComparerQuery(BaseSchema):
    limit: int = Field(default=10, ge=1, le=50)


class MethodeComparaison(BaseSchema):
    temps_ms: float
    recommandations: list[RecommandationItem]


class ComparerResponse(BaseSchema):
    anime_id: int
    resultats: dict[str, MethodeComparaison]

    