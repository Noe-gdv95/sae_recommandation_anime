from collections import Counter

from app.models.AnimeDAO import AnimeSqliteORM

dao = AnimeSqliteORM()

genres_par_anime = {}
for anime_id, genre_id in dao.findLiensAnimeGenre():
    genres_par_anime.setdefault(anime_id, set()).add(genre_id)

nb_animes = len(genres_par_anime)
nb_genres = [len(genres) for genres in genres_par_anime.values()]
print("Genres par anime en moyenne :", round(sum(nb_genres) / nb_animes, 1))
print("Anime avec un seul genre :", round(nb_genres.count(1) / nb_animes * 100), "%")

# # Nombre d'anime avec la même liste de genres
combinaisons = Counter(frozenset(genres) for genres in genres_par_anime.values())
jumeaux = [combinaisons[frozenset(genres)] - 1 for genres in genres_par_anime.values()]
print("Anime avec au moins 1 jumeau :", sum(j >= 1 for j in jumeaux), "sur", nb_animes)
print("Anime avec 10 jumeaux ou plus :", sum(j >= 10 for j in jumeaux))