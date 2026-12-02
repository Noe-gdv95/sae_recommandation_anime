import time
from sqlalchemy import text
from app.models.base import get_engine


def ajouter_index():
    engine = get_engine()
    debut = time.perf_counter()
    with engine.begin() as connexion:
        connexion.execute(
            text("CREATE INDEX IF NOT EXISTS ix_ratings_anime_id ON ratings (anime_id)")
        )
    print(f"Index ix_ratings_anime_id prêt en {time.perf_counter() - debut:.1f} s")


if __name__ == "__main__":
    ajouter_index()