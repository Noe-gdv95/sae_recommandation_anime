from sqlalchemy import func, text
from sqlalchemy.orm import sessionmaker
from app.models.base import get_engine
from app.models.rating import Rating


class RatingSqliteORM:
    def __init__(self, db_uri=None):
        self.engine = get_engine(db_uri)
        self.SessionFactory = sessionmaker(bind=self.engine, expire_on_commit=False)

    def connect(self):
        return self.SessionFactory()

    def findNbFansParAnime(self, note_min):
        session = self.connect()
        try:
            return (
                session.query(Rating.anime_id, func.count(Rating.id))
                .filter(Rating.rating >= note_min)
                .group_by(Rating.anime_id)
                .all()
            )
        finally:
            session.close()

    def findFansCommuns(self, anime_id, note_min):
        requete = text("""
            SELECT r2.anime_id, COUNT(*) AS nb_communs
            FROM ratings r1
            JOIN ratings r2 ON r2.user_id = r1.user_id
            WHERE r1.anime_id = :anime_id
              AND r1.rating >= :note_min
              AND r2.rating >= :note_min
              AND r2.anime_id != :anime_id
            GROUP BY r2.anime_id
        """)
        session = self.connect()
        try:
            return session.execute(requete, {"anime_id": anime_id, "note_min": note_min}).all()
        finally:
            session.close()