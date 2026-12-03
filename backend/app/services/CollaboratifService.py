from app.models.AnimeDAO import AnimeSqliteORM
from app.models.RatingDAO import RatingSqliteORM


class CollaboratifService:
    METHODE = "collaboratif"
    NOTE_MIN = 8
    MIN_FANS_COMMUNS = 5

    def __init__(self, anime_dao=None, rating_dao=None):
        self.anime_dao = anime_dao or AnimeSqliteORM()
        self.rating_dao = rating_dao or RatingSqliteORM()
        self._nb_fans = None

    def charger_si_besoin(self):
        if self._nb_fans is not None:
            return
        lignes = self.rating_dao.findNbFansParAnime(self.NOTE_MIN)
        self._nb_fans = {anime_id: nb_fans for anime_id, nb_fans in lignes}

    def recommander(self, anime_id, limite=10):
        self.charger_si_besoin()

        nb_fans_cible = self._nb_fans.get(anime_id, 0)
        if nb_fans_cible == 0:
            return []

        lignes_communs = self.rating_dao.findFansCommuns(anime_id, self.NOTE_MIN)

        scores = []
        for autre_id, nb_communs in lignes_communs:
            if nb_communs < self.MIN_FANS_COMMUNS:
                continue

            nb_fans_autre = self._nb_fans.get(autre_id, 0)
            union = nb_fans_cible + nb_fans_autre - nb_communs
            if union <= 0:
                continue

            score = nb_communs / union
            scores.append((score, nb_communs, autre_id))

        scores.sort(key=lambda item: (item[0], item[1]), reverse=True)
        top = scores[:limite]

        animes_par_id = self.anime_dao.findByIds([autre_id for _, _, autre_id in top])

        resultats = []
        for score, nb_communs, autre_id in top:
            anime = animes_par_id.get(autre_id)
            if anime is None:
                continue
            resultats.append({
                "anime": anime,
                "score": round(score, 4),
                "fans_communs": nb_communs,
            })

        return resultats