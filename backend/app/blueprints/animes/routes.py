from apiflask import APIBlueprint, abort
from app.services.AnimeService import AnimeService
from .schemas import (
    AnimeResponse,
    AnimeSearchQuery,
    RecommandationQuery,
    RecommandationResponse,
    ComparerQuery,
    ComparerResponse,
)
from app.services.ContenuService import ContenuService
from app.services.CollaboratifService import CollaboratifService
from app.services.MesureService import MesureService
animes_bp = APIBlueprint('animes', __name__)
anime_service = AnimeService()
mesure_service = MesureService()

services_recommandation = {
    ContenuService.METHODE: ContenuService(),
    CollaboratifService.METHODE: CollaboratifService(),
}

# LECTURE (GET avec filtres de recherche) 
@animes_bp.get('/api/animes')
@animes_bp.input(AnimeSearchQuery, location='query')
@animes_bp.output(list[AnimeResponse])
def get_animes(query_data): 
    animes = anime_service.get_all_animes(
        recherche=query_data.q,
        genre_id=query_data.genre_id,
        type_anime=query_data.type_anime,
        limite=query_data.limit
    )
    return animes

# LECTURE D'UN SEUL (GET par ID)
@animes_bp.get('/api/animes/<int:anime_id>')
@animes_bp.output(AnimeResponse)
def get_anime(anime_id):
    anime = anime_service.get_anime_by_id(anime_id)
    
    if anime is None:
        abort(404, message="Anime introuvable") 
        
    return anime

# --- STATISTIQUES ---
@animes_bp.get('/api/stats')
def get_stats():
    return anime_service.get_home_stats()
    

# RECOMMANDATIONS (contenu ou collaboratif)
@animes_bp.get('/api/animes/<int:anime_id>/recommandations')
@animes_bp.input(RecommandationQuery, location='query')
@animes_bp.output(RecommandationResponse)
def get_recommandations(anime_id, query_data):
    anime = anime_service.get_anime_by_id(anime_id)
    if anime is None:
        abort(404, message="Anime introuvable")

    service = services_recommandation[query_data.methode]
    recommandations, temps_ms = mesure_service.chronometrer(
        query_data.methode,
        anime_id,
        service.recommander,
        anime_id,
        query_data.limit,
    )

    return {
        "methode": query_data.methode,
        "anime_id": anime_id,
        "temps_ms": round(temps_ms, 2),
        "recommandations": recommandations,
    }

# COMPARAISON DES DEUX METHODES (contenu vs collaboratif)
@animes_bp.get('/api/animes/<int:anime_id>/comparer')
@animes_bp.input(ComparerQuery, location='query')
@animes_bp.output(ComparerResponse)
def comparer_recommandations(anime_id, query_data):
    anime = anime_service.get_anime_by_id(anime_id)
    if anime is None:
        abort(404, message="Anime introuvable")

    resultats = {}
    for methode, service in services_recommandation.items():
        recommandations, temps_ms = mesure_service.chronometrer(
            methode,
            anime_id,
            service.recommander,
            anime_id,
            query_data.limit,
        )
        resultats[methode] = {
            "temps_ms": round(temps_ms, 2),
            "recommandations": recommandations,
        }

    return {
        "anime_id": anime_id,
        "resultats": resultats,
    }
